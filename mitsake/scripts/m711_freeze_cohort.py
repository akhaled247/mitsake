"""Blind public-complexity selection for M711."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.m709_one_reply import rack_world_probabilities
from scrabble_engine.repo_layout import AI_VAULT_ROOT

EXP = AI_VAULT_ROOT / "experiments"
COHORT = EXP / "M-711_public_cohort.json"
OUTPUT = EXP / "M-711_cohort_freeze.json"


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite M711 cohort freeze: {OUTPUT}")
    rows = json.loads(COHORT.read_text(encoding="utf-8"))["rows"]
    ranges = {"development": (7110301, 7110320), "heldout": (7110321, 7110340)}
    selected, eligible_counts = {}, {}
    for split, (first, last) in ranges.items():
        eligible = []
        for row in rows:
            if not first <= row["source_seed"] <= last:
                continue
            if (row["bag_count"] not in (1, 2, 3) or len(row["rack"]) != 7
                    or row["legal_root_action_count"] < 2
                    or sum(row["unseen"].values()) != row["opponent_rack_size"] + row["bag_count"]):
                continue
            worlds = len(rack_world_probabilities(row["unseen"], row["opponent_rack_size"]))
            complexity = worlds * row["legal_root_action_count"]
            eligible.append((complexity, row["source_seed"], row["turn_index"], worlds,
                             row["legal_root_action_count"]))
        eligible_counts[split] = len(eligible)
        if len(eligible) < 5:
            raise RuntimeError(f"M711 needs five eligible {split} roots, got {len(eligible)}")
        selected[split] = [
            {"source_seed": seed, "turn_index": turn, "hidden_world_count": worlds,
             "legal_root_action_count": actions, "public_complexity": complexity}
            for complexity, seed, turn, worlds, actions in sorted(eligible)[:5]
        ]
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    payload = {
        "experiment": "M711",
        "cohort_sha256": cohort["cohort_sha256"],
        "selection_rule": "five lowest public hidden-world-count times legal-root-count per split",
        "eligible_root_counts": eligible_counts,
        "selected": selected,
        "policy_values_opened": False,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUTPUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
