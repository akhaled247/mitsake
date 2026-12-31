#!/usr/bin/env python3
"""Autonomy-first harness support entry point (stdlib only, local only).

Mechanical support for common research/development needs:
  brief          compact repo/seed/job/support-request status
  capabilities   read the support manifest and verify referenced paths
  snapshot       capture git/environment/artifact provenance automatically
  capture        auto-create a validated lightweight exploration/development record
  seed-next      report the next unused official seed
  seed-reserve   append a fresh RESERVED_NOT_INVOKED ledger row safely
  seed-transition change a ledger row through the legal lifecycle
  changes        compact Git status/log/diff briefing (+ optional symbol map)
  artifacts      bounded, auto-refreshed research artifact metadata search
  agent-usage    compact latest Codex/Astra rollout usage and rate limits
  verify         verify the support manifest and referenced paths

No network, LLM calls, dependencies, engine edits, or official-seed mutation
except the explicit seed-reserve/seed-transition commands.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT_DEFAULT = HERE.parents[2]
RESEARCH = HERE.parent
RELIABILITY_DIR = RESEARCH / "reliability"
SUPPORT_MANIFEST_REL = "docs/research/SUPPORT_MANIFEST.md"
SEED_LEDGER_REL = "docs/plan/benchmark-seeds.md"

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(RELIABILITY_DIR))

import reliability_gate as rg  # noqa: E402

try:
    import research_evidence as ev  # noqa: E402
except Exception:  # pragma: no cover - optional status provider
    ev = None


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------

def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def rel_path(root: Path, path: Path) -> str:
    try:
        return str(path.resolve().relative_to(root.resolve())).replace("\\", "/")
    except Exception:
        return str(path).replace("\\", "/")


def git_info(root: Path) -> dict[str, Any]:
    def run(*args: str) -> tuple[int, str, str]:
        try:
            r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=15)
            return r.returncode, r.stdout, r.stderr
        except Exception as exc:
            return 2, "", str(exc)

    head_rc, head, _ = run("rev-parse", "HEAD")
    branch_rc, branch, _ = run("rev-parse", "--abbrev-ref", "HEAD")
    status_rc, status, _ = run("status", "--porcelain")
    dirty_lines = [ln for ln in (status or "").splitlines() if ln.strip()] if status_rc == 0 else []
    return {
        "head": head.strip() if head_rc == 0 else None,
        "head_short": head.strip()[:8] if head_rc == 0 and head.strip() else None,
        "branch": branch.strip() if branch_rc == 0 else None,
        "dirty": bool(dirty_lines) if status_rc == 0 else None,
        "dirty_count": len(dirty_lines) if status_rc == 0 else None,
    }


def artifact_record(root: Path, value: str) -> dict[str, Any]:
    p = Path(value)
    if not p.is_absolute():
        p = root / p
    rec: dict[str, Any] = {"path": value, "exists": p.is_file(), "is_dir": p.is_dir()}
    if p.is_file():
        try:
            rec["bytes"] = p.stat().st_size
            rec["sha256"] = sha256_file(p)
        except OSError as exc:
            rec["error"] = str(exc)
    return rec


def snapshot(root: Path, artifacts: list[str] | None = None) -> dict[str, Any]:
    env = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
    }
    for key in ("SCRABBLE_ENGINE", "SCRABBLE_NATIVE", "PYO3_PYTHON"):
        if os.environ.get(key):
            env[key] = os.environ[key]
    return {
        "schema": "mitsake-provenance-snapshot/v1",
        "captured_at": utc_now(),
        "git": git_info(root),
        "environment": env,
        "artifacts": [artifact_record(root, a) for a in (artifacts or [])],
    }


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, path)
    finally:
        try:
            if os.path.exists(tmp):
                os.unlink(tmp)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Seed ledger helpers (deterministic, append-only lifecycle)
# ---------------------------------------------------------------------------

SEED_ROW_RE = re.compile(r"^\s*\|")
SEED_RANGE_RE = re.compile(r"(?<!\d)(\d{8})\s*(?:[-–—]|to)\s*(\d{8})(?!\d)")
SEED_NUM_RE = re.compile(r"(?<!\d)(\d{8})(?!\d)")


def canonical_exp(value: Any) -> str | None:
    m = re.search(r"(?<![A-Za-z0-9])M[-_]?(\d{3,4}[A-Za-z]?)(?![0-9])", str(value or ""), re.I)
    return f"M{m.group(1).upper()}" if m else None


def ledger_path(root: Path) -> Path:
    return root / SEED_LEDGER_REL


def ledger_rows(root: Path) -> list[dict[str, Any]]:
    p = ledger_path(root)
    if not p.is_file():
        return []
    rows: list[dict[str, Any]] = []
    for idx, line in enumerate(p.read_text(encoding="utf-8-sig", errors="replace").splitlines()):
        if not SEED_ROW_RE.match(line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or not cells[0].isdigit():
            continue
        try:
            start = int(cells[0])
            count = int(cells[1]) if cells[1].isdigit() else None
            end = int(cells[2]) if cells[2].isdigit() else (start + count - 1 if count else start)
        except ValueError:
            continue
        desc = " | ".join(cells[4:]) if len(cells) > 4 else ""
        rows.append({
            "line_index": idx, "line": line, "start": start, "end": end,
            "count": count, "status": cells[3], "description": desc,
            "experiment": canonical_exp(desc),
        })
    return rows


def ledger_intervals(root: Path) -> tuple[list[tuple[int, int]], set[int]]:
    """Return conservative occupied seed intervals and every 8-digit seed seen."""
    p = ledger_path(root)
    rows = ledger_rows(root)
    intervals: list[tuple[int, int]] = [(r["start"], r["end"]) for r in rows]
    nums: set[int] = set()
    if p.is_file():
        text = p.read_text(encoding="utf-8-sig", errors="replace")
        for m in SEED_RANGE_RE.finditer(text):
            a, b = int(m.group(1)), int(m.group(2))
            if a <= b and b - a <= 100_000:
                intervals.append((a, b))
        for m in SEED_NUM_RE.finditer(text):
            n = int(m.group(1))
            nums.add(n)
            intervals.append((n, n))
    return intervals, nums


def next_free_seed(root: Path) -> int:
    """Next free seed in the active official ledger band (20300000-20399999).

    Older ledger rows include retired high-numbered historical blocks (for
    example 111910000+) that should not push new official blocks out of the
    current convention. Overlap checks still cover every numeric seed in the file.
    """
    intervals, _ = ledger_intervals(root)
    official = [(a, b) for a, b in intervals if 20_300_000 <= b <= 20_399_999]
    if not official:
        return 20_300_000
    return max(b for _, b in official) + 1


def _check_overlap(root: Path, start: int, end: int) -> list[dict[str, Any]]:
    intervals, _ = ledger_intervals(root)
    hits = []
    for a, b in intervals:
        if not (end < a or start > b):
            hits.append({"start": a, "end": b})
    # de-duplicate while preserving order
    seen, out = set(), []
    for h in hits:
        key = (h["start"], h["end"])
        if key not in seen:
            seen.add(key)
            out.append(h)
    return out[:12]


def seed_reserve(root: Path, experiment: str, count: int, description: str,
                 start: int | None = None, status: str = "RESERVED_NOT_INVOKED",
                 dry_run: bool = False) -> dict[str, Any]:
    exp = canonical_exp(experiment)
    if not exp:
        raise ValueError("seed reservation requires an M#### experiment id")
    if count < 1 or count > 100_000:
        raise ValueError("count must be between 1 and 100000")
    if status != "RESERVED_NOT_INVOKED":
        raise ValueError("new reservations must start as RESERVED_NOT_INVOKED")
    description = " ".join(str(description or "").split()).replace("|", "/").strip()
    if not description:
        raise ValueError("description is required")
    if start is None:
        start = next_free_seed(root)
    if start < 0:
        raise ValueError("start must be non-negative")
    end = start + count - 1
    overlaps = _check_overlap(root, start, end)
    if overlaps:
        raise ValueError(f"seed range {start}-{end} overlaps existing/locked seeds: {overlaps}")
    if exp not in description:
        description = f"{exp} {description}"
    row = f"| {start} | {count} | {end} | {status} | {description} |"
    p = ledger_path(root)
    if not dry_run:
        p.parent.mkdir(parents=True, exist_ok=True)
        existing = p.read_text(encoding="utf-8-sig", errors="replace") if p.is_file() else ""
        prefix = ""
        if not existing:
            prefix = "# Benchmark seed registry\n\n"
        elif not existing.endswith("\n"):
            prefix = "\n"
        with p.open("a", encoding="utf-8", newline="\n") as f:
            f.write(prefix + row + "\n")
    return {
        "schema": "mitsake-seed-reservation/v1", "experiment": exp, "start": start,
        "count": count, "end": end, "status": status, "description": description,
        "row": row, "dry_run": dry_run, "ledger": SEED_LEDGER_REL,
    }


def seed_transition(root: Path, experiment: str, start: int, to_status: str,
                    evidence: str | None = None, dry_run: bool = False) -> dict[str, Any]:
    exp = canonical_exp(experiment)
    if not exp:
        raise ValueError("seed transition requires an M#### experiment id")
    allowed = {
        ("RESERVED_NOT_INVOKED", "INVOKED_RETIRED"),
        ("INVOKED_RETIRED", "CONSUMED"),
    }
    p = ledger_path(root)
    if not p.is_file():
        raise ValueError(f"seed ledger not found: {p}")
    text = p.read_text(encoding="utf-8-sig", errors="replace")
    lines = text.splitlines()
    matches = [r for r in ledger_rows(root) if r["start"] == start and r["experiment"] == exp]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one ledger row for {exp} starting {start}; found {len(matches)}")
    row = matches[0]
    old = row["status"]
    if (old, to_status) not in allowed:
        raise ValueError(f"illegal seed transition {old} -> {to_status}")
    ev_path = None
    if to_status == "CONSUMED":
        if not evidence:
            raise ValueError("CONSUMED requires --evidence pointing to the completed summary/evidence artifact")
        ep = Path(evidence)
        if not ep.is_absolute():
            ep = root / ep
        if not ep.is_file() or ep.stat().st_size == 0:
            raise ValueError(f"CONSUMED evidence artifact missing or empty: {evidence}")
        ev_path = rel_path(root, ep)
    parts = row["line"].split("|")
    parts[4] = f" {to_status} "
    new_line = "|".join(parts)
    lines[row["line_index"]] = new_line
    if not dry_run:
        atomic_write_text(p, "\n".join(lines) + "\n")
    return {
        "schema": "mitsake-seed-transition/v1", "experiment": exp, "start": start,
        "from": old, "to": to_status, "evidence": ev_path, "dry_run": dry_run,
        "ledger": SEED_LEDGER_REL, "row": new_line,
    }


# ---------------------------------------------------------------------------
# Support manifest + brief
# ---------------------------------------------------------------------------

def manifest_path(root: Path) -> Path:
    return root / SUPPORT_MANIFEST_REL


def parse_capabilities(root: Path) -> list[dict[str, str]]:
    p = manifest_path(root)
    if not p.is_file():
        return []
    rows: list[dict[str, str]] = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            continue
        if cells[0].lower() in ("operation", "intent") or set(cells[0]) <= {"-", " "}:
            continue
        rows.append({
            "intent": cells[0], "status": cells[1], "invoke": cells[2],
            "output": cells[3], "limits": " | ".join(cells[4:]),
        })
    return rows


def verify_capabilities(root: Path) -> dict[str, Any]:
    rows = parse_capabilities(root)
    errors: list[str] = []
    if not manifest_path(root).is_file():
        errors.append(f"missing manifest: {SUPPORT_MANIFEST_REL}")
    path_re = re.compile(r"(?:docs|mitsake|observability)/[A-Za-z0-9_./-]+\.(?:py|md|json)")
    checked: set[str] = set()
    for row in rows:
        for match in path_re.findall(row.get("invoke", "")):
            rel = match.rstrip(".,;)`")
            if rel in checked:
                continue
            checked.add(rel)
            if not (root / rel).exists():
                errors.append(f"manifest references missing path: {rel} ({row.get('intent')})")
        if not row.get("invoke"):
            errors.append(f"manifest row lacks invocation: {row.get('intent')}")
    if not rows:
        errors.append("manifest has no capability rows")
    return {
        "schema": "mitsake-support-manifest-verification/v1",
        "ok": not errors, "errors": errors, "operations": len(rows),
        "checked_paths": sorted(checked), "manifest": SUPPORT_MANIFEST_REL,
    }


def _read_experiments(root: Path, limit: int = 4) -> list[dict[str, Any]]:
    p = root / "docs" / "research" / "EXPERIMENTS.jsonl"
    if not p.is_file():
        return []
    text = p.read_text(encoding="utf-8-sig", errors="replace")
    objs = ev.iter_json_objects(text)[0] if ev is not None else []
    out = []
    for rec in objs[-limit:]:
        out.append({
            "experiment": rec.get("experiment") or rec.get("id"),
            "date": rec.get("date"),
            "outcome": str(rec.get("outcome") or "")[:180],
            "artifact": rec.get("artifact"),
        })
    return out


def _open_requests(root: Path) -> list[dict[str, Any]]:
    d = root / "docs" / "research" / "support" / "handoff" / "requests"
    out = []
    if not d.is_dir():
        return out
    for p in sorted(d.glob("*.json")):
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if obj.get("status") in ("pending", "running", "blocked", "failed"):
            out.append({"id": obj.get("request_id") or p.stem, "status": obj.get("status"),
                        "question": str(obj.get("scientific_question") or "")[:140],
                        "priority": obj.get("priority")})
    return out


def brief(root: Path) -> dict[str, Any]:
    jobs: dict[str, Any] = {"running_jobs": None, "timing_sensitive_active": None, "recent_arms": []}
    if ev is not None:
        try:
            st = ev.progress_status(root)
            jobs = {
                "running_jobs": st.get("running_jobs"),
                "timing_sensitive_active": st.get("timing_sensitive_active"),
                "recent_arms": st.get("recent_arms", [])[:3],
                "advisory": st.get("advisory"),
            }
        except Exception as exc:
            jobs["error"] = str(exc)
    try:
        next_seed = next_free_seed(root)
    except Exception:
        next_seed = None
    return {
        "schema": "mitsake-harness-brief/v1",
        "generated_at": utc_now(),
        "git": git_info(root),
        "seed": {
            "next_free": next_seed,
            "ledger": SEED_LEDGER_REL,
            "hint": "seed-reserve/seed-transition manage lifecycle; never reuse consumed/retired blocks",
        },
        "work": jobs,
        "latest_experiments": _read_experiments(root),
        "open_support_requests": _open_requests(root),
        "read_next": ["AGENTS.md", "TASK.md", "ai-vault-scrabble/AI_Vault/AGENT_CURRENT.md",
                      "CONSTRAINTS.md", SUPPORT_MANIFEST_REL],
        "support_manifest": SUPPORT_MANIFEST_REL,
    }


# ---------------------------------------------------------------------------
# Lightweight record capture
# ---------------------------------------------------------------------------

def capture_record(root: Path, args: argparse.Namespace) -> dict[str, Any]:
    stage = args.stage
    if stage not in ("exploration", "mechanism_development"):
        raise ValueError("capture supports lightweight stages exploration/mechanism_development only")
    artifacts = list(args.artifact or [])
    if not artifacts:
        raise ValueError("at least one --artifact path is required")
    snap = snapshot(root, artifacts)
    rec: dict[str, Any] = {
        "schema": f"mitsake-{'exploration' if stage == 'exploration' else 'mechanism-development'}-record/v1",
        "research_stage": stage,
        "experiment_id": args.id,
        "date": snap["captured_at"][:10],
        "claim_scope": args.claim_scope or ("exploratory_only" if stage == "exploration" else "mechanism_development_only"),
        "investigation": args.investigation,
        "observations": args.observations,
        "uncertainty": args.uncertainty,
        "artifacts": artifacts,
        "provenance": {
            "revision": snap["git"].get("head") or "unversioned-worktree",
            "revision_short": snap["git"].get("head_short"),
            "branch": snap["git"].get("branch"),
            "dirty": snap["git"].get("dirty"),
            "dirty_count": snap["git"].get("dirty_count"),
            "environment": snap["environment"],
            "captured_at": snap["captured_at"],
            "generated_by": "docs/research/tools/harness_support.py capture",
            "artifact_metadata": snap["artifacts"],
        },
        "privileged_information": bool(args.privileged),
    }
    if stage == "exploration":
        rec["question"] = args.question or args.hypothesis
    else:
        rec["hypothesis"] = args.hypothesis or args.question
        rec["mechanism"] = args.mechanism
        rec["assumptions"] = list(args.assumption or [])
    if args.next_step:
        rec["next_step"] = args.next_step
    if args.isolation:
        rec["isolation"] = args.isolation
    elif args.privileged:
        rec["isolation"] = "privileged_diagnostic_only"
    if args.prior:
        rec["prior_experiment_ids"] = list(args.prior)
    if args.material_differences:
        rec["material_differences"] = args.material_differences
    if args.extra_file:
        extra = json.loads(Path(args.extra_file).read_text(encoding="utf-8"))
        if not isinstance(extra, dict):
            raise ValueError("--extra-file must contain a JSON object")
        for k, v in extra.items():
            if k not in rec:
                rec[k] = v
    errors, warnings = rg.check_record_data(rec)
    if errors:
        raise ValueError("record validation failed: " + "; ".join(errors))
    out = Path(args.out) if args.out else root / "docs" / "research" / "reliability" / "records" / f"{args.id}.json"
    if not out.is_absolute():
        out = root / out
    if out.exists() and not args.overwrite:
        raise ValueError(f"output exists (use --overwrite to replace): {rel_path(root, out)}")
    if not args.dry_run:
        atomic_write_text(out, json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    return {
        "schema": "mitsake-record-capture/v1", "ok": True, "record_path": rel_path(root, out),
        "research_stage": stage, "warnings": warnings, "dry_run": bool(args.dry_run),
        "provenance_revision": rec["provenance"].get("revision_short"),
    }



# ---------------------------------------------------------------------------
# Git change briefing, artifact index, and Codex usage
# ---------------------------------------------------------------------------

def _git_capture(root: Path, *args: str) -> tuple[int, str]:
    try:
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=30)
        return r.returncode, r.stdout
    except Exception:
        return 2, ""


def changes_brief(root: Path, base: str = "HEAD", limit: int = 10, include_symbols: bool = False) -> dict[str, Any]:
    info = git_info(root)
    rc_log, commits_out = _git_capture(
        root, "log", f"-n{max(1, limit)}", "--date=short", "--pretty=format:%h%x09%ad%x09%s",
        *( [f"{base}..HEAD"] if base != "HEAD" else [] ),
    )
    commits = []
    if rc_log == 0:
        for line in commits_out.splitlines():
            parts = line.split("\t", 2)
            if len(parts) == 3:
                commits.append({"hash": parts[0], "date": parts[1], "subject": parts[2]})
    rc_stat, stat_out = _git_capture(root, "diff", "--stat", base, "--")
    rc_names, names_out = _git_capture(root, "diff", "--name-status", base, "--")
    rc_staged, staged_out = _git_capture(root, "diff", "--cached", "--stat")
    rc_untracked, untracked_out = _git_capture(root, "ls-files", "--others", "--exclude-standard")
    rc_status, status_out = _git_capture(root, "status", "--porcelain")
    name_rows = []
    if rc_names == 0:
        for line in names_out.splitlines():
            parts = line.split("\t")
            if len(parts) >= 2:
                name_rows.append({"status": parts[0], "path": parts[-1]})
    untracked = [x for x in untracked_out.splitlines() if x.strip()] if rc_untracked == 0 else []
    status_rows = [x for x in status_out.splitlines() if x.strip()] if rc_status == 0 else []
    result: dict[str, Any] = {
        "schema": "mitsake-git-change-brief/v1", "generated_at": utc_now(), "base": base,
        "git": info,
        "commits": commits,
        "diff_stat": (stat_out.strip().splitlines() if rc_stat == 0 else []),
        "staged_stat": (staged_out.strip().splitlines() if rc_staged == 0 else []),
        "changed_files": name_rows[:60],
        "changed_files_total": len(name_rows),
        "untracked": untracked[:40],
        "untracked_total": len(untracked),
        "status_sample": status_rows[:40],
        "status_dirty_count": len(status_rows),
    }
    if include_symbols:
        try:
            import code_nav
            sym = code_nav.changed_symbols(root, base=base, scope="engine", limit=40)
            result["changed_symbols"] = [
                {"path": f["path"], "status": f["status"],
                 "symbols": [{"name": x.get("name"), "kind": x.get("kind"), "line": x.get("line"),
                              "end_line": x.get("end_line")} for x in f.get("symbols", [])]}
                for f in sym.get("files", []) if f.get("symbols") or f.get("status") == "??"
            ]
        except Exception as exc:
            result["changed_symbols_error"] = str(exc)
    return result


def format_changes(data: dict[str, Any]) -> str:
    g = data.get("git") or {}
    lines = [f"Git: {g.get('branch')} @ {g.get('head_short') or (g.get('head') or '')[:8]} (dirty={g.get('dirty')}, files={g.get('dirty_count')})"]
    if data.get("commits"):
        lines.append("Commits:")
        for c in data["commits"]:
            lines.append(f"- {c['hash']} {c['date']} {c['subject']}")
    if data.get("diff_stat"):
        lines.append("Working diff vs " + str(data.get("base")) + ":")
        lines.extend(data["diff_stat"][-8:])
    if data.get("staged_stat"):
        lines.append("Staged:")
        lines.extend(data["staged_stat"][-6:])
    if data.get("changed_files"):
        shown = data["changed_files"][:15]
        lines.append(f"Changed files ({data.get('changed_files_total', len(shown))}):")
        for r in shown:
            lines.append(f"- {r['status']} {r['path']}")
        if data.get("changed_files_total", len(shown)) > len(shown):
            lines.append(f"  ... +{data['changed_files_total'] - len(shown)} more")
    if data.get("untracked"):
        shown = data["untracked"][:10]
        lines.append(f"Untracked ({data.get('untracked_total', len(shown))}):")
        for x in shown:
            lines.append(f"- {x}")
        if data.get("untracked_total", len(shown)) > len(shown):
            lines.append(f"  ... +{data['untracked_total'] - len(shown)} more")
    if data.get("changed_symbols"):
        lines.append("Changed symbols:")
        for row in data["changed_symbols"][:12]:
            names = ", ".join(f"{s['name']}@{s['line']}" for s in row.get("symbols", [])[:8])
            lines.append(f"- {row['path']}: {names}" if names else f"- {row['path']} ({row.get('status')})")
    return "\n".join(lines)


ARTIFACT_ROOTS = (
    "docs/research/discovery",
    "docs/research/reliability/records",
    "docs/research/reliability/matrices",
    "docs/research/support/handoff/requests",
    "ai-vault-scrabble/AI_Vault/experiments",
    "mitsake/scripts",
)
ARTIFACT_CACHE_REL = "docs/research/tools/index/artifact_index.json"
ARTIFACT_EXTS = {".md", ".json", ".jsonl", ".py"}
ART_ID_RE = re.compile(r"(?<![A-Za-z0-9])((?:EXPL|DEV)-?\d{3,4}|M-?\d{3,4}|EX-?\d{2,4})(?![0-9])", re.I)


def _rel_fast(root: Path, path: str) -> str:
    try:
        return os.path.relpath(path, root).replace("\\", "/")
    except Exception:
        return str(path).replace("\\", "/")


def artifact_dir_signature(root: Path) -> str:
    """Cheap directory structure/mtime fingerprint (no per-file stat)."""
    items: list[str] = []
    for rel_root in ARTIFACT_ROOTS:
        base = root / rel_root
        if not base.is_dir():
            items.append(f"{rel_root}:missing")
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in ("__pycache__", ".git", ".venv", "target"))
            try:
                st = os.stat(dirpath)
                items.append(f"{_rel_fast(root, dirpath)}:{st.st_mtime_ns}:{len(filenames)}")
            except OSError:
                pass
    return hashlib.sha256("|".join(items).encode("utf-8", errors="replace")).hexdigest()


def _scan_artifacts_slow(root: Path) -> list[dict[str, Any]]:
    rows = []
    for rel_root in ARTIFACT_ROOTS:
        base = root / rel_root
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames if d not in ("__pycache__", ".git", ".venv", "target"))
            for fn in filenames:
                suffix = os.path.splitext(fn)[1].lower()
                if suffix not in ARTIFACT_EXTS:
                    continue
                fp = os.path.join(dirpath, fn)
                try:
                    st = os.stat(fp)
                except OSError:
                    continue
                relp = _rel_fast(root, fp)
                m = ART_ID_RE.search(fn) or ART_ID_RE.search(relp)
                rows.append({
                    "path": relp, "name": fn,
                    "id": (m.group(1).upper().replace("-", "") if m else None),
                    "kind": suffix.lstrip("."),
                    "mtime": dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).replace(microsecond=0).isoformat(),
                    "mtime_epoch": int(st.st_mtime), "size": st.st_size,
                })
    rows.sort(key=lambda r: (r["mtime_epoch"], r["path"]), reverse=True)
    return rows


def scan_artifacts(root: Path, refresh: bool = False) -> dict[str, Any]:
    cache = root / ARTIFACT_CACHE_REL
    sig = artifact_dir_signature(root)
    if not refresh and cache.is_file():
        try:
            cached = json.loads(cache.read_text(encoding="utf-8"))
            if (isinstance(cached, dict) and cached.get("schema") == "mitsake-artifact-index/v1"
                    and cached.get("roots") == list(ARTIFACT_ROOTS)
                    and cached.get("dir_signature") == sig and isinstance(cached.get("rows"), list)):
                return cached
        except Exception:
            pass
    rows = _scan_artifacts_slow(root)
    fingerprint = hashlib.sha256(
        "\n".join(f"{r['path']}\t{r['mtime_epoch']}\t{r['size']}" for r in rows).encode("utf-8")
    ).hexdigest()
    data = {"schema": "mitsake-artifact-index/v1", "generated_at": utc_now(),
            "roots": list(ARTIFACT_ROOTS), "dir_signature": sig, "count": len(rows),
            "fingerprint": fingerprint, "rows": rows}
    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    except OSError:
        pass
    return data


def query_artifacts(root: Path, query: str | None = None, since: str | None = None,
                    kind: str | None = None, limit: int = 20, refresh: bool = False) -> dict[str, Any]:
    data = scan_artifacts(root, refresh=refresh)
    pattern = re.compile(query, re.I) if query else None
    cutoff = None
    if since:
        try:
            if since.endswith("Z"):
                since = since[:-1] + "+00:00"
            cutoff = dt.datetime.fromisoformat(since)
            if cutoff.tzinfo is None:
                cutoff = cutoff.replace(tzinfo=dt.timezone.utc)
        except ValueError:
            raise ValueError(f"invalid --since timestamp: {since}; use ISO date/time")
    rows = []
    for r in data["rows"]:
        if pattern and not pattern.search(f"{r['id'] or ''} {r['path']}"):
            continue
        if kind and r["kind"] != kind.lower().lstrip("."):
            continue
        if cutoff and r["mtime_epoch"] < cutoff.timestamp():
            continue
        rows.append(r)
    returned = rows[:max(1, limit)]
    return {"schema": "mitsake-artifact-query/v1", "query": query, "since": since, "kind": kind,
            "index": ARTIFACT_CACHE_REL, "total_indexed": data["count"], "matched": len(rows),
            "returned": len(returned), "truncated": len(rows) > len(returned), "artifacts": returned}


def latest_codex_rollout() -> Path | None:
    env = os.environ.get("CODEX_ROLLOUT_PATH")
    if env and Path(env).is_file():
        return Path(env)
    base = Path.home() / ".codex" / "sessions"
    if not base.is_dir():
        return None
    files = sorted(base.rglob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None


def codex_usage(rollout: Path | None = None, tail_mb: int = 4) -> dict[str, Any]:
    p = rollout or latest_codex_rollout()
    if not p or not p.is_file():
        raise ValueError("no Codex rollout file found; pass --rollout")
    # Read a bounded tail and keep only the most recent usage/rate-limit records.
    with p.open("rb") as f:
        f.seek(0, os.SEEK_END)
        size = f.tell()
        f.seek(max(0, size - max(1, tail_mb) * 1024 * 1024))
        raw = f.read().decode("utf-8", errors="replace")
    last_token_count = None
    last_usage_record = None
    last_ts = None
    for line in raw.splitlines():
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        last_ts = obj.get("timestamp") or last_ts
        pl = obj.get("payload") or {}
        if not isinstance(pl, dict):
            continue
        if obj.get("type") == "event_msg" and pl.get("type") == "token_count":
            last_token_count = {"timestamp": obj.get("timestamp"), **pl}
        elif obj.get("type") == "token_usage_record":
            last_usage_record = {"timestamp": obj.get("timestamp"), **pl}
    if not last_token_count and not last_usage_record:
        raise ValueError(f"no usage records found in {p}")
    info = (last_token_count or {}).get("info") or {}
    rl = (last_token_count or {}).get("rate_limits") or {}
    usage = last_usage_record or {}
    result = {
        "schema": "mitsake-codex-usage/v1", "rollout": str(p), "last_timestamp": last_ts,
        "model": usage.get("model") or info.get("model"),
        "context_window": info.get("model_context_window"),
        "last_token_usage": info.get("last_token_usage") or usage.get("usage"),
        "total_token_usage": info.get("total_token_usage") or usage.get("thread_token_usage"),
        "rate_limits": {
            "limit_id": rl.get("limit_id"), "plan_type": rl.get("plan_type"),
            "primary": rl.get("primary"), "secondary": rl.get("secondary"),
            "credits": rl.get("credits"), "rate_limit_reached_type": rl.get("rate_limit_reached_type"),
        } if rl else None,
    }
    return result


def format_usage(data: dict[str, Any]) -> str:
    lines = [f"Rollout: {Path(data['rollout']).name} last={data.get('last_timestamp')} model={data.get('model')} context_window={data.get('context_window')}"]
    if data.get("last_token_usage"):
        u = data["last_token_usage"]
        lines.append("Last usage: " + " ".join(f"{k}={u.get(k)}" for k in ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens", "total_tokens") if k in u))
    if data.get("total_token_usage"):
        u = data["total_token_usage"]
        lines.append("Thread total: " + " ".join(f"{k}={u.get(k)}" for k in ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens", "total_tokens") if k in u))
    r = data.get("rate_limits")
    if r:
        for key in ("primary", "secondary"):
            w = r.get(key) or {}
            lines.append(f"{key}: used_percent={w.get('used_percent')} window_minutes={w.get('window_minutes')} resets_at={w.get('resets_at')}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def format_brief(data: dict[str, Any]) -> str:
    git = data.get("git") or {}
    w = data.get("work") or {}
    s = data.get("seed") or {}
    lines = [
        f"Git: {git.get('branch')} @ {git.get('head_short')} (dirty={git.get('dirty')}, files={git.get('dirty_count')})",
        f"Next unused official seed: {s.get('next_free')} ({s.get('ledger')})",
        f"Running jobs: {w.get('running_jobs')} | timing_sensitive={w.get('timing_sensitive_active')}",
    ]
    if w.get("advisory"):
        lines.append(f"Advisory: {w.get('advisory')}")
    if data.get("latest_experiments"):
        lines.append("Latest experiments:")
        for e in data["latest_experiments"]:
            lines.append(f"- {e.get('experiment')} ({e.get('date')}): {e.get('outcome')}")
    reqs = data.get("open_support_requests") or []
    lines.append(f"Open support requests: {len(reqs)}" + (f" ({', '.join(r['id'] for r in reqs[:4])})" if reqs else ""))
    lines.append("Read next: " + ", ".join(data.get("read_next") or []))
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=str(ROOT_DEFAULT), help="repository root (default: inferred)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("brief", help="compact repo/seed/job/support-request status")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("capabilities", help="list support-manifest operations")
    p.add_argument("--json", action="store_true")
    p.add_argument("--query", default=None, help="substring filter over intent/invoke/limits")

    p = sub.add_parser("verify", help="verify manifest and referenced support paths")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("snapshot", help="capture git/environment/artifact provenance")
    p.add_argument("--artifact", action="append", default=[])
    p.add_argument("--out", default=None)

    p = sub.add_parser("capture", help="auto-create and validate a lightweight stage record")
    p.add_argument("--stage", required=True, choices=["exploration", "mechanism_development"])
    p.add_argument("--id", required=True)
    p.add_argument("--question", default=None)
    p.add_argument("--hypothesis", default=None)
    p.add_argument("--mechanism", default=None)
    p.add_argument("--assumption", action="append", default=[])
    p.add_argument("--investigation", required=True)
    p.add_argument("--observations", required=True)
    p.add_argument("--uncertainty", required=True)
    p.add_argument("--artifact", action="append", default=[], required=True)
    p.add_argument("--next-step", default=None)
    p.add_argument("--prior", action="append", default=[])
    p.add_argument("--material-differences", default=None)
    p.add_argument("--privileged", action="store_true")
    p.add_argument("--isolation", default=None)
    p.add_argument("--claim-scope", default=None)
    p.add_argument("--extra-file", default=None)
    p.add_argument("--out", default=None)
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("seed-next", help="report the next unused official seed")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("seed-reserve", help="append a new RESERVED_NOT_INVOKED ledger row")
    p.add_argument("--experiment", required=True)
    p.add_argument("--count", type=int, required=True)
    p.add_argument("--description", required=True)
    p.add_argument("--start", type=int, default=None)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("seed-transition", help="advance a ledger row through its lifecycle")
    p.add_argument("--experiment", required=True)
    p.add_argument("--start", type=int, required=True)
    p.add_argument("--to", required=True, choices=["INVOKED_RETIRED", "CONSUMED"])
    p.add_argument("--evidence", default=None)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("changes", help="compact Git status/log/diff briefing")
    p.add_argument("--base", default="HEAD")
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--symbols", action="store_true", help="map changed lines to source symbols")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("artifacts", help="search auto-refreshed research artifact metadata")
    p.add_argument("--query", default=None, help="regex over artifact path/ID")
    p.add_argument("--since", default=None, help="ISO timestamp/date lower bound")
    p.add_argument("--kind", choices=["md", "json", "jsonl", "py"], default=None)
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--refresh", action="store_true", help="force a full metadata rescan")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("agent-usage", help="compact latest Codex/Astra rollout usage and rate limits")
    p.add_argument("--rollout", default=None)
    p.add_argument("--tail-mb", type=int, default=4)
    p.add_argument("--json", action="store_true")
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.root).resolve()
    try:
        if args.cmd == "brief":
            data = brief(root)
            print(json.dumps(data, indent=2, ensure_ascii=False) if args.json else format_brief(data))
            return 0
        if args.cmd == "capabilities":
            rows = parse_capabilities(root)
            if args.query:
                q = args.query.lower()
                rows = [r for r in rows if q in " ".join(r.values()).lower()]
            if args.json:
                print(json.dumps({"manifest": SUPPORT_MANIFEST_REL, "operations": rows}, indent=2, ensure_ascii=False))
            else:
                for r in rows:
                    print(f"[{r['status']}] {r['intent']}\n  {r['invoke']}\n  output: {r['output']}\n  limits: {r['limits']}")
                if not rows:
                    print("no matching capabilities; see " + SUPPORT_MANIFEST_REL)
            return 0
        if args.cmd == "verify":
            res = verify_capabilities(root)
            print(json.dumps(res, indent=2, ensure_ascii=False) if args.json else
                  ("support manifest OK: " + f"{res['operations']} operations; {len(res['checked_paths'])} paths verified"
                   if res["ok"] else "support manifest FAILED: " + "; ".join(res["errors"])))
            return 0 if res["ok"] else 1
        if args.cmd == "snapshot":
            snap = snapshot(root, args.artifact)
            text = json.dumps(snap, indent=2, ensure_ascii=False)
            if args.out:
                out = Path(args.out)
                if not out.is_absolute():
                    out = root / out
                atomic_write_text(out, text + "\n")
            print(text)
            return 0
        if args.cmd == "capture":
            res = capture_record(root, args)
            print(json.dumps(res, indent=2, ensure_ascii=False) if args.json else
                  f"captured {res['research_stage']} record: {res['record_path']} (warnings={len(res['warnings'])})")
            return 0
        if args.cmd == "seed-next":
            n = next_free_seed(root)
            print(json.dumps({"next_free": n, "ledger": SEED_LEDGER_REL}, indent=2) if args.json else str(n))
            return 0
        if args.cmd == "seed-reserve":
            res = seed_reserve(root, args.experiment, args.count, args.description,
                               start=args.start, dry_run=args.dry_run)
            print(json.dumps(res, indent=2, ensure_ascii=False) if args.json else
                  f"{'would reserve' if res['dry_run'] else 'reserved'} {res['start']}-{res['end']} for {res['experiment']} as RESERVED_NOT_INVOKED")
            return 0
        if args.cmd == "seed-transition":
            res = seed_transition(root, args.experiment, args.start, args.to,
                                  evidence=args.evidence, dry_run=args.dry_run)
            print(json.dumps(res, indent=2, ensure_ascii=False) if args.json else
                  f"{'would transition' if res['dry_run'] else 'transitioned'} {res['experiment']} seed {res['start']}: {res['from']} -> {res['to']}")
            return 0
        if args.cmd == "changes":
            data = changes_brief(root, base=args.base, limit=args.limit, include_symbols=args.symbols)
            print(json.dumps(data, indent=2, ensure_ascii=False) if args.json else format_changes(data))
            return 0
        if args.cmd == "artifacts":
            data = query_artifacts(root, query=args.query, since=args.since, kind=args.kind,
                                   limit=args.limit, refresh=args.refresh)
            if args.json:
                print(json.dumps(data, indent=2, ensure_ascii=False))
            else:
                for r in data["artifacts"]:
                    print(f"{r['mtime']} {r['kind']:4s} {str(r['id'] or '-'):7s} {r['size']:>9d} {r['path']}")
                print(f"matched={data['matched']} returned={data['returned']} indexed={data['total_indexed']} (cache={ARTIFACT_CACHE_REL})")
            return 0
        if args.cmd == "agent-usage":
            rollout = Path(args.rollout) if args.rollout else None
            data = codex_usage(rollout, tail_mb=args.tail_mb)
            print(json.dumps(data, indent=2, ensure_ascii=False) if args.json else format_usage(data))
            return 0
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
