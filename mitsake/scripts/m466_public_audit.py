"""Integrity/privacy and public eligibility audit for M466 only."""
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
    "validation-01": ("validation", tuple(range(20267765, 20267770))),
    "validation-02": ("validation", tuple(range(20267770, 20267775))),
    "validation-03": ("validation", tuple(range(20267775, 20267780))),
    "validation-04": ("validation", tuple(range(20267780, 20267785))),
    "validation-05": ("validation", tuple(range(20267785, 20267790))),
    "validation-06": ("validation", tuple(range(20267790, 20267795))),
    "validation-07": ("validation", tuple(range(20267795, 20267800))),
    "validation-08": ("validation", tuple(range(20267800, 20267805))),
    "validation-09": ("validation", tuple(range(20267805, 20267810))),
    "validation-10": ("validation", tuple(range(20267810, 20267815))),
    "validation-11": ("validation", tuple(range(20267815, 20267820))),
    "validation-12": ("validation", tuple(range(20267820, 20267825))),
    "validation-13": ("validation", tuple(range(20267825, 20267830))),
    "validation-14": ("validation", tuple(range(20267830, 20267835))),
    "validation-15": ("validation", tuple(range(20267835, 20267840))),
    "validation-16": ("validation", tuple(range(20267840, 20267845))),
    "validation-17": ("validation", tuple(range(20267845, 20267850))),
    "validation-18": ("validation", tuple(range(20267850, 20267855))),
    "validation-19": ("validation", tuple(range(20267855, 20267860))),
    "validation-20": ("validation", tuple(range(20267860, 20267865))),
    "validation-21": ("validation", tuple(range(20267865, 20267870))),
    "validation-22": ("validation", tuple(range(20267870, 20267875))),
    "validation-23": ("validation", tuple(range(20267875, 20267880))),
    "validation-24": ("validation", tuple(range(20267880, 20267885))),
    "validation-25": ("validation", tuple(range(20267885, 20267890))),
    "validation-26": ("validation", tuple(range(20267890, 20267895))),
    "validation-27": ("validation", tuple(range(20267895, 20267900))),
    "validation-28": ("validation", tuple(range(20267900, 20267905))),
    "validation-29": ("validation", tuple(range(20267905, 20267910))),
    "validation-30": ("validation", tuple(range(20267910, 20267915))),
    "validation-31": ("validation", tuple(range(20267915, 20267920))),
    "validation-32": ("validation", tuple(range(20267920, 20267925))),
    "validation-33": ("validation", tuple(range(20267925, 20267930))),
    "validation-34": ("validation", tuple(range(20267930, 20267935))),
    "validation-35": ("validation", tuple(range(20267935, 20267940))),
    "validation-36": ("validation", tuple(range(20267940, 20267945))),
    "validation-37": ("validation", tuple(range(20267945, 20267950))),
    "validation-38": ("validation", tuple(range(20267950, 20267955))),
    "validation-39": ("validation", tuple(range(20267955, 20267960))),
    "validation-40": ("validation", tuple(range(20267960, 20267965))),
    "validation-41": ("validation", tuple(range(20267965, 20267970))),
    "validation-42": ("validation", tuple(range(20267970, 20267975))),
    "validation-43": ("validation", tuple(range(20267975, 20267980))),
    "validation-44": ("validation", tuple(range(20267980, 20267985))),
    "validation-45": ("validation", tuple(range(20267985, 20267990))),
    "validation-46": ("validation", tuple(range(20267990, 20267995))),
    "validation-47": ("validation", tuple(range(20267995, 20268000))),
    "validation-48": ("validation", tuple(range(20268000, 20268005))),
    "validation-49": ("validation", tuple(range(20268005, 20268010))),
    "validation-50": ("validation", tuple(range(20268010, 20268015))),
    "validation-51": ("validation", tuple(range(20268015, 20268020))),
    "validation-52": ("validation", tuple(range(20268020, 20268025))),
    "validation-53": ("validation", tuple(range(20268025, 20268030))),
    "validation-54": ("validation", tuple(range(20268030, 20268035))),
    "validation-55": ("validation", tuple(range(20268035, 20268040))),
    "validation-56": ("validation", tuple(range(20268040, 20268045))),
    "validation-57": ("validation", tuple(range(20268045, 20268050))),
    "validation-58": ("validation", tuple(range(20268050, 20268055))),
    "validation-59": ("validation", tuple(range(20268055, 20268060))),
    "validation-60": ("validation", tuple(range(20268060, 20268065))),
    "validation-61": ("validation", tuple(range(20268065, 20268070))),
    "validation-62": ("validation", tuple(range(20268070, 20268075))),
    "validation-63": ("validation", tuple(range(20268075, 20268080))),
    "validation-64": ("validation", tuple(range(20268080, 20268085))),
    "validation-65": ("validation", tuple(range(20268085, 20268090))),
    "validation-66": ("validation", tuple(range(20268090, 20268095))),
    "validation-67": ("validation", tuple(range(20268095, 20268100))),
    "validation-68": ("validation", tuple(range(20268100, 20268105))),
    "validation-69": ("validation", tuple(range(20268105, 20268110))),
    "validation-70": ("validation", tuple(range(20268110, 20268115))),
    "validation-71": ("validation", tuple(range(20268115, 20268120))),
    "validation-72": ("validation", tuple(range(20268120, 20268125))),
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
    aggregate = json.loads((VAULT / "M-466_collection_manifest.json").read_text(encoding="utf-8"))
    if aggregate.get("collection_id") != "M-466" or aggregate.get("status") != "complete":
        raise ValueError("M466 collection incomplete")
    if aggregate.get("batch_ids") != list(BATCHES) or len(aggregate.get("batches", [])) != len(BATCHES):
        raise ValueError("M466 batch manifest mismatch")
    result = {"experiment_id": "M-466", "status": "PASS", "move_regret_values_opened": False,
              "actions_opened": False, "outcomes_opened": False, "test_split_opened": False,
              "min_candidate_slate": MIN_SLATE, "splits": {}}
    for batch_id, (split, seeds) in BATCHES.items():
        manifest = json.loads((VAULT / f"M-466_{batch_id}_manifest.json").read_text(encoding="utf-8"))
        path = TRACE / f"M-466_{batch_id}.jsonl"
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
                if (seed not in seeds or row["collection_id"] != "M-466" or row["batch_id"] != batch_id or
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
        "minimum_200_groups": validation_groups >= 200,
        "open_m466_root_pvs_analysis": validation_groups >= 200}
    path = VAULT / "M-466_public_audit.json"
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "validation_gate": result["validation_gate"],
        "validation_high_branch_rows": result["splits"]["validation"]["high_branch_rows"]}, sort_keys=True))


if __name__ == "__main__":
    main()
