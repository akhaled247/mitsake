"""Integrity and eligibility audit for M432 train/validation traces only."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = VAULT / "traces"
GROUPS = {
    "training": ("training-01", tuple(range(20267255, 20267260))),
    "validation": ("validation-01", tuple(range(20267260, 20267265))),
}
ALLOW = {"opponent_rack_size", "search_opponent_rack_model"}
FORBIDDEN = re.compile(
    r"(^|_)(opponent|opp|hidden|private|future|drawn|draw_tiles|bag_tiles|bag_contents|rack_tiles)(_|$)",
    re.IGNORECASE,
)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def forbidden_paths(value, prefix="$", found=None):
    found = [] if found is None else found
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).lower() not in ALLOW and FORBIDDEN.search(str(key)):
                found.append(f"{prefix}.{key}")
            forbidden_paths(child, f"{prefix}.{key}", found)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            forbidden_paths(child, f"{prefix}[{i}]", found)
    return found


def main() -> None:
    summary = json.loads((VAULT / "M-432_collection_manifest.json").read_text(encoding="utf-8"))
    if summary["collection_id"] != "M-432" or summary["status"] != "complete":
        raise ValueError("M432 collection is not complete")
    if "test" in summary["seed_split"] or len(summary["batches"]) != 2:
        raise ValueError("unexpected M432 split; audit is train/validation only")
    out = {"experiment_id": "M-432", "status": "PASS", "test_paths_opened": False,
           "collection_wall_seconds": summary["elapsed_seconds"], "splits": {}}
    used_seeds = set()
    for split, (batch_id, seeds) in GROUPS.items():
        manifest_path = VAULT / f"M-432_{batch_id}_manifest.json"
        data_path = TRACE / f"M-432_{batch_id}.jsonl"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest["status"] != "complete" or manifest["collection_id"] != "M-432":
            raise ValueError(f"invalid batch manifest: {batch_id}")
        if tuple(manifest["seeds"]) != seeds or digest(data_path) != manifest["data_sha256"]:
            raise ValueError(f"seed/hash mismatch: {batch_id}")
        if used_seeds.intersection(seeds):
            raise ValueError(f"game-group overlap: {batch_id}")
        rows_by_seed = Counter()
        eligible_by_seed = Counter()
        bag_empty_by_seed = Counter()
        rack_buckets = Counter()
        rows = 0
        for line_no, line in enumerate(data_path.open(encoding="utf-8"), 1):
            row = json.loads(line)
            rows += 1
            seed = int(row["seed"])
            if row.get("collection_id") != "M-432" or row.get("data_split") != split or row.get("batch_id") != batch_id:
                raise ValueError(f"collection/split mismatch at {batch_id}:{line_no}")
            if seed not in seeds:
                raise ValueError(f"unregistered game seed at {batch_id}:{line_no}")
            if forbidden_paths(row):
                raise ValueError(f"private/future field at {batch_id}:{line_no}")
            state = row["public_state"]
            if state["lexicon"] != "nwl23" or len(state["board"]) != 15 or len(state["own_rack"]) > 7:
                raise ValueError(f"invalid public state at {batch_id}:{line_no}")
            rows_by_seed[seed] += 1
            own_n = len(state["own_rack"])
            total_rack = own_n + int(state["opponent_rack_size"])
            rack_buckets[f"{own_n}+{state['opponent_rack_size']}"] += 1
            if state["bag_count"] == 0:
                bag_empty_by_seed[seed] += 1
                if total_rack <= 6:
                    eligible_by_seed[seed] += 1
        if set(rows_by_seed) != set(seeds) or rows != manifest["decision_rows"]:
            raise ValueError(f"row/game coverage mismatch: {batch_id}")
        used_seeds.update(seeds)
        out["splits"][split] = {
            "batch_id": batch_id, "games": len(seeds), "rows": rows,
            "seeds": list(seeds), "rows_by_seed": dict(rows_by_seed),
            "bag_empty_by_seed": dict(bag_empty_by_seed),
            "eligible_by_seed": dict(eligible_by_seed),
            "bag_empty_rows": sum(bag_empty_by_seed.values()),
            "eligible_exact_rows": sum(eligible_by_seed.values()),
            "rack_size_pairs": dict(rack_buckets),
            "trace_sha256": manifest["data_sha256"],
        }
    if len(used_seeds) != 10:
        raise ValueError("expected ten disjoint game groups")
    target = VAULT / "M-432_public_trace_audit.json"
    target.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": out["status"], "test_paths_opened": False,
                      "train_eligible": out["splits"]["training"]["eligible_exact_rows"],
                      "validation_eligible": out["splits"]["validation"]["eligible_exact_rows"]}, sort_keys=True))


if __name__ == "__main__":
    main()
