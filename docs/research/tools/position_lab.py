#!/usr/bin/env python3
"""Persistent public-position laboratory built from existing frozen artifacts.

The corpus stores only allowlisted public state + provenance, normalizes splits
(exploratory / validation / heldout), rejects hidden-information fields, and
provides compact list/show/validate/stats commands. It never evaluates an engine
or writes to experiment artifacts.

Examples
--------
python docs/research/tools/position_lab.py sync
python docs/research/tools/position_lab.py list --split exploratory --category endgame
python docs/research/tools/position_lab.py show M1056-...
python docs/research/tools/position_lab.py validate
python docs/research/tools/position_lab.py stats
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT_DEFAULT = Path(__file__).resolve().parents[3]
LAB_DIR_DEFAULT = Path(__file__).resolve().parents[1] / "position_lab"

PUBLIC_KEYS = {
    "bag_count", "board", "consecutive_zeros", "endgame_mode", "opponent_rack_size",
    "player", "rack", "scores", "unseen", "public_history",
}
REQUIRED_PUBLIC_KEYS = {"board", "rack", "scores", "bag_count"}
FORBIDDEN_KEY_HINTS = (
    "opponent_rack", "opponent_tiles", "ordered_bag", "bag_order", "hidden_rack",
    "hidden_state", "true_rack", "private_rack", "full_state", "bag_sequence",
    "opponent_hand", "actual_rack", "bag_pool",
)
SPLIT_MAP = {
    "pilot": "exploratory", "development": "exploratory", "dev": "exploratory",
    "exploratory": "exploratory", "validation": "validation", "valid": "validation",
    "heldout": "heldout", "held-out": "heldout", "test": "heldout",
}
VALID_SPLITS = {"exploratory", "validation", "heldout"}
CATEGORY_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}$")

SOURCES = [
    {
        "path": "ai-vault-scrabble/AI_Vault/experiments/M-690_pilot_positions.json",
        "adapter": "m690_rows", "default_split": "exploratory", "default_categories": [],
    },
    {
        "path": "ai-vault-scrabble/AI_Vault/experiments/M-1056_frozen_positions.json",
        "adapter": "positions", "default_split": "exploratory", "default_categories": ["endgame"],
    },
    {
        "path": "ai-vault-scrabble/AI_Vault/experiments/M-1057_frozen_positions.json",
        "adapter": "positions", "default_split": "exploratory", "default_categories": ["endgame"],
    },
    {
        "path": "ai-vault-scrabble/AI_Vault/experiments/M-1058_frozen_positions.json",
        "adapter": "positions", "default_split": "exploratory", "default_categories": ["endgame"],
    },
    {
        "path": "ai-vault-scrabble/AI_Vault/experiments/M1100_positions_frozen.json",
        "adapter": "positions", "default_split": "exploratory", "default_categories": [],
    },
    {
        "path": "ai-vault-scrabble/AI_Vault/experiments/M1101_positions_frozen.json",
        "adapter": "positions", "default_split": "exploratory", "default_categories": [],
    },
]


def canonical_exp(value: Any) -> str | None:
    if value is None:
        return None
    m = re.search(r"(?<![A-Za-z0-9])M[-_]?(\d{3,4}[A-Za-z]?)(?![0-9])", str(value), re.I)
    return f"M{m.group(1).upper()}" if m else None


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def view_hash(view: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(view).encode("utf-8")).hexdigest()


def rel(root: Path, path: Path) -> str:
    try:
        return str(path.resolve().relative_to(root.resolve())).replace("\\", "/")
    except ValueError:
        return str(path).replace("\\", "/")


def _walk_keys(obj: Any, prefix: str = ""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield prefix + str(k), v
            yield from _walk_keys(v, prefix + str(k) + ".")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_keys(v, prefix + f"[{i}].")


def validate_public_view(public_view: Any) -> list[str]:
    """Return list of safety/schema errors (empty means valid)."""
    errors: list[str] = []
    if not isinstance(public_view, dict):
        return ["public_view must be an object"]
    seen_errors = set()
    for key, _ in _walk_keys(public_view):
        first = key.split(".")[0].split("[")[0]
        leaf = key.split(".")[-1].split("[")[0].lower()
        if first not in PUBLIC_KEYS:
            msg = f"non-allowlisted public field: {first}"
            if msg not in seen_errors:
                errors.append(msg)
                seen_errors.add(msg)
        if leaf != "opponent_rack_size" and any(h in leaf for h in FORBIDDEN_KEY_HINTS):
            msg = f"forbidden hidden-information field: {key}"
            if msg not in seen_errors:
                errors.append(msg)
                seen_errors.add(msg)
    missing = sorted(REQUIRED_PUBLIC_KEYS - set(public_view))
    if missing:
        errors.append(f"missing required public fields: {missing}")
    return errors


def phase_for_bag(bag: Any) -> str:
    try:
        n = int(bag)
    except (TypeError, ValueError):
        return "unknown"
    if n <= 0:
        return "endgame"
    if n <= 19:
        return "low_bag"
    if n <= 70:
        return "midgame"
    return "opening"


def normalize_category(value: Any) -> str | None:
    s = re.sub(r"[^a-z0-9_-]+", "_", str(value or "").strip().lower()).strip("_")
    if not s:
        return None
    s = s[:40]
    return s if CATEGORY_RE.match(s) else None


def build_record(*, exp: str, source_path: str, source_id: str | None,
                 public_view: dict[str, Any], split_hint: str | None,
                 default_split: str, source_split: Any, categories: Iterable[str],
                 provenance: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    errors = validate_public_view(public_view)
    if errors:
        return None, "; ".join(errors)
    clean_view = {k: public_view[k] for k in sorted(PUBLIC_KEYS) if k in public_view}
    h = view_hash(clean_view)
    split_key = str(split_hint or source_split or default_split).lower()
    split = SPLIT_MAP.get(split_key)
    if split not in VALID_SPLITS:
        return None, f"unknown split {split_key!r}"
    cats = set()
    for c in list(categories) + [phase_for_bag(clean_view.get("bag_count"))]:
        n = normalize_category(c)
        if n:
            cats.add(n)
    if source_id:
        stem = re.sub(r"[^A-Za-z0-9_.:-]+", "-", str(source_id)).strip("-")
    else:
        stem = h[:12]
    if not stem:
        stem = h[:12]
    if exp.lower() in stem.lower():
        pid = stem
    else:
        pid = f"{exp}-{stem}"
    rec = {
        "position_id": pid,
        "experiment_id": exp,
        "source_position_id": str(source_id) if source_id else None,
        "split": split,
        "source_split": None if source_split is None else str(source_split),
        "phase": phase_for_bag(clean_view.get("bag_count")),
        "bag_count": clean_view.get("bag_count"),
        "rack_total": len(clean_view.get("rack") or ""),
        "scores": clean_view.get("scores"),
        "categories": sorted(cats),
        "public_view": clean_view,
        "view_sha256": h,
        "provenance": {"source_path": source_path, **provenance},
        "hidden_info_policy": "public_view_allowlist_only",
    }
    return rec, None


def _extract_m690(data: dict, source_rel: str, cfg: dict) -> tuple[list[dict], list[dict]]:
    out, rejects = [], []
    if data.get("hidden_rack_or_bag_order_serialized") is not False:
        rejects.append({"source": source_rel, "reason": "M690 safety flag is not explicitly false"})
        return out, rejects
    exp = canonical_exp(data.get("experiment") or "M690") or "M690"
    default_split = cfg.get("default_split", "exploratory")
    for i, row in enumerate(data.get("rows") or []):
        if not isinstance(row, dict):
            rejects.append({"source": source_rel, "index": i, "reason": "row not object"})
            continue
        pv = {k: v for k, v in row.items() if k in PUBLIC_KEYS}
        cats = list(cfg.get("default_categories") or [])
        if row.get("phase"):
            cats.append(str(row["phase"]))
        rec, err = build_record(
            exp=exp, source_path=source_rel,
            source_id=row.get("root_sha256") or row.get("position_id"),
            public_view=pv, split_hint=None, default_split=default_split,
            source_split=data.get("split"), categories=cats,
            provenance={"seed": row.get("source_seed"), "turn_index": row.get("turn_index"),
                        "player": row.get("player"), "index": i, "source_kind": "m690_rows"},
        )
        if err or rec is None:
            rejects.append({"source": source_rel, "index": i, "reason": err or "invalid"})
        else:
            out.append(rec)
    return out, rejects


def _extract_positions(data: dict, source_rel: str, cfg: dict) -> tuple[list[dict], list[dict]]:
    out, rejects = [], []
    if "hidden_state_excluded" in data and data.get("hidden_state_excluded") is not True:
        rejects.append({"source": source_rel, "reason": "hidden_state_excluded flag is not true"})
        return out, rejects
    exp = canonical_exp(data.get("experiment_id") or source_rel.rsplit("/", 1)[-1]) or "M0000"
    default_split = cfg.get("default_split", "exploratory")
    for i, row in enumerate(data.get("positions") or []):
        if not isinstance(row, dict):
            rejects.append({"source": source_rel, "index": i, "reason": "position not object"})
            continue
        pv = row.get("public_view")
        if not isinstance(pv, dict):
            rejects.append({"source": source_rel, "index": i, "reason": "missing public_view"})
            continue
        cats = list(cfg.get("default_categories") or [])
        if row.get("stratum"):
            c = normalize_category(row["stratum"])
            if c:
                cats.append(c)
        source_split = row.get("split", data.get("split"))
        rec, err = build_record(
            exp=exp, source_path=source_rel,
            source_id=row.get("position_id") or row.get("view_sha256"),
            public_view=pv, split_hint=row.get("split"), default_split=default_split,
            source_split=source_split, categories=cats,
            provenance={"seed": row.get("seed") or row.get("cluster_seed"),
                        "turn_index": row.get("turn_index") or row.get("source_turn_index"),
                        "player": row.get("player") or pv.get("player"),
                        "source_line": row.get("source_line"),
                        "index": i, "source_kind": "frozen_positions"},
        )
        if err or rec is None:
            rejects.append({"source": source_rel, "index": i, "reason": err or "invalid"})
        else:
            out.append(rec)
    return out, rejects


def load_corpus(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records = []
    for ln, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{ln}: malformed corpus record: {exc}") from exc
        if not isinstance(rec, dict):
            raise ValueError(f"{path}:{ln}: corpus record must be an object")
        records.append(rec)
    return records


def write_corpus(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    seen, uniq = set(), []
    for r in sorted(records, key=lambda x: str(x.get("position_id", ""))):
        pid = str(r.get("position_id", ""))
        if pid in seen:
            continue
        seen.add(pid)
        uniq.append(r)
    fd, tmp_name = tempfile.mkstemp(prefix="positions_", suffix=".jsonl", dir=str(path.parent))
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as f:
            for r in uniq:
                f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
        tmp.replace(path)
    finally:
        if tmp.exists():
            tmp.unlink()


def _write_manifest(lab_dir: Path, records: list[dict[str, Any]], source_reports: list[dict[str, Any]],
                    rejects: list[dict[str, Any]], extra: dict[str, Any] | None = None) -> dict[str, Any]:
    by_split: dict[str, int] = {}
    by_phase: dict[str, int] = {}
    by_category: dict[str, int] = {}
    for r in records:
        by_split[r["split"]] = by_split.get(r["split"], 0) + 1
        by_phase[r.get("phase", "unknown")] = by_phase.get(r.get("phase", "unknown"), 0) + 1
        for c in r.get("categories") or []:
            by_category[c] = by_category.get(c, 0) + 1
    manifest = {
        "schema": "mitsake-position-lab-v1",
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "record_count": len(records),
        "splits": dict(sorted(by_split.items())),
        "phases": dict(sorted(by_phase.items())),
        "categories": dict(sorted(by_category.items())),
        "hidden_info_policy": "strict public_view allowlist + recursive forbidden-field rejection",
        "source_reports": source_reports,
        "rejected_count": len(rejects),
        "rejections": rejects[:50],
    }
    if extra:
        manifest.update(extra)
    lab_dir.mkdir(parents=True, exist_ok=True)
    (lab_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                           encoding="utf-8")
    return manifest


def sync_lab(root: Path, lab_dir: Path) -> dict[str, Any]:
    corpus_path = lab_dir / "positions.jsonl"
    existing = load_corpus(corpus_path)
    by_id = {r["position_id"]: r for r in existing if isinstance(r.get("position_id"), str)}
    source_reports, rejects = [], []
    added = skipped = conflicts = 0
    for cfg in SOURCES:
        src = root / cfg["path"]
        relp = cfg["path"]
        report: dict[str, Any] = {"path": relp, "exists": src.is_file(), "adapter": cfg["adapter"],
                                  "parsed": 0, "added": 0, "already_present": 0, "rejected": 0}
        if not src.is_file():
            source_reports.append(report)
            continue
        try:
            data = json.loads(src.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as exc:
            rejects.append({"source": relp, "reason": f"cannot parse: {exc}"})
            report["rejected"] += 1
            source_reports.append(report)
            continue
        if not isinstance(data, dict):
            rejects.append({"source": relp, "reason": "source root is not an object"})
            report["rejected"] += 1
            source_reports.append(report)
            continue
        if cfg["adapter"] == "m690_rows":
            recs, rej = _extract_m690(data, relp, cfg)
        else:
            recs, rej = _extract_positions(data, relp, cfg)
        report["parsed"] = len(recs)
        report["rejected"] = len(rej)
        rejects.extend(rej)
        for rec in recs:
            pid = rec["position_id"]
            if pid in by_id:
                if by_id[pid].get("view_sha256") != rec["view_sha256"]:
                    conflicts += 1
                    rejects.append({"source": relp, "position_id": pid,
                                    "reason": "conflicting public_view for existing position_id"})
                else:
                    skipped += 1
                    report["already_present"] += 1
                continue
            by_id[pid] = rec
            added += 1
            report["added"] += 1
        source_reports.append(report)
    corpus = list(by_id.values())
    write_corpus(corpus_path, corpus)
    manifest = _write_manifest(lab_dir, corpus, source_reports, rejects,
                               extra={"last_operation": "sync", "added": added,
                                      "already_present": skipped, "conflicts": conflicts})
    return manifest


def add_positions(root: Path, lab_dir: Path, json_file: Path, *, default_split: str,
                  category: list[str] | None) -> dict[str, Any]:
    payload = json.loads(json_file.read_text(encoding="utf-8-sig"))
    if isinstance(payload, dict) and isinstance(payload.get("positions"), list):
        items = payload["positions"]
    elif isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict):
        items = [payload]
    else:
        raise ValueError("expected a position object, a list, or {'positions': [...]}")
    corpus_path = lab_dir / "positions.jsonl"
    existing = load_corpus(corpus_path)
    by_id = {r["position_id"]: r for r in existing if isinstance(r.get("position_id"), str)}
    rejects, added = [], 0
    for i, row in enumerate(items):
        if not isinstance(row, dict):
            rejects.append({"index": i, "reason": "not an object"})
            continue
        pv = row.get("public_view")
        if not isinstance(pv, dict):
            rejects.append({"index": i, "reason": "missing public_view"})
            continue
        exp = canonical_exp(row.get("experiment_id") or row.get("source_experiment") or "M0000") or "M0000"
        split_hint = row.get("split")
        source_split = row.get("source_split", split_hint)
        cats = list(row.get("categories") or []) + list(category or [])
        rec, err = build_record(
            exp=exp, source_path=row.get("source_path") or str(json_file.name),
            source_id=row.get("position_id") or row.get("source_position_id"),
            public_view=pv, split_hint=split_hint, default_split=default_split,
            source_split=source_split, categories=cats,
            provenance=row.get("provenance") or {"added_via": "position_lab_add"},
        )
        if err or rec is None:
            rejects.append({"index": i, "reason": err or "invalid"})
            continue
        pid = rec["position_id"]
        if pid in by_id:
            if by_id[pid].get("view_sha256") != rec["view_sha256"]:
                rejects.append({"index": i, "position_id": pid, "reason": "conflicting existing position_id"})
            continue
        by_id[pid] = rec
        added += 1
    corpus = list(by_id.values())
    write_corpus(corpus_path, corpus)
    manifest = _write_manifest(lab_dir, corpus, [], rejects,
                               extra={"last_operation": "add", "added": added})
    if not added and rejects:
        raise ValueError("no positions added: " + "; ".join(str(r.get("reason")) for r in rejects[:5]))
    return manifest


def validate_corpus(records: list[dict[str, Any]]) -> dict[str, Any]:
    errors, warnings = [], []
    seen_ids = set()
    view_splits: dict[str, set[str]] = {}
    for i, r in enumerate(records):
        pid = r.get("position_id")
        if not isinstance(pid, str) or not pid:
            errors.append(f"record {i}: missing position_id")
            continue
        if pid in seen_ids:
            errors.append(f"duplicate position_id: {pid}")
        seen_ids.add(pid)
        split = r.get("split")
        if split not in VALID_SPLITS:
            errors.append(f"{pid}: invalid split {split!r}")
        pv = r.get("public_view")
        errs = validate_public_view(pv)
        errors.extend(f"{pid}: {e}" for e in errs)
        if isinstance(pv, dict) and not errs:
            h = view_hash({k: pv[k] for k in sorted(PUBLIC_KEYS) if k in pv})
            if r.get("view_sha256") != h:
                errors.append(f"{pid}: view_sha256 mismatch")
            if split in VALID_SPLITS:
                view_splits.setdefault(h, set()).add(split)
        cats = r.get("categories")
        if not isinstance(cats, list) or not cats:
            warnings.append(f"{pid}: no categories")
        elif any(not CATEGORY_RE.match(str(c)) for c in cats):
            errors.append(f"{pid}: invalid category name")
        if not isinstance(r.get("provenance"), dict) or not r["provenance"].get("source_path"):
            warnings.append(f"{pid}: provenance source_path missing")
    for h, splits in view_splits.items():
        if len(splits) > 1:
            errors.append(f"same public_view appears in multiple splits {sorted(splits)}: {h[:16]}")
    return {
        "ok": not errors,
        "records": len(records),
        "errors": errors,
        "warnings": warnings[:100],
        "duplicate_views_across_splits": sum(1 for v in view_splits.values() if len(v) > 1),
    }


def corpus_stats(records: list[dict[str, Any]]) -> dict[str, Any]:
    def count(key):
        c: dict[str, int] = {}
        for r in records:
            vals = r.get(key) if key == "categories" else [r.get(key)]
            for v in (vals if isinstance(vals, list) else vals):
                k = str(v)
                c[k] = c.get(k, 0) + 1
        return dict(sorted(c.items()))
    return {
        "ok": True,
        "records": len(records),
        "splits": count("split"),
        "phases": count("phase"),
        "experiments": count("experiment_id"),
        "categories": count("categories"),
    }


def summary_record(r: dict[str, Any]) -> dict[str, Any]:
    return {
        "position_id": r.get("position_id"), "experiment_id": r.get("experiment_id"),
        "split": r.get("split"), "phase": r.get("phase"),
        "bag_count": r.get("bag_count"), "rack_total": r.get("rack_total"),
        "scores": r.get("scores"), "categories": r.get("categories"),
        "view_sha256": r.get("view_sha256"),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--root", default=os.environ.get("MITSAKE_ROOT", str(ROOT_DEFAULT)))
        p.add_argument("--lab-dir", default=os.environ.get("MITSAKE_POSITION_LAB", str(LAB_DIR_DEFAULT)))

    p = sub.add_parser("sync", help="import/refresh positions from verified existing public collections")
    common(p); p.add_argument("--json", action="store_true")

    p = sub.add_parser("add", help="add normalized public position(s) from JSON")
    common(p); p.add_argument("--file", required=True)
    p.add_argument("--split", choices=sorted(VALID_SPLITS), default="exploratory")
    p.add_argument("--category", action="append", default=[])
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("validate", help="validate corpus hidden-info safety, splits, hashes")
    common(p); p.add_argument("--json", action="store_true")

    p = sub.add_parser("list", help="compact position listing with filters")
    common(p); p.add_argument("--split"); p.add_argument("--category"); p.add_argument("--phase")
    p.add_argument("--experiment"); p.add_argument("--bag-min", type=int); p.add_argument("--bag-max", type=int)
    p.add_argument("--limit", type=int, default=50); p.add_argument("--json", action="store_true")

    p = sub.add_parser("show", help="show full public position record by id or unique prefix")
    common(p); p.add_argument("position_id")

    p = sub.add_parser("stats", help="corpus counts")
    common(p); p.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    lab_dir = Path(args.lab_dir).resolve()
    corpus_path = lab_dir / "positions.jsonl"
    try:
        if args.cmd == "sync":
            man = sync_lab(root, lab_dir)
            if args.json:
                print(json.dumps({k: v for k, v in man.items() if k != "rejections"}, indent=2, ensure_ascii=False))
            else:
                print(f"positions={man['record_count']} added={man.get('added')} already_present={man.get('already_present')} "
                      f"conflicts={man.get('conflicts')} rejected={man['rejected_count']} splits={man['splits']}")
            return 0
        if args.cmd == "add":
            man = add_positions(root, lab_dir, Path(args.file), default_split=args.split, category=args.category)
            print(json.dumps({k: v for k, v in man.items() if k != "rejections"}, indent=2, ensure_ascii=False)
                  if args.json else f"positions={man['record_count']} added={man.get('added')} rejected={man['rejected_count']}")
            return 0
        if args.cmd == "validate":
            recs = load_corpus(corpus_path)
            out = validate_corpus(recs)
            print(json.dumps(out, indent=2, ensure_ascii=False) if args.json else
                  f"ok={out['ok']} records={out['records']} errors={len(out['errors'])} warnings={len(out['warnings'])}")
            if out["errors"] and not args.json:
                for e in out["errors"][:10]:
                    print("ERROR:", e)
            return 0 if out["ok"] else 1
        if args.cmd == "stats":
            out = corpus_stats(load_corpus(corpus_path))
            if args.json:
                print(json.dumps(out, indent=2, ensure_ascii=False))
            else:
                print(f"positions={out['records']} splits={out['splits']} phases={out['phases']} "
                      f"experiments={out['experiments']} categories={out['categories']}")
            return 0
        if args.cmd == "list":
            recs = load_corpus(corpus_path)
            exp = canonical_exp(args.experiment) if args.experiment else None
            out = []
            for r in recs:
                if args.split and r.get("split") != args.split:
                    continue
                if args.category and args.category not in (r.get("categories") or []):
                    continue
                if args.phase and r.get("phase") != args.phase:
                    continue
                if exp and r.get("experiment_id") != exp:
                    continue
                bag = r.get("bag_count")
                if args.bag_min is not None and (bag is None or int(bag) < args.bag_min):
                    continue
                if args.bag_max is not None and (bag is None or int(bag) > args.bag_max):
                    continue
                out.append(summary_record(r))
                if len(out) >= max(1, args.limit):
                    break
            if args.json:
                print(json.dumps(out, indent=2, ensure_ascii=False))
            else:
                print(f"Positions ({len(out)} shown):")
                for r in out:
                    print(f"- {r['position_id']} [{r['split']}/{r['phase']}] bag={r['bag_count']} "
                          f"rack={r['rack_total']} scores={r['scores']} cats={','.join(r['categories'] or [])} "
                          f"sha={str(r['view_sha256'])[:12]}")
            return 0
        if args.cmd == "show":
            recs = load_corpus(corpus_path)
            exact = [r for r in recs if r.get("position_id") == args.position_id]
            if not exact:
                pref = [r for r in recs if str(r.get("position_id", "")).startswith(args.position_id)]
                if len(pref) == 1:
                    exact = pref
                elif len(pref) > 1:
                    print(json.dumps({"ok": False, "error": f"ambiguous prefix; {len(pref)} matches"}))
                    return 2
            if not exact:
                print(json.dumps({"ok": False, "error": "position not found"}))
                return 2
            print(json.dumps(exact[0], indent=2, ensure_ascii=False))
            return 0
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
