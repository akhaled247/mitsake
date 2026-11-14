"""Integrity/privacy and public eligibility audit for M465 only."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = VAULT / "traces"
BATCHES = {
    "validation-01": ("validation", tuple(range(20267705, 20267710))),
    "validation-02": ("validation", tuple(range(20267710, 20267715))),
    "validation-03": ("validation", tuple(range(20267715, 20267720))),
    "validation-04": ("validation", tuple(range(20267720, 20267725))),
    "validation-05": ("validation", tuple(range(20267725, 20267730))),
    "validation-06": ("validation", tuple(range(20267730, 20267735))),
    "validation-07": ("validation", tuple(range(20267735, 20267740))),
    "validation-08": ("validation", tuple(range(20267740, 20267745))),
    "validation-09": ("validation", tuple(range(20267745, 20267750))),
    "validation-10": ("validation", tuple(range(20267750, 20267755))),
    "validation-11": ("validation", tuple(range(20267755, 20267760))),
    "validation-12": ("validation", tuple(range(20267760, 20267765))),
}
STATE_KEYS = {"board", "own_rack", "unseen_counts", "opponent_rack_size", "bag_count", "scores",
              "player", "endgame_mode", "consecutive_zeros", "lexicon"}
ROW_KEYS = {"collection_id", "data_split", "batch_id", "seed", "game_index", "turn_index",
            "public_state", "candidate_slate_size"}
ALLOW = {"opponent_rack_size", "unseen_counts"}
FORBIDDEN = re.compile(r"(^|_)(opponent|opp|hidden|private|future|drawn|draw_tiles|bag_tiles|bag_contents|rack_tiles)(_|$)", re.I)
MIN_SLATE = 16


def digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            value.update(block)
    return value.hexdigest()


def forbidden_paths(value, prefix="$", found=None):
    found = [] if found is None else found
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).lower() not in ALLOW and FORBIDDEN.search(str(key)):
                found.append(f"{prefix}.{key}")
            forbidden_paths(child, f"{prefix}.{key}", found)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            forbidden_paths(child, f"{prefix}[{index}]", found)
    return found


def main() -> None:
    aggregate = json.loads((VAULT / "M-465_collection_manifest.json").read_text(encoding="utf-8"))
    if aggregate.get("collection_id") != "M-465" or aggregate.get("status") != "complete":
        raise ValueError("M465 collection incomplete")
    if aggregate.get("batch_ids") != list(BATCHES) or len(aggregate.get("batches", [])) != len(BATCHES):
        raise ValueError("M465 batch manifest mismatch")
    result = {"experiment_id": "M-465", "status": "PASS", "move_regret_values_opened": False,
              "actions_opened": False, "outcomes_opened": False, "test_split_opened": False,
              "min_candidate_slate": MIN_SLATE, "splits": {}}
    for batch_id, (split, seeds) in BATCHES.items():
        manifest = json.loads((VAULT / f"M-465_{batch_id}_manifest.json").read_text(encoding="utf-8"))
        path = TRACE / f"M-465_{batch_id}.jsonl"
        if manifest.get("status") != "complete" or manifest.get("split") != split:
            raise ValueError(f"invalid batch status/split: {batch_id}")
        if manifest.get("seeds") != list(seeds) or digest(path) != manifest.get("trace_sha256"):
            raise ValueError(f"seed/hash mismatch: {batch_id}")
        summary = result["splits"].setdefault(split, {
            "games": 0, "rows": 0, "eligible_exact_rows": 0, "high_branch_rows": 0,
            "rows_by_seed": {}, "eligible_by_seed": {}, "high_branch_by_seed": {},
            "candidate_slate_sizes": Counter(), "eligible_slate_sizes": Counter(), "trace_hashes": {}})
        summary["trace_hashes"][batch_id] = manifest["trace_sha256"]
        seen_seeds = set()
        batch_rows = 0
        with path.open(encoding="utf-8") as stream:
            for line_no, line in enumerate(stream, 1):
                row = json.loads(line)
                batch_rows += 1
                if set(row) != ROW_KEYS or forbidden_paths(row):
                    raise ValueError(f"unexpected/private row field at {batch_id}:{line_no}")
                seed = int(row["seed"])
                if (seed not in seeds or row["collection_id"] != "M-465" or row["batch_id"] != batch_id or
                        row["data_split"] != split or int(row["candidate_slate_size"]) < 0):
                    raise ValueError(f"row identity/count mismatch at {batch_id}:{line_no}")
                state = row["public_state"]
                if set(state) != STATE_KEYS or state["lexicon"] != "nwl23":
                    raise ValueError(f"public state schema/lexicon mismatch at {batch_id}:{line_no}")
                if (len(state["board"]) != 15 or any(len(board_row) != 15 for board_row in state["board"]) or
                        len(state["own_rack"]) > 7 or not 0 <= int(state["opponent_rack_size"]) <= 7 or
                        int(state["bag_count"]) < 0 or sum(state["unseen_counts"].values()) !=
                        int(state["opponent_rack_size"]) + int(state["bag_count"])):
                    raise ValueError(f"invalid public tile state at {batch_id}:{line_no}")
                slate = int(row["candidate_slate_size"])
                summary["candidate_slate_sizes"][str(slate)] += 1
                summary["rows_by_seed"][str(seed)] = summary["rows_by_seed"].get(str(seed), 0) + 1
                seen_seeds.add(seed)
                if int(state["bag_count"]) == 0 and len(state["own_rack"]) + int(state["opponent_rack_size"]) <= 6:
                    summary["eligible_exact_rows"] += 1
                    summary["eligible_by_seed"][str(seed)] = summary["eligible_by_seed"].get(str(seed), 0) + 1
                    summary["eligible_slate_sizes"][str(slate)] += 1
                    if slate >= MIN_SLATE:
                        summary["high_branch_rows"] += 1
                        summary["high_branch_by_seed"][str(seed)] = summary["high_branch_by_seed"].get(str(seed), 0) + 1
        if batch_rows != manifest["decision_rows"] or seen_seeds != set(seeds):
            raise ValueError(f"row/game coverage mismatch: {batch_id}")
        summary["rows"] += batch_rows
        summary["games"] += len(seeds)
    for split_summary in result["splits"].values():
        for key in ("candidate_slate_sizes", "eligible_slate_sizes"):
            split_summary[key] = dict(split_summary[key])
    validation_groups = len(result["splits"]["validation"]["high_branch_by_seed"])
    result["validation_gate"] = {"eligible_validation_groups": validation_groups,
        "minimum_25_groups": validation_groups >= 25,
        "open_m465_root_pvs_analysis": validation_groups >= 25}
    path = VAULT / "M-465_public_audit.json"
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "validation_gate": result["validation_gate"],
        "validation_high_branch_rows": result["splits"]["validation"]["high_branch_rows"]}, sort_keys=True))


if __name__ == "__main__":
    main()
