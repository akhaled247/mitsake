#!/usr/bin/env python3
"""Inventory vault experiment paths into JSONL. Filenames and sizes only; no result parsing."""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT_DIR = Path(__file__).resolve().parent

DATE_RE = re.compile(r"20\d{2}-\d{2}-\d{2}")
ID_RE = re.compile(r"(?:^|[^A-Z0-9])(?P<id>(?:EX|M)[-_]\d{1,4})(?![0-9])", re.IGNORECASE)

ROLE_PATTERNS = (
    ("preregistration", re.compile(r"prereg", re.I)),
    ("disposition", re.compile(r"disposition", re.I)),
    ("results", re.compile(r"results", re.I)),
    ("analysis", re.compile(r"analysis", re.I)),
    ("integrity", re.compile(r"integrity", re.I)),
    ("reservation", re.compile(r"reserv", re.I)),
    ("progress", re.compile(r"progress", re.I)),
)


def normalize_id(raw: str) -> str | None:
    raw = raw.replace("_", "-").upper()
    m = re.fullmatch(r"EX-?(\d{1,4})", raw)
    if m:
        return f"EX-{int(m.group(1)):03d}"
    m = re.fullmatch(r"M-?(\d{1,4})", raw)
    if m:
        return f"M-{int(m.group(1)):03d}"
    return None


def _yearish(num: int) -> bool:
    return 2000 <= num <= 2099


def ids_in_name(name: str) -> list[str]:
    cleaned = DATE_RE.sub("", name)
    found: list[str] = []
    for match in ID_RE.finditer(cleaned):
        nid = normalize_id(match.group("id"))
        if not nid:
            continue
        num = int(nid.split("-")[1])
        if _yearish(num):
            continue
        if nid not in found:
            found.append(nid)
    return found


def role_for(name: str) -> str:
    for role, pat in ROLE_PATTERNS:
        if pat.search(name):
            return role
    return "other"


def rel(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def main() -> int:
    if not EXPERIMENTS.is_dir():
        print(f"missing {EXPERIMENTS}", file=sys.stderr)
        return 1

    files_out = OUT_DIR / "catalog-files.jsonl"
    ids_out = OUT_DIR / "catalog-ids.jsonl"
    gaps_out = OUT_DIR / "catalog-gaps.json"
    unmatched_out = OUT_DIR / "catalog-unmatched.jsonl"
    meta_out = OUT_DIR / "catalog-meta.json"

    by_id: dict[str, dict] = defaultdict(
        lambda: {
            "n_files": 0,
            "bytes": 0,
            "ext": defaultdict(int),
            "roles": defaultdict(int),
            "md": [],
            "nav": [],
        }
    )
    unmatched = 0
    unmatched_paths: list[str] = []
    n_files = 0
    n_bytes = 0

    with files_out.open("w", encoding="utf-8", newline="\n") as fh:
        for path in EXPERIMENTS.rglob("*"):
            if not path.is_file():
                continue
            n_files += 1
            size = path.stat().st_size
            n_bytes += size
            name = path.name
            ids = ids_in_name(str(path.relative_to(EXPERIMENTS)))
            if not ids:
                ids = ids_in_name(name)
            role = role_for(name)
            rec = {
                "path": rel(path),
                "bytes": size,
                "ext": path.suffix.lower() or "(none)",
                "role": role,
                "ids": ids,
            }
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
            if not ids:
                unmatched += 1
                unmatched_paths.append(rec["path"])
                continue
            for eid in ids:
                bucket = by_id[eid]
                bucket["n_files"] += 1
                bucket["bytes"] += size
                bucket["ext"][rec["ext"]] += 1
                bucket["roles"][role] += 1
                posix = rec["path"]
                if rec["ext"] == ".md" and posix not in bucket["md"]:
                    bucket["md"].append(posix)
                if role in {
                    "preregistration",
                    "disposition",
                    "results",
                    "integrity",
                    "reservation",
                } and posix not in bucket["nav"]:
                    bucket["nav"].append(posix)

    def compact_missing(present: list[int]) -> list:
        if not present:
            return []
        have = set(present)
        missing: list = []
        start = None
        prev = None
        for n in range(present[0], present[-1] + 1):
            if n in have:
                if start is not None:
                    missing.append(start if start == prev else [start, prev])
                    start = None
                continue
            if start is None:
                start = n
            prev = n
        if start is not None:
            missing.append(start if start == prev else [start, prev])
        return missing

    def sort_id(eid: str) -> tuple:
        kind, num = eid.split("-")
        return kind, int(num)

    with ids_out.open("w", encoding="utf-8", newline="\n") as fh:
        for eid in sorted(by_id, key=sort_id):
            b = by_id[eid]
            rec = {
                "id": eid,
                "kind": eid.split("-")[0],
                "n_files": b["n_files"],
                "bytes": b["bytes"],
                "ext": dict(b["ext"]),
                "roles": dict(b["roles"]),
                "nav_paths": b["nav"][:12],
                "md_paths": b["md"][:12],
                "md_truncated": len(b["md"]) > 12,
            }
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")

    m_nums = sorted(int(k.split("-")[1]) for k in by_id if k.startswith("M-"))
    ex_nums = sorted(int(k.split("-")[1]) for k in by_id if k.startswith("EX-"))
    gaps = {
        "M_min": m_nums[0] if m_nums else None,
        "M_max": m_nums[-1] if m_nums else None,
        "M_present": len(m_nums),
        "M_missing_ranges": compact_missing(m_nums),
        "EX_min": ex_nums[0] if ex_nums else None,
        "EX_max": ex_nums[-1] if ex_nums else None,
        "EX_present": len(ex_nums),
        "EX_missing_ranges": compact_missing(ex_nums),
        "note": "Missing means no filename/path match in experiments/; not a scientific negative.",
    }
    gaps_out.write_text(json.dumps(gaps, indent=2) + "\n", encoding="utf-8")
    unmatched_out.write_text(
        "".join(json.dumps({"path": p}, separators=(",", ":")) + "\n" for p in unmatched_paths),
        encoding="utf-8",
    )

    meta = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "experiments_root": rel(EXPERIMENTS),
        "n_files": n_files,
        "n_bytes": n_bytes,
        "n_ids": len(by_id),
        "n_unmatched_files": unmatched,
        "outputs": {
            "files": rel(files_out),
            "ids": rel(ids_out),
            "gaps": rel(gaps_out),
            "unmatched": rel(unmatched_out),
        },
        "rule": "Catalog is navigation. Metrics live only in original artifacts.",
    }
    meta_out.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
