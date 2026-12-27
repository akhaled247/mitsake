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
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
