#!/usr/bin/env python3
"""Lightweight branch-aware source navigation for Mitsake (stdlib only).

A small structural index (Python AST + best-effort Rust declaration scanner)
answers the recurring navigation questions from Astra's traces:
  symbol <name>   where a function/class/type is defined
  refs <name>     bounded references (worktree or --rev)
  context <name>  bounded source snippet around definitions plus nearby refs
  changed         current/branch changes mapped to changed symbols
  index           build/refresh the local metadata cache

This is a navigation aid, not a compiler or a lossy substitute for source:
outputs carry path:line and bounded raw snippets so callers can always inspect
originals. No network/LLM calls, engine edits, or new dependencies.
"""
from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = HERE.parents[2]
CACHE_REL = "docs/research/tools/index/code_symbols.json"
SCOPE_PATHS = {
    "core": ("mitsake/scrabble_engine", "mitsake/scrabble_native/src"),
    "engine": ("mitsake/scrabble_engine", "mitsake/scrabble_native/src", "docs/research/tools"),
    "all": ("mitsake/scrabble_engine", "mitsake/scrabble_native/src", "docs/research/tools", "mitsake/scripts"),
}
EXTS = (".py", ".rs")


def scope_paths(scope: str) -> tuple[str, ...]:
    if scope in SCOPE_PATHS:
        return SCOPE_PATHS[scope]
    return (scope,)


def iter_source_files(root: Path, scope: str) -> list[Path]:
    out: list[Path] = []
    for rel in scope_paths(scope):
        p = root / rel
        if p.is_file():
            if p.suffix.lower() in EXTS:
                out.append(p)
        elif p.is_dir():
            for dirpath, dirnames, filenames in os.walk(p):
                dirnames[:] = sorted(d for d in dirnames if d not in ("__pycache__", ".git", "target", ".venv"))
                for fn in sorted(filenames):
                    if fn.endswith(EXTS):
                        out.append(Path(dirpath) / fn)
    return sorted(out)


def rel_path(root: Path, path: Path) -> str:
    try:
        return str(path.resolve().relative_to(root.resolve())).replace("\\", "/")
    except Exception:
        return str(path).replace("\\", "/")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()


def git_root_info(root: Path) -> dict[str, Any]:
    def run(*args: str) -> tuple[int, str]:
        try:
            r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=20)
            return r.returncode, r.stdout.strip()
        except Exception:
            return 2, ""
    rc, head = run("rev-parse", "HEAD")
    rcb, branch = run("rev-parse", "--abbrev-ref", "HEAD")
    return {"head": head if rc == 0 else None, "branch": branch if rcb == 0 else None}


# ---------------------------------------------------------------------------
# Structural parsers
# ---------------------------------------------------------------------------

def parse_python(text: str, path: str, out_symbols: list[dict[str, Any]], out_imports: list[dict[str, Any]]) -> None:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return
    lines = text.splitlines()

    def walk(node: ast.AST, parents: list[str]) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                kind = "class" if isinstance(child, ast.ClassDef) else "function"
                name = child.name
                start = int(getattr(child, "lineno", 1) or 1)
                end = int(getattr(child, "end_lineno", start) or start)
                sig = lines[start - 1].strip()[:240] if 0 < start <= len(lines) else name
                out_symbols.append({
                    "name": name, "qualname": ".".join(parents + [name]), "kind": kind,
                    "lang": "python", "path": path, "line": start, "end_line": end,
                    "signature": sig, "parent": parents[-1] if parents else None,
                })
                walk(child, parents + [name])
            else:
                walk(child, parents)
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                out_imports.append({"path": path, "line": int(getattr(node, "lineno", 1) or 1),
                                    "name": alias.name, "module": getattr(node, "module", None)})

    walk(tree, [])


def _strip_rust_line(line: str) -> str:
    """Remove comments/string contents sufficiently for brace/declaration scanning."""
    out = []
    i = 0
    in_str = None
    escape = False
    while i < len(line):
        c = line[i]
        if in_str:
            if escape:
                escape = False
            elif c == "\\":
                escape = True
            elif c == in_str:
                in_str = None
            out.append(" ")
        else:
            if c in ('"', "'"):
                in_str = c
                out.append(" ")
            elif c == "/" and i + 1 < len(line) and line[i + 1] == "/":
                break
            else:
                out.append(c)
        i += 1
    return "".join(out)


def parse_rust(text: str, path: str, out_symbols: list[dict[str, Any]], out_imports: list[dict[str, Any]]) -> None:
    lines = text.splitlines()
    fn_re = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:default\s+)?(?:const\s+)?(?:async\s+)?(?:unsafe\s+)?fn\s+([A-Za-z_]\w*)")
    type_re = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(struct|enum|trait)\s+([A-Za-z_]\w*)")
    impl_re = re.compile(r"^\s*(?:unsafe\s+)?impl(?:<[^>]*>)?\s+(?:(?:[A-Za-z_][\w:]*)(?:<[^>]*>)?\s+for\s+)?([A-Za-z_][\w:]*)")
    mod_re = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?mod\s+([A-Za-z_]\w*)")
    depth = 0
    pending: list[dict[str, Any]] = []  # active block symbols with target depth
    containers: list[dict[str, Any]] = []
    container_kinds = {"impl", "trait", "struct", "enum", "mod"}
    for lineno, raw in enumerate(lines, 1):
        code = _strip_rust_line(raw)
        stripped = raw.strip()
        decl = None
        m = fn_re.match(stripped)
        if m:
            decl = ("function", m.group(1))
        if decl is None:
            m = type_re.match(stripped)
            if m:
                decl = (m.group(1), m.group(2))
        if decl is None:
            m = impl_re.match(stripped)
            if m:
                decl = ("impl", m.group(1).split("::")[-1])
        if decl is None:
            m = mod_re.match(stripped)
            if m:
                decl = ("mod", m.group(1))
        if decl:
            kind, name = decl
            parent = containers[-1]["name"] if containers else None
            sym = {
                "name": name, "qualname": (f"{parent}::{name}" if parent and kind == "function" else name),
                "kind": kind, "lang": "rust", "path": path, "line": lineno, "end_line": lineno,
                "signature": stripped[:240], "parent": parent,
            }
            if kind != "impl":
                out_symbols.append(sym)
            if "{" in code or not stripped.endswith(";"):
                pending.append({"sym": sym, "target": depth, "started": "{" in code, "container": kind in container_kinds})
                if kind in container_kinds and kind != "impl":
                    containers.append(sym)
                elif kind == "impl":
                    containers.append(sym)
            # imports: simple use statement
        if re.match(r"^\s*(?:pub(?:\([^)]*\))?\s+)?use\s+", stripped):
            out_imports.append({"path": path, "line": lineno, "name": stripped[:200], "module": None})
        opens = code.count("{")
        closes = code.count("}")
        if opens:
            for p in pending:
                if p["target"] <= depth:
                    p["started"] = True
        depth += opens - closes
        # close LIFO blocks whose target depth has been reached after opening
        while pending and pending[-1]["started"] and depth <= pending[-1]["target"]:
            p = pending.pop()
            p["sym"]["end_line"] = lineno
            if p["container"] and containers and containers[-1] is p["sym"]:
                containers.pop()
            elif p["container"] and containers and containers[-1]["name"] == p["sym"]["name"]:
                containers.pop()
    for p in pending:
        p["sym"]["end_line"] = max(p["sym"].get("end_line", p["sym"]["line"]), len(lines))


def parse_file(path: Path, rel: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    symbols: list[dict[str, Any]] = []
    imports: list[dict[str, Any]] = []
    if path.suffix == ".py":
        parse_python(text, rel, symbols, imports)
        lang = "python"
    else:
        parse_rust(text, rel, symbols, imports)
        lang = "rust"
    meta = {"bytes": len(text.encode("utf-8")), "lines": len(text.splitlines()),
            "mtime_ns": path.stat().st_mtime_ns, "size": path.stat().st_size,
            "sha256": sha256_text(text), "lang": lang}
    return symbols, imports, meta


def build_index(root: Path, scope: str = "engine") -> dict[str, Any]:
    files_meta: dict[str, Any] = {}
    symbols: list[dict[str, Any]] = []
    imports: list[dict[str, Any]] = []
    for p in iter_source_files(root, scope):
        rel = rel_path(root, p)
        syms, imps, meta = parse_file(p, rel)
        files_meta[rel] = meta
        symbols.extend(syms)
        imports.extend(imps)
    info = git_root_info(root)
    return {
        "schema": "mitsake-code-symbol-index/v1",
        "built_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "root": str(root), "scope": scope, "scope_paths": list(scope_paths(scope)),
        "git": info, "files": files_meta, "symbols": symbols, "imports": imports,
    }


def cache_path(root: Path) -> Path:
    return root / CACHE_REL


def load_worktree_index(root: Path, scope: str, refresh: bool = False) -> dict[str, Any]:
    p = cache_path(root)
    if not refresh and p.is_file():
        try:
            cached = json.loads(p.read_text(encoding="utf-8"))
            if (cached.get("schema") == "mitsake-code-symbol-index/v1"
                    and cached.get("scope") == scope
                    and cached.get("root") == str(root)):
                current = iter_source_files(root, scope)
                current_map = {}
                for fp in current:
                    rel = rel_path(root, fp)
                    try:
                        st = fp.stat()
                        current_map[rel] = {"mtime_ns": st.st_mtime_ns, "size": st.st_size}
                    except OSError:
                        pass
                cached_files = cached.get("files") or {}
                same_files = set(current_map) == set(cached_files) and all(
                    cached_files[k].get("mtime_ns") == v["mtime_ns"] and cached_files[k].get("size") == v["size"]
                    for k, v in current_map.items()
                )
                if same_files:
                    cached["git"] = git_root_info(root)
                    return cached
        except Exception:
            pass
    idx = build_index(root, scope)
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(idx, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    except OSError:
        pass
    return idx


# ---------------------------------------------------------------------------
# Queries
# ---------------------------------------------------------------------------

def find_symbols(idx: dict[str, Any], name: str, match: str = "exact", limit: int = 20) -> list[dict[str, Any]]:
    rows = []
    for s in idx["symbols"]:
        if (s["name"] == name) if match == "exact" else (name.lower() in s["name"].lower()):
            rows.append(s)
    return rows[:limit]


def scan_refs(root: Path, idx: dict[str, Any], name: str, limit: int = 30) -> list[dict[str, Any]]:
    word = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])")
    defs = {(s["path"], s["line"]) for s in idx["symbols"] if s["name"] == name}
    rows = []
    for rel in sorted(idx["files"]):
        p = root / rel
        try:
            lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        except OSError:
            continue
        for lineno, line in enumerate(lines, 1):
            for m in word.finditer(line):
                rows.append({"path": rel, "line": lineno, "column": m.start() + 1,
                             "definition": (rel, lineno) in defs, "text": line.strip()[:240]})
                if len(rows) >= limit:
                    return rows
    return rows


def _git(root: Path, *args: str, check: bool = False) -> tuple[int, str, str]:
    try:
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout, r.stderr
    except Exception as exc:
        return 2, "", str(exc)


def git_grep(root: Path, rev: str, pattern: str, scope: str, word: bool = False, limit: int = 80) -> list[dict[str, Any]]:
    args = ["grep", "-n", "-E", "--no-color"]
    if word:
        args.append("-w")
    args.extend([pattern, rev, "--"])
    args.extend(scope_paths(scope))
    rc, out, _ = _git(root, *args)
    rows = []
    if rc not in (0, 1):
        return rows
    for line in out.splitlines():
        parts = line.split(":", 3)
        if len(parts) < 4:
            continue
        _, path, lineno, text = parts
        try:
            ln = int(lineno)
        except ValueError:
            continue
        rows.append({"path": path, "line": ln, "text": text.strip()[:240]})
        if len(rows) >= limit:
            break
    return rows


def find_symbols_rev(root: Path, rev: str, name: str, scope: str, limit: int = 20) -> list[dict[str, Any]]:
    tail = r"([^A-Za-z0-9_]|$)"
    pats = [
        ("python", rf"^[[:space:]]*(async[[:space:]]+)?def[[:space:]]+{re.escape(name)}{tail}"),
        ("python", rf"^[[:space:]]*class[[:space:]]+{re.escape(name)}{tail}"),
        ("rust", rf"^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?(async[[:space:]]+)?fn[[:space:]]+{re.escape(name)}{tail}"),
        ("rust", rf"^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?(struct|enum|trait)[[:space:]]+{re.escape(name)}{tail}"),
    ]
    seen = set()
    rows = []
    for lang, pat in pats:
        for r in git_grep(root, rev, pat, scope, word=False, limit=limit):
            key = (r["path"], r["line"])
            if key in seen:
                continue
            seen.add(key)
            kind = "function" if "fn " in r["text"] or "def " in r["text"] else ("class" if "class " in r["text"] else "type")
            rows.append({"name": name, "qualname": name, "kind": kind, "lang": lang,
                         "path": r["path"], "line": r["line"], "end_line": r["line"],
                         "signature": r["text"], "parent": None, "rev": rev})
            if len(rows) >= limit:
                return rows
    return rows


def read_source(root: Path, rel: str, rev: str | None = None) -> list[str] | None:
    if rev:
        rc, out, _ = _git(root, "show", f"{rev}:{rel}")
        if rc != 0:
            return None
        return out.splitlines()
    p = root / rel
    if not p.is_file():
        return None
    return p.read_text(encoding="utf-8-sig", errors="replace").splitlines()


def bounded_context(root: Path, sym: dict[str, Any], lines_before: int = 4, lines_after: int = 8,
                    rev: str | None = None) -> dict[str, Any]:
    lines = read_source(root, sym["path"], rev)
    if lines is None:
        return {"error": "source unavailable"}
    start = max(1, sym["line"] - lines_before)
    end = min(len(lines), sym.get("end_line", sym["line"]) + lines_after)
    snippet = "\n".join(f"{i:5d}: {lines[i-1]}" for i in range(start, end + 1))
    return {"path": sym["path"], "line": sym["line"], "end_line": sym.get("end_line", sym["line"]),
            "range": [start, end], "rev": rev, "snippet": snippet[:5000]}


def changed_symbols(root: Path, base: str = "HEAD", scope: str = "engine", limit: int = 40) -> dict[str, Any]:
    rc, out, err = _git(root, "diff", "--name-status", base, "--")
    files = []
    if rc == 0:
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) >= 2:
                files.append({"status": parts[0], "path": parts[-1].replace("\\", "/")})
    rc2, out2, _ = _git(root, "ls-files", "--others", "--exclude-standard")
    untracked = [x.strip().replace("\\", "/") for x in out2.splitlines() if x.strip() and x.strip().endswith(EXTS)] if rc2 == 0 else []
    allowed = tuple(p.rstrip("/") for p in scope_paths(scope))
    files = [f for f in files if f["path"].endswith(EXTS) and any(f["path"] == a or f["path"].startswith(a + "/") for a in allowed)]
    untracked = [p for p in untracked if any(p == a or p.startswith(a + "/") for a in allowed)]
    idx = load_worktree_index(root, scope)
    by_file: dict[str, list[dict[str, Any]]] = {}
    for s in idx["symbols"]:
        by_file.setdefault(s["path"], []).append(s)
    changed_rows = []
    # Changed line ranges from unified=0 diff against base (includes staged+unstaged).
    for f in files:
        rel = f["path"]
        ranges = []
        rc3, diff, _ = _git(root, "diff", "-U0", base, "--", rel)
        if rc3 == 0:
            for line in diff.splitlines():
                m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
                if m:
                    start = int(m.group(1)); count = int(m.group(2) or 1)
                    if count > 0:
                        ranges.append((start, start + count - 1))
        syms = []
        for s in by_file.get(rel, []):
            if any(not (s["end_line"] < a or s["line"] > b) for a, b in ranges):
                syms.append({k: s.get(k) for k in ("name", "qualname", "kind", "path", "line", "end_line", "signature")})
        changed_rows.append({"status": f["status"], "path": rel, "changed_line_ranges": ranges[:20], "symbols": syms[:20]})
    for rel in untracked:
        syms = [{k: s.get(k) for k in ("name", "qualname", "kind", "path", "line", "end_line", "signature")}
                for s in by_file.get(rel, [])]
        changed_rows.append({"status": "??", "path": rel, "changed_line_ranges": [], "symbols": syms[:20]})
    return {"schema": "mitsake-code-changes/v1", "base": base, "branch": idx["git"].get("branch"),
            "head": idx["git"].get("head"), "files": changed_rows[:limit],
            "truncated": len(changed_rows) > limit}


def format_symbols(rows: list[dict[str, Any]]) -> str:
    lines = []
    for s in rows:
        lines.append(f"{s['path']}:{s['line']} [{s['kind']}] {s.get('qualname') or s['name']} :: {str(s.get('signature',''))[:180]}")
    return "\n".join(lines)


def format_refs(rows: list[dict[str, Any]]) -> str:
    return "\n".join(f"{r['path']}:{r['line']}:{r.get('column', 1)} {'DEF' if r.get('definition') else 'ref'} {str(r.get('text',''))[:180]}" for r in rows)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT_DEFAULT))
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("index", help="build/refresh symbol metadata cache")
    p.add_argument("--scope", default="engine")
    p.add_argument("--refresh", action="store_true", help="force rebuild cache")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("symbol", help="find symbol definitions")
    p.add_argument("name")
    p.add_argument("--scope", default="engine")
    p.add_argument("--rev", default=None)
    p.add_argument("--match", choices=["exact", "contains"], default="exact")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("refs", help="find bounded symbol references")
    p.add_argument("name")
    p.add_argument("--scope", default="engine")
    p.add_argument("--rev", default=None)
    p.add_argument("--limit", type=int, default=30)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("context", help="bounded source context for definitions plus refs")
    p.add_argument("name")
    p.add_argument("--scope", default="engine")
    p.add_argument("--rev", default=None)
    p.add_argument("--before", type=int, default=4)
    p.add_argument("--after", type=int, default=8)
    p.add_argument("--limit", type=int, default=3)
    p.add_argument("--refs", type=int, default=4)
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("changed", help="map current/branch changes to symbols")
    p.add_argument("--base", default="HEAD")
    p.add_argument("--scope", default="engine")
    p.add_argument("--limit", type=int, default=40)
    p.add_argument("--json", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.root).resolve()
    if args.cmd == "index":
        idx = load_worktree_index(root, args.scope, refresh=args.refresh)
        summary = {"schema": "mitsake-code-index-summary/v1", "cache": CACHE_REL,
                   "scope": args.scope, "files": len(idx["files"]), "symbols": len(idx["symbols"]),
                   "imports": len(idx["imports"]), "git": idx["git"], "built_at": idx["built_at"]}
        print(json.dumps(summary, indent=2) if args.json else
              f"indexed {summary['files']} files, {summary['symbols']} symbols ({summary['scope']}); cache={CACHE_REL}")
        return 0
    if args.cmd == "symbol":
        if args.rev:
            rows = find_symbols_rev(root, args.rev, args.name, args.scope, args.limit)
        else:
            idx = load_worktree_index(root, args.scope)
            rows = find_symbols(idx, args.name, args.match, args.limit)
        if args.json:
            print(json.dumps({"schema": "mitsake-code-symbol-query/v1", "name": args.name,
                              "scope": args.scope, "rev": args.rev, "symbols": rows}, indent=2, ensure_ascii=False))
        elif rows:
            print(format_symbols(rows))
        else:
            print(f"no symbol definitions found for {args.name} in {args.scope}" + (f" at {args.rev}" if args.rev else ""))
        return 0 if rows else 1
    if args.cmd == "refs":
        if args.rev:
            rows = [dict(r, definition=False) for r in git_grep(
                root, args.rev, re.escape(args.name), args.scope, word=True, limit=args.limit)]
        else:
            idx = load_worktree_index(root, args.scope)
            rows = scan_refs(root, idx, args.name, args.limit)
        if args.json:
            print(json.dumps({"schema": "mitsake-code-ref-query/v1", "name": args.name,
                              "scope": args.scope, "rev": args.rev, "references": rows}, indent=2, ensure_ascii=False))
        else:
            print(format_refs(rows) if rows else f"no references found for {args.name} in {args.scope}")
        return 0 if rows else 1
    if args.cmd == "context":
        if args.rev:
            syms = find_symbols_rev(root, args.rev, args.name, args.scope, args.limit)
        else:
            idx = load_worktree_index(root, args.scope)
            syms = find_symbols(idx, args.name, "exact", args.limit)
        contexts = [bounded_context(root, s, args.before, args.after, args.rev) for s in syms]
        refs = []
        if args.refs:
            if args.rev:
                refs = [dict(r, definition=False) for r in git_grep(root, args.rev, re.escape(args.name), args.scope,
                                                                     word=True, limit=args.refs)]
            else:
                idx = load_worktree_index(root, args.scope)
                refs = scan_refs(root, idx, args.name, args.refs)
        if args.json:
            print(json.dumps({"schema": "mitsake-code-context/v1", "name": args.name, "scope": args.scope,
                              "rev": args.rev, "symbols": syms, "contexts": contexts, "refs": refs},
                             indent=2, ensure_ascii=False))
        else:
            if not syms:
                print(f"no symbol definitions found for {args.name} in {args.scope}")
                return 1
            parts = [f"# {args.name} ({args.scope}{' @ '+args.rev if args.rev else ''})", "\n## Definitions"]
            for c in contexts:
                if c.get("error"):
                    parts.append(c["error"])
                else:
                    parts.append(f"{c['path']}:{c['line']}-{c['end_line']} (rev={c.get('rev')})")
                    parts.append(c["snippet"])
            if refs:
                parts.append("\n## References")
                parts.append(format_refs(refs))
            print("\n".join(parts)[:6000])
        return 0 if syms else 1
    if args.cmd == "changed":
        out = changed_symbols(root, args.base, args.scope, args.limit)
        if args.json:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            print(f"base={out['base']} branch={out['branch']} head={out['head']}")
            for f in out["files"]:
                print(f"{f['status']} {f['path']} ranges={f['changed_line_ranges'][:5]}")
                for s in f["symbols"]:
                    print(f"  {s['line']}-{s['end_line']} {s['kind']} {s.get('qualname') or s['name']}")
            if not out["files"]:
                print("no source changes in scope")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
