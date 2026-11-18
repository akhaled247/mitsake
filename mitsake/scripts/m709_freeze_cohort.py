"""Blind public-complexity selection of M709 local roots."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.m709_one_reply import rack_world_probabilities
from scrabble_engine.repo_layout import AI_VAULT_ROOT

EXPERIMENTS = AI_VAULT_ROOT / "experiments"
COHORT = EXPERIMENTS / "M-709_public_cohort.json"
OUTPUT = EXPERIMENTS / "M-709_cohort_freeze.json"


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite M709 cohort freeze: {OUTPUT}")
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    rows = cohort["rows"]
    split_ranges = {
        "development": (7090201, 7090220),
        "heldout": (7090221, 7090240),
    }
    selected = {}
    eligible_counts = {}
    for split, (first, last) in split_ranges.items():
        eligible = []
        for row in rows:
            if not first <= row["source_seed"] <= last:
                continue
            unseen = row["unseen"]
            if (row["bag_count"] not in (1, 2, 3)
                    or len(row["rack"]) != 7
                    or row["legal_root_action_count"] < 2
                    or sum(unseen.values()) != row["opponent_rack_size"] + row["bag_count"]):
                continue
            world_count = len(rack_world_probabilities(unseen, row["opponent_rack_size"]))
            complexity = world_count * row["legal_root_action_count"]
            eligible.append((complexity, row["source_seed"], row["turn_index"], world_count))
        eligible_counts[split] = len(eligible)
        if len(eligible) < 5:
            raise RuntimeError(f"M709 needs five eligible {split} roots; got {len(eligible)}")
        chosen = sorted(eligible)[:5]
        selected[split] = [
            {"source_seed": seed, "turn_index": turn, "hidden_world_count": worlds,
             "legal_root_action_count": next(
                 row["legal_root_action_count"] for row in rows
                 if row["source_seed"] == seed and row["turn_index"] == turn
             ), "public_complexity": complexity}
            for complexity, seed, turn, worlds in chosen
        ]
    payload = {
        "experiment": "M709",
        "cohort_sha256": cohort["cohort_sha256"],
        "selection_rule": "five lowest public hidden-world-count times legal-root-count per seed split",
        "eligible_root_counts": eligible_counts,
        "selected": selected,
        "policy_values_opened": False,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["freeze_sha256"] = hashlib.sha256(encoded).hexdigest()
    OUTPUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
