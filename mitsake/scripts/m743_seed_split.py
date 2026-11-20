"""Deterministic M743 seed-cluster split; contains no outcome data."""
from __future__ import annotations

import json
import random
from pathlib import Path


BASE_SEED = 20297080
CLUSTERS = 100
OUTPUT = (Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault"
          / "experiments" / "M-743_seed_split.json")


def main() -> None:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite M743 split: {OUTPUT}")
    seeds = list(range(BASE_SEED, BASE_SEED + CLUSTERS))
    random.Random(743).shuffle(seeds)
    payload = {
        "experiment_id": "M-743",
        "status": "FROZEN_PRE_OUTCOME",
        "generator": "Python random.Random(743).shuffle(sorted(range(20297080, 20297180)))",
        "train_seeds": seeds[:60],
        "validation_seeds": seeds[60:80],
        "sealed_test_seeds": seeds[80:],
        "seat_swap_games_stay_in_same_seed_cluster": True,
        "outcomes_read": False,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: (len(v) if isinstance(v, list) else v)
                      for k, v in payload.items() if "seeds" not in k}, indent=2))


if __name__ == "__main__":
    main()
