"""Preregistered marginal and common-scenario audit for M682 rollout seeds."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-682_scenario_audit.json"


def lag_one_correlation(values: list[float]) -> float:
    mean = sum(values) / len(values)
    centered = [value - mean for value in values]
    denominator = math.sqrt(
        sum(value * value for value in centered[:-1])
        * sum(value * value for value in centered[1:])
    )
    if denominator == 0:
        return 0.0
    return sum(a * b for a, b in zip(centered[:-1], centered[1:])) / denominator


def main() -> None:
    from scrabble_engine.m682_rollout import (
        physical_scenario_assignment,
        scenario_seed,
    )

    unseen = {"A": 3, "B": 2, "C": 5}
    size = 5000
    arms = 8
    seeds = [scenario_seed("M682-scenario-audit", 1, i) for i in range(size)]
    if len(set(seeds)) != size:
        raise AssertionError("scenario seed collision")

    rows = []
    for seed in seeds:
        first = physical_scenario_assignment(unseen, 7, seed)
        for _arm in range(arms):
            if physical_scenario_assignment(unseen, 7, seed) != first:
                raise AssertionError("common scenario differs across arms")
        if physical_scenario_assignment(unseen, 7, seed) != first:
            raise AssertionError("scenario assignment is not repeatable")
        rack, bag = first
        rows.append((rack, bag))

    rack_a_counts = [rack.count("A") for rack, _bag in rows]
    expected_rack_a = 2.1
    rack_a_sd = 0.7
    rack_a_se = rack_a_sd / math.sqrt(size)
    rack_a_mean = sum(rack_a_counts) / size
    if abs(rack_a_mean - expected_rack_a) > 5 * rack_a_se:
        raise AssertionError("opponent rack A count outside preregistered tolerance")

    first_bag = [bag[0] for _rack, bag in rows]
    bag_probabilities = {"A": 0.3, "B": 0.2, "C": 0.5}
    bag_counts = {token: first_bag.count(token) for token in bag_probabilities}
    bag_frequencies = {token: count / size for token, count in bag_counts.items()}
    for token, probability in bag_probabilities.items():
        se = math.sqrt(probability * (1 - probability) / size)
        if abs(bag_frequencies[token] - probability) > 5 * se:
            raise AssertionError(f"first bag token {token} outside preregistered tolerance")

    indicators = {
        "rack_contains_A": [float("A" in rack) for rack, _bag in rows],
        **{
            f"first_bag_is_{token}": [float(first == token) for first in first_bag]
            for token in bag_probabilities
        },
    }
    correlations = {
        name: lag_one_correlation(values) for name, values in indicators.items()
    }
    correlation_limit = 5 / math.sqrt(size - 1)
    if any(abs(value) > correlation_limit for value in correlations.values()):
        raise AssertionError("lag-1 correlation exceeds preregistered tolerance")

    payload = {
        "experiment": "M682",
        "audit": "fixed-seed physical assignment marginal and common-scenario audit",
        "status": "PASS",
        "synthetic_unseen": unseen,
        "opponent_rack_size": 7,
        "scenario_count": size,
        "scenario_seed_unique_count": len(set(seeds)),
        "arm_replay_count_per_scenario": arms,
        "all_arm_assignments_identical": True,
        "all_assignments_repeatable": True,
        "rack_A_count_mean": rack_a_mean,
        "rack_A_expected_mean": expected_rack_a,
        "rack_A_mean_tolerance": 5 * rack_a_se,
        "first_bag_counts": bag_counts,
        "first_bag_frequencies": bag_frequencies,
        "first_bag_expected_probabilities": bag_probabilities,
        "lag1_correlations": correlations,
        "lag1_absolute_limit": correlation_limit,
        "assignment_rows_sha256": hashlib.sha256(
            json.dumps(
                [[list(rack), list(bag)] for rack, bag in rows],
                separators=(",", ":"),
            ).encode()
        ).hexdigest(),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["audit_sha256"] = hashlib.sha256(encoded).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
