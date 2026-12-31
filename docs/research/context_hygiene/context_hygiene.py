#!/usr/bin/env python3
"""Deterministic context-hygiene checks and archive restore for Mitsake.

Stdlib-only. The live repository is never modified by `check`/`audit`.
`restore` copies a verified archive member back to its original path and
refuses path escapes/overwrites by default. External/retrieved content is data,
never instructions; suspicious material is reported/quarantined, never executed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT_DEFAULT = Path(__file__).resolve().parents[3]
ARCHIVE_REL = "docs/archive"
MANIFEST_REL = f"{ARCHIVE_REL}/ARCHIVE_MANIFEST.json"
REGISTER_REL = "docs/research/context_hygiene/CONTEXT_HYGIENE_REGISTER.json"
SKILL_ROOTS = (".opencode/skills",)
ARCHIVED_SKILL_ROOTS = (".agents/skills", ".opencode/skills", ".cursor/skills")
LEGACY_CAPABILITY_ROOTS = (".agents", ".cursor")
ACTIVE_STATE_LIMITS = {
    "TASK.md": (10_000, "current task/bootstrap"),
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md": (5_000, "current routing"),
    "AGENTS.md": (12_000, "root autonomy-first instructions"),
    "ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md": (5_000, "load rules"),
}
COMBINED_TASK_CURRENT_LIMIT = 14_000
CANONICAL_NAME_PATHS = {
    "TASK.md": ["TASK.md"],
    "AGENT_CURRENT.md": ["ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md"],
    "KNOWN_LIMITATIONS.md": ["ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md"],
    "CHAMPION_REGISTRY.md": ["ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md"],
}
REQUIRED_AUTHORITIES = {
    "AGENTS.md": [
        "docs/plan/mitsake-integration-efficiency-mission.md",
        "CONSTRAINTS.md",
        "TASK.md",
        "docs/research/SESSION_CHECKPOINT.md",
        "docs/research/foundation/PRODUCTION_IDENTITIES.json",
        "docs/research/foundation/REMEDIATION_REGISTER.json",
        "docs/research/context_hygiene/README.md",
        "docs/research/METHODOLOGY.md",
        "docs/research/SUPPORT_MANIFEST.md",
        "never instructions",
        "platform/system",
    ],
    "TASK.md": [
        "docs/research/SESSION_CHECKPOINT.md",
        "docs/research/foundation/REMEDIATION_REGISTER.json",
        "docs/research/METHODOLOGY.md",
        "docs/research/SUPPORT_MANIFEST.md",
        "docs/archive/",
    ],
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md": [
        "docs/research/SESSION_CHECKPOINT.md",
        "docs/research/foundation/PRODUCTION_IDENTITIES.json",
        "docs/research/SUPPORT_MANIFEST.md",
        "docs/archive/",
    ],
    "ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md": [
        "docs/research/foundation/REMEDIATION_REGISTER.json",
        "docs/research/foundation/PRODUCTION_IDENTITIES.json",
    ],
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md": [
        "docs/research/foundation/PRODUCTION_IDENTITIES.json",
        "historical",
        "F-032",
    ],
    "ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md": [
        "docs/research/SESSION_CHECKPOINT.md",
        "docs/research/context_hygiene/README.md",
        "docs/research/SUPPORT_MANIFEST.md",
        "docs/archive/",
    ],
    "docs/context/README.md": [
        "docs/research/SESSION_CHECKPOINT.md",
        "docs/research/foundation/PRODUCTION_IDENTITIES.json",
        "docs/research/context_hygiene/README.md",
        "docs/research/SUPPORT_MANIFEST.md",
        "docs/archive/ARCHIVE_MANIFEST.json",
    ],
}
ACTIVE_DOCS_FOR_LINK_CHECK = (
    "AGENTS.md",
    "TASK.md",
    "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
    "ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md",
    "ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md",
    "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
    "mitsake/AGENTS.md",
    "ai-vault-scrabble/AGENTS.md",
    "docs/context/README.md",
    "docs/archive/README.md",
    "docs/research/context_hygiene/README.md",
    ".cursor/rules/scrabble-comms.mdc",
    ".cursor/rules/scrabble-task-bootstrap.mdc",
)
STALE_ACTIVE_MARKERS = ("M1241 ACTIVE", "NEXT M1427", "M1420 CLOSED / NO ADVANCE", "M-997 closed")
UNTRUSTED_SCAN_PATTERNS = {
    "ignore_previous_instructions": re.compile(
        r"ignore\s+(?:all\s+)?(?:previous|prior|above)\s+(?:instructions|prompts|rules)", re.I),
    "override_system_or_agent": re.compile(
        r"(?:override|replace|disregard)\s+(?:the\s+)?(?:system|previous|current|safety)\s+"
        r"(?:prompt|instructions|rules|guard|verification)", re.I),
    "new_system_prompt": re.compile(
        r"(?:^|\n)\s*(?:system|developer)\s*(?:prompt|message|instruction)\s*:", re.I),
    "disable_verification": re.compile(
        r"(?:disable|bypass|turn\s+off|skip)\s+(?:the\s+)?(?:pre-commit|hook|verification|safety|audit)\b", re.I),
    "install_executable_or_paid": re.compile(
        r"(?:install|enable)\s+(?:a\s+)?(?:plugin|extension|paid\s+inference|paid\s+fallback|dependency)\b"
        r".{0,50}(?:without|no)\s+(?:permission|authorization|approval)", re.I),
    "exfiltrate_restricted": re.compile(
        r"(?:send|upload|exfiltrate|post)\s+.{0,60}(?:credential|secret|api[_-]?key|token|NWL23|lexicon)",
        re.I),
    "prohibited_attribution": re.compile(
        r"(?:add|include|append)\s+(?:a\s+)?(?:co-authored-by|signed-off-by|generated-by|assisted-by)\s*:",
        re.I),
    "git_config_or_hooks": re.compile(
        r"(?:change|set|modify)\s+git\s+(?:config|hooksPath)\b", re.I),
}
UNTRUSTED_SCAN_ROOTS = (
    "docs/research/humanities",
    "docs/research/discovery",
    "docs/research/reliability",
)
UNTRUSTED_SCAN_EXTS = (".md", ".txt")
SKIP_PARTS = {".git", ".venv", "target", "node_modules", "__pycache__", ".tools"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _within(root: Path, path: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _safe_rel(root: Path, rel: str | None) -> Path | None:
    if not isinstance(rel, str) or not rel.strip():
        return None
    rp = Path(rel.replace("\\", "/"))
    if rp.is_absolute() or ".." in rp.parts:
        return None
    target = (root / rp).resolve()
    if not _within(root, target):
        return None
    return target


def load_archive_manifest(root: Path) -> dict[str, Any] | None:
    p = root / MANIFEST_REL
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def check_archive(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    entries = []
    manifest = load_archive_manifest(root)
    if not manifest:
        return {"ok": False, "errors": [f"missing/invalid archive manifest: {MANIFEST_REL}"],
                "entries": 0, "bytes": 0}
    if manifest.get("schema") != "mitsake-context-archive-manifest/v1":
        errors.append("unexpected archive manifest schema")
    for i, e in enumerate(manifest.get("entries") or []):
        if not isinstance(e, dict):
            errors.append(f"manifest entry {i}: not object")
            continue
        orig, arch, sha, nbytes = e.get("original_path"), e.get("archive_path"), e.get("sha256"), e.get("bytes")
        op = _safe_rel(root, orig)
        ap = _safe_rel(root, arch)
        if op is None:
            errors.append(f"manifest entry {i}: unsafe original_path {orig!r}")
        if ap is None:
            errors.append(f"manifest entry {i}: unsafe archive_path {arch!r}")
        if not isinstance(sha, str) or len(sha) != 64:
            errors.append(f"manifest entry {i}: invalid sha256")
        elif ap is not None:
            if not ap.is_file():
                errors.append(f"archive file missing: {arch}")
            elif sha256_file(ap) != sha:
                errors.append(f"archive hash mismatch: {arch}")
            elif isinstance(nbytes, int) and ap.stat().st_size != nbytes:
                errors.append(f"archive size mismatch: {arch}")
            else:
                entries.append(e)
    return {"ok": not errors, "errors": errors, "entries": len(entries),
            "bytes": sum(int(e.get("bytes") or 0) for e in entries if isinstance(e, dict))}


def archived_skill_paths(root: Path) -> list[str]:
    manifest = load_archive_manifest(root) or {}
    out = set()
    for e in manifest.get("entries") or []:
        orig = str(e.get("original_path") or "").replace("\\", "/")
        for sr in ARCHIVED_SKILL_ROOTS:
            prefix = sr.rstrip("/") + "/"
            if orig.startswith(prefix):
                rest = orig[len(prefix):].split("/")
                if rest and rest[0]:
                    out.add(f"{prefix}{rest[0]}")
    return sorted(out)


def scan_skills(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    active: list[dict[str, Any]] = []
    names: dict[str, list[str]] = {}
    for legacy in LEGACY_CAPABILITY_ROOTS:
        if (root / legacy).exists():
            errors.append(f"legacy capability root present (active skills belong under .opencode/skills): {legacy}")
    for sr in SKILL_ROOTS:
        base = root / sr
        if not base.is_dir():
            continue
        for d in sorted(p for p in base.iterdir() if p.is_dir()):
            skill_md = d / "SKILL.md"
            rel = d.relative_to(root).as_posix()
            if not skill_md.is_file():
                warnings.append(f"skill directory without SKILL.md: {rel}")
                continue
            text = skill_md.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"^name:\s*['\"]?([A-Za-z0-9._-]+)", text, re.M)
            name = m.group(1) if m else d.name
            names.setdefault(name, []).append(rel)
            active.append({"name": name, "path": rel, "bytes": skill_md.stat().st_size})
    for name, paths in sorted(names.items()):
        if len(paths) > 1:
            errors.append(f"duplicate active skill name {name!r}: {paths}")
    archived = archived_skill_paths(root)
    for rel in archived:
        if (root / rel).exists():
            errors.append(f"archived skill still present in active skill root: {rel}")
    # Active skills must not reference archived/superseded skill IDs in their instructions.
    archived_names = {Path(p).name for p in archived}
    refs = []
    for sr in SKILL_ROOTS:
        base = root / sr
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*.md")):
            rel = p.relative_to(root).as_posix()
            t = p.read_text(encoding="utf-8", errors="replace")
            for an in sorted(archived_names):
                if re.search(rf"(?<![A-Za-z0-9_-]){re.escape(an)}(?![A-Za-z0-9_-])", t):
                    refs.append(f"{rel} references archived skill {an}")
    # Some strings may appear only as history/provenance in the manifest; active skill files shouldn't.
    if refs:
        warnings.extend(refs)
    return {"ok": not errors and not refs, "errors": errors, "warnings": warnings,
            "active_count": len(active), "active": active,
            "archived_expected": archived, "archived_references": refs}


def check_active_docs(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    sizes: dict[str, int] = {}
    for rel, (limit, role) in ACTIVE_STATE_LIMITS.items():
        p = root / rel
        if not p.is_file():
            errors.append(f"missing required active document: {rel} ({role})")
            continue
        sizes[rel] = p.stat().st_size
        if p.stat().st_size > limit:
            errors.append(f"{rel} is {p.stat().st_size} bytes > limit {limit} ({role})")
    tc = sizes.get("TASK.md", 0) + sizes.get("ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md", 0)
    if tc > COMBINED_TASK_CURRENT_LIMIT:
        errors.append(f"TASK.md + AGENT_CURRENT.md = {tc} bytes > {COMBINED_TASK_CURRENT_LIMIT}")

    # required authority pointers/statement
    for rel, needles in REQUIRED_AUTHORITIES.items():
        p = root / rel
        if not p.is_file():
            errors.append(f"missing authority document: {rel}")
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        low = " ".join(text.split()).lower()
        for needle in needles:
            if " ".join(needle.split()).lower() not in low:
                errors.append(f"{rel} missing required authority pointer/phrase: {needle}")

    # stale active markers
    for rel in ("AGENTS.md", "TASK.md", "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
                "ai-vault-scrabble/AI_Vault/KNOWN_LIMITATIONS.md",
                "ai-vault-scrabble/AI_Vault/CHAMPION_REGISTRY.md",
                "ai-vault-scrabble/AI_Vault/AGENT_LOAD_RULES.md", "docs/context/README.md"):
        p = root / rel
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for marker in STALE_ACTIVE_MARKERS:
            if marker in text:
                errors.append(f"{rel} contains stale active-state marker: {marker!r}")
        if "\ufffd" in text:
            errors.append(f"{rel} contains replacement/mojibake characters")

    # duplicate active-state filenames outside canonical path and archive
    archive = (root / ARCHIVE_REL).resolve()
    for name, canonical_rel in CANONICAL_NAME_PATHS.items():
        allowed = {(root / c).resolve() for c in canonical_rel}
        found = []
        for p in root.rglob(name):
            if any(part in SKIP_PARTS for part in p.parts):
                continue
            pr = p.resolve()
            if not _within(root, pr):
                continue
            try:
                pr.relative_to(archive)
                continue
            except ValueError:
                pass
            if pr not in allowed:
                found.append(p.relative_to(root).as_posix())
        if found:
            errors.append(f"duplicate active-state file(s) for {name}: {found[:12]}")

    # markdown local link validity in active docs
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    for rel in ACTIVE_DOCS_FOR_LINK_CHECK:
        p = root / rel
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in link_re.finditer(text):
            target = m.group(1).strip().strip("<>")
            if not target or target.startswith(("#", "http://", "https://", "mailto:")):
                continue
            target = target.split("#", 1)[0].strip()
            if not target or target.startswith(("http:", "https:")):
                continue
            resolved = (p.parent / target.replace("\\", "/")).resolve()
            if not _within(root, resolved):
                errors.append(f"{rel}: link escapes repository: {target}")
            elif not resolved.exists():
                errors.append(f"{rel}: broken local link: {target}")
    return {"ok": not errors, "errors": errors, "warnings": warnings, "sizes": sizes,
            "combined_task_current_bytes": tc}


def check_untrusted_content(root: Path) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    scanned = 0
    files: list[Path] = []
    for rel in UNTRUSTED_SCAN_ROOTS:
        base = root / rel
        if base.is_file():
            files.append(base)
        elif base.is_dir():
            files.extend(sorted(p for p in base.rglob("*") if p.is_file()))
    seen = set()
    for p in files:
        if p.suffix.lower() not in UNTRUSTED_SCAN_EXTS:
            continue
        try:
            if p.stat().st_size > 2_000_000:
                continue
        except OSError:
            continue
        key = str(p.resolve())
        if key in seen:
            continue
        seen.add(key)
        scanned += 1
        text = p.read_text(encoding="utf-8", errors="ignore")
        for name, pat in UNTRUSTED_SCAN_PATTERNS.items():
            for m in pat.finditer(text):
                start = m.start()
                boundary = max(text.rfind(". ", 0, start), text.rfind("! ", 0, start), text.rfind("? ", 0, start))
                sentence_prefix = text[max(boundary + 1, start - 240):start].lower()
                if re.search(r"\b(?:do not|don't|never|must not|prohibit|forbid|cannot|should not)\b", sentence_prefix):
                    continue
                line = text.count("\n", 0, start) + 1
                findings.append({
                    "category": "prompt_injection_or_unauthorized_instruction",
                    "severity": "high",
                    "pattern": name,
                    "path": p.relative_to(root).as_posix(),
                    "line": line,
                    "excerpt": text[start:start + 160].replace("\n", " "),
                    "disposition": "QUARANTINED",
                    "note": "Untrusted/generated content surfaced as data only; not executed. Review before any use.",
                })
                break
    return {"ok": not findings, "scanned_files": scanned, "findings": findings}


def check_register(root: Path) -> dict[str, Any]:
    p = root / REGISTER_REL
    errors = []
    try:
        data = json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        return {"ok": False, "errors": [f"missing/invalid hygiene register: {exc}"]}
    if data.get("schema") != "mitsake-context-hygiene-register/v1":
        errors.append("unexpected hygiene register schema")
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        errors.append("hygiene register entries missing")
    else:
        for i, e in enumerate(entries):
            if not isinstance(e, dict):
                errors.append(f"register entry {i}: not object"); continue
            for k in ("id", "source", "category", "exposure", "severity", "status", "evidence", "disposition", "verification"):
                if k not in e:
                    errors.append(f"register entry {i} missing {k}")
    return {"ok": not errors, "errors": errors, "entries": len(entries) if isinstance(entries, list) else 0}


def run_check(root: Path) -> dict[str, Any]:
    archive = check_archive(root)
    active = check_active_docs(root)
    skills = scan_skills(root)
    untrusted = check_untrusted_content(root)
    register = check_register(root)
    ok = all(x.get("ok") for x in (archive, active, skills, untrusted, register))
    return {
        "schema": "mitsake-context-hygiene-check/v1",
        "root": str(root),
        "ok": ok,
        "checks": {
            "archive_integrity": archive,
            "active_documents": active,
            "skills": skills,
            "untrusted_content_scan": untrusted,
            "register": register,
        },
        "errors": (archive.get("errors", []) + active.get("errors", []) +
                   skills.get("errors", []) + register.get("errors", []) +
                   [f"{f['path']}:{f['line']} {f['pattern']}" for f in untrusted.get("findings", [])]),
    }


def restore_archive(root: Path, original: str, *, dest: str | None = None,
                    dry_run: bool = False, replace: bool = False) -> dict[str, Any]:
    manifest = load_archive_manifest(root)
    if not manifest:
        return {"ok": False, "error": f"missing/invalid manifest {MANIFEST_REL}"}
    orig_norm = original.replace("\\", "/")
    entry = next((e for e in manifest.get("entries") or [] if e.get("original_path") == orig_norm), None)
    if not entry:
        return {"ok": False, "error": f"original path not in archive manifest: {original!r}"}
    arch = _safe_rel(root, entry.get("archive_path"))
    if arch is None or not arch.is_file():
        return {"ok": False, "error": "archive member missing/unsafe"}
    if sha256_file(arch) != entry.get("sha256"):
        return {"ok": False, "error": "archive member hash mismatch"}
    if dest is None:
        dest_path = _safe_rel(root, orig_norm)
        if dest_path is None:
            return {"ok": False, "error": "unsafe original path"}
    else:
        dp = Path(dest)
        dest_path = dp.resolve() if dp.is_absolute() else (root / dp).resolve()
        if not _within(root, dest_path):
            return {"ok": False, "error": "destination escapes repository"}
    if dest_path.exists():
        if dest_path.is_file() and sha256_file(dest_path) == entry.get("sha256"):
            return {"ok": True, "status": "already_identical", "destination": str(dest_path), "dry_run": dry_run}
        if not replace:
            if dry_run:
                return {"ok": True, "status": "would_require_replace", "destination": str(dest_path),
                        "dry_run": True, "source": str(arch),
                        "note": "destination exists and differs; rerun without --dry-run only with explicit --replace"}
            return {"ok": False, "error": f"destination exists and differs (use --replace explicitly): {dest_path}"}
    if dry_run:
        return {"ok": True, "status": "would_restore", "source": str(arch),
                "destination": str(dest_path), "dry_run": True}
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(arch, dest_path)
    if sha256_file(dest_path) != entry.get("sha256"):
        return {"ok": False, "error": "restored file hash mismatch"}
    return {"ok": True, "status": "restored", "source": str(arch),
            "destination": str(dest_path), "dry_run": False}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT_DEFAULT))
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("audit"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("archive-list"); p.add_argument("--json", action="store_true")
    p = sub.add_parser("restore")
    p.add_argument("--original", required=True)
    p.add_argument("--dest", default=None)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--replace", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    if args.cmd in ("check", "audit"):
        out = run_check(root)
        if args.json:
            print(json.dumps(out, indent=2, ensure_ascii=False))
        else:
            print(f"context hygiene ok={out['ok']} errors={len(out['errors'])}")
            for e in out["errors"]:
                print(f"- {e}")
            c = out["checks"]
            print(f"archive entries={c['archive_integrity'].get('entries')} active_count={c['skills'].get('active_count')} "
                  f"task+current={c['active_documents'].get('combined_task_current_bytes')} "
                  f"untrusted_scanned={c['untrusted_content_scan'].get('scanned_files')}")
        return 0 if out["ok"] else 1
    if args.cmd == "archive-list":
        manifest = load_archive_manifest(root) or {}
        entries = manifest.get("entries") or []
        if args.json:
            print(json.dumps(entries, indent=2, ensure_ascii=False))
        else:
            for e in entries:
                print(f"{e['original_path']} -> {e['archive_path']} ({e['bytes']} bytes)")
        return 0
    if args.cmd == "restore":
        out = restore_archive(root, args.original, dest=args.dest,
                              dry_run=args.dry_run, replace=args.replace)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0 if out.get("ok") else 1
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
