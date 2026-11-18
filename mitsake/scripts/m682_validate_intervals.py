"""Frozen 5,000-repetition adaptive-coverage check for M682 Hoeffding bounds."""
from __future__ import annotations

import json
import hashlib
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.m682_bai import confidence_bound_lucb

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-682_interval_coverage.json"

REPETITIONS = 5_000
MASTER_SEED = 6_820_501
PROBABILITIES = (0.05, 0.15, 0.28, 0.42, 0.57, 0.69, 0.82, 0.94)
BOUNDS = tuple((-4.0 - i, 4.0 + i) for i in range(8))


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M682 coverage result: {OUT}")
    rng = random.Random(MASTER_SEED)
    covered = 0
    total_arm_misses = 0
    allocations = [0] * len(PROBABILITIES)
    for _ in range(REPETITIONS):
        uniforms = [rng.random() for _ in range(256)]
        means = tuple(
            lo + probability * (hi - lo)
            for probability, (lo, hi) in zip(PROBABILITIES, BOUNDS)
        )

        def sample(arm: int, scenario_index: int) -> float:
            lo, hi = BOUNDS[arm]
            return hi if uniforms[scenario_index] < PROBABILITIES[arm] else lo

        result = confidence_bound_lucb(
            len(PROBABILITIES), sample, BOUNDS, budget=256, delta=0.05
        )
        misses = sum(
            not (result.lower_bounds[arm] <= means[arm] <= result.upper_bounds[arm])
            for arm in range(len(PROBABILITIES))
        )
        total_arm_misses += misses
        covered += misses == 0
        for arm, count in enumerate(result.sample_counts):
            allocations[arm] += count
    coverage = covered / REPETITIONS
    payload = {
        "repetitions": REPETITIONS,
        "master_seed": MASTER_SEED,
        "joint_coverage": coverage,
        "joint_misses": REPETITIONS - covered,
        "arm_mean_misses": total_arm_misses,
        "mean_arm_allocations": [count / REPETITIONS for count in allocations],
        "pass": coverage >= 0.95,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["result_sha256"] = hashlib.sha256(canonical).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, sort_keys=True, indent=2))
    if not payload["pass"]:
        raise SystemExit("M682 adaptive interval coverage gate failed")


if __name__ == "__main__":
    main()
