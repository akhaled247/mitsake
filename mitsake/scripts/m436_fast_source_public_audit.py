"""Integrity and public eligibility audit for the M436 training-only pilot."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = VAULT / "traces"
BATCHES = tuple(
    (f"training-{index:02d}", tuple(range(20267475 + 5 * (index - 1), 20267480 + 5 * (index - 1))))
    for index in range(1, 4)
)
ALLOW = {"opponent_rack_size", "search_opponent_rack_model"}
FORBIDDEN = re.compile(
    r"(^|_)(opponent|opp|hidden|private|future|drawn|draw_tiles|bag_tiles|bag_contents|rack_tiles)(_|$)",
    re.IGNORECASE,
)
MIN_SLATE = 16


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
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
    collection = json.loads((VAULT / "M-436_collection_manifest.json").read_text(encoding="utf-8"))
    if collection.get("collection_id") != "M-436" or collection.get("status") != "complete":
        raise ValueError("M436 collection is not complete")
    if collection.get("seed_split") != {"training": [20267475, 20267489]}:
        raise ValueError("unexpected M436 seed split")
    if len(collection.get("batches", [])) != len(BATCHES):
        raise ValueError("unexpected M436 batch count")
    if "validation" in collection.get("seed_split", {}) or "test" in collection.get("seed_split", {}):
        raise ValueError("M436 must remain training-only")

    group = {"games": 0, "rows": 0, "eligible_exact_rows": 0,
             "high_branch_rows": 0, "rows_by_seed": {}, "eligible_by_seed": {},
             "high_branch_by_seed": {}, "candidate_slate_sizes": Counter(),
             "exact_candidate_slate_sizes": Counter(), "trace_hashes": {}}
    used_seeds: set[int] = set()
    for (batch_id, seeds), batch_record in zip(BATCHES, collection["batches"], strict=True):
        if batch_record.get("batch_id") != batch_id or batch_record.get("status") != "complete":
            raise ValueError(f"invalid aggregate batch: {batch_id}")
        manifest_path = VAULT / f"M-436_{batch_id}_manifest.json"
        trace_path = TRACE / f"M-436_{batch_id}.jsonl"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("status") != "complete" or manifest.get("split") != "training":
            raise ValueError(f"invalid batch manifest: {batch_id}")
        if tuple(manifest["seeds"]) != seeds or digest(trace_path) != manifest["data_sha256"]:
            raise ValueError(f"seed/hash mismatch: {batch_id}")
        if batch_record.get("data_sha256") != manifest["data_sha256"]:
            raise ValueError(f"aggregate hash mismatch: {batch_id}")
        group["trace_hashes"][batch_id] = manifest["data_sha256"]
        batch_rows = 0
        seen_seeds: set[int] = set()
        with trace_path.open(encoding="utf-8") as stream:
            for line_no, line in enumerate(stream, 1):
                row = json.loads(line)
                batch_rows += 1
                seed = int(row["seed"])
                if seed not in seeds or row.get("collection_id") != "M-436" or row.get("data_split") != "training" or row.get("batch_id") != batch_id:
                    raise ValueError(f"row identity/split mismatch at {batch_id}:{line_no}")
                if forbidden_paths(row):
                    raise ValueError(f"private/future field at {batch_id}:{line_no}")
                state = row["public_state"]
                if state["lexicon"] != "nwl23" or len(state["board"]) != 15:
                    raise ValueError(f"invalid public state at {batch_id}:{line_no}")
                slate = len(row["candidates"])
                group["candidate_slate_sizes"][str(slate)] += 1
                group["rows_by_seed"][str(seed)] = group["rows_by_seed"].get(str(seed), 0) + 1
                seen_seeds.add(seed)
                if state["bag_count"] == 0 and len(state["own_rack"]) + int(state["opponent_rack_size"]) <= 6:
                    group["eligible_exact_rows"] += 1
                    group["eligible_by_seed"][str(seed)] = group["eligible_by_seed"].get(str(seed), 0) + 1
                    group["exact_candidate_slate_sizes"][str(slate)] += 1
                    if slate >= MIN_SLATE:
                        group["high_branch_rows"] += 1
                        group["high_branch_by_seed"][str(seed)] = group["high_branch_by_seed"].get(str(seed), 0) + 1
        if batch_rows != manifest["decision_rows"] or seen_seeds != set(seeds):
            raise ValueError(f"row/game coverage mismatch: {batch_id}")
        if used_seeds.intersection(seeds):
            raise ValueError("duplicate training seed")
        used_seeds.update(seeds)
        group["rows"] += batch_rows
        group["games"] += len(seeds)
    if len(used_seeds) != 15:
        raise ValueError("expected 15 disjoint training game groups")

    group["candidate_slate_sizes"] = dict(group["candidate_slate_sizes"])
    group["exact_candidate_slate_sizes"] = dict(group["exact_candidate_slate_sizes"])
    result = {"experiment_id": "M-436", "status": "PASS", "test_paths_opened": False,
              "analysis_scope": "public eligibility counts only; no values/actions inspected",
              "min_candidate_slate": MIN_SLATE, "collection_wall_seconds": collection["elapsed_seconds"],
              "training": group}
    (VAULT / "M-436_public_audit.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "test_paths_opened": False,
                      "training_high_branch_rows": group["high_branch_rows"],
                      "training_high_branch_groups": len(group["high_branch_by_seed"])}, sort_keys=True))


if __name__ == "__main__":
    main()
