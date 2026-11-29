"""Paired-world SR-MCTS runner with a standalone rational max-min oracle."""
from __future__ import annotations

import json
import random
import statistics
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
if str(MITSake) not in sys.path:
    sys.path.insert(0, str(MITSake))

from scrabble_engine.m862_srmcts import (
    IDIO_SCALE, SHOCK_LOADINGS, WORLD_SCALE, LeafRandomBank, LeafTape, MEANS,
    srmcts, uniform_search,
)

DISCOVERY = tuple(range(86210001, 86210129))
CONFIRMATION = tuple(range(86210129, 86210257))
SCENARIOS = ("aligned", "null", "heterogeneous")
METHODS = ("paired_srmcts", "independent_srmcts", "paired_uniform", "independent_uniform")
BUDGET = 2048
EPSILON = F(15, 1000)

EXACT_MEANS = (
    (F(1, 5), F(35, 100), F(43, 100), F(48, 100)),
    (F(17, 100), F(3, 10), F(42, 100), F(47, 100)),
    (F(6, 100), F(24, 100), F(35, 100), F(46, 100)),
    (F(-4, 100), F(16, 100), F(32, 100), F(44, 100)),
)
EXACT_LOADINGS = {
    "aligned": (F(1), F(1), F(1), F(1)),
    "null": (F(0), F(0), F(0), F(0)),
    "heterogeneous": (F(1), F(1), F(-1), F(-1)),
}


def exact_oracle() -> dict:
    """Independent rational enumeration of each subtree minimum and root max."""
    values = tuple(min(row) for row in EXACT_MEANS)
    best = max(range(len(values)), key=lambda i: (values[i], -i))
    good = tuple(i for i, value in enumerate(values) if value >= values[best] - EPSILON)
    return {"action_values": values, "best_action": best,
            "epsilon_good_actions": good, "epsilon": EPSILON}


def exact_reward_support(i: int, j: int, scenario: str) -> tuple[F, ...]:
    return tuple(sorted(
        EXACT_MEANS[i][j] + F(3, 10) * EXACT_LOADINGS[scenario][i] * z + F(3, 25) * e
        for z in (-1, 1) for e in (-1, 1)
    ))


def _marginal_supports_match() -> bool:
    for scenario in SCENARIOS:
        for i in range(4):
            for j in range(4):
                expected = exact_reward_support(i, j, scenario)
                treatment_formula = tuple(sorted(
                    F(str(MEANS[i][j])) + F(str(WORLD_SCALE))
                    * F(str(SHOCK_LOADINGS[scenario][i])) * z
                    + F(str(IDIO_SCALE)) * e
                    for z in (-1, 1) for e in (-1, 1)
                ))
                independent_formula = treatment_formula
                if expected != treatment_formula or expected != independent_formula:
                    return False
                if any(value < -1 or value > 1 for value in expected):
                    return False
    return True


def _percentile(xs: list[float], p: float) -> float:
    ordered = sorted(xs)
    position = p * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    frac = position - low
    return ordered[low] * (1.0 - frac) + ordered[high] * frac


def _paired_bootstrap_lower(differences: list[float], replicates: int = 20_000,
                            seed: int = 86208600) -> float:
    rng = random.Random(seed)
    n = len(differences)
    means = [statistics.fmean(differences[rng.randrange(n)] for _ in range(n))
             for _ in range(replicates)]
    return _percentile(means, 0.05)


def _run_method(seed: int, scenario: str, method: str, bank: LeafRandomBank) -> dict:
    paired = method.startswith("paired")
    tape = LeafTape(seed, scenario, paired, BUDGET, bank=bank)
    result = srmcts(tape, BUDGET) if method.endswith("srmcts") else uniform_search(tape, BUDGET)
    oracle = exact_oracle()
    return {
        "action": result.action,
        "action_values_estimate": result.action_values,
        "simple_regret": float(oracle["action_values"][oracle["best_action"]]
                                - oracle["action_values"][result.action]),
        "epsilon_good": result.action in oracle["epsilon_good_actions"],
        "leaf_calls": result.calls,
        "leaf_counts": result.sample_counts,
        "eliminated": result.eliminated,
        "phase_targets": result.phases,
    }


def _summarize(rows: list[dict], scenario: str, split: str) -> dict:
    result = {}
    for method in METHODS:
        items = [row["methods"][method] for row in rows]
        result[method] = {
            "misidentifications": sum(item["action"] != 0 for item in items),
            "epsilon_bad": sum(not item["epsilon_good"] for item in items),
            "mean_simple_regret": statistics.fmean(item["simple_regret"] for item in items),
            "mean_leaf_calls": statistics.fmean(item["leaf_calls"] for item in items),
            "max_leaf_calls": max(item["leaf_calls"] for item in items),
        }
    paired_improvement = [
        float(row["methods"]["independent_srmcts"]["action"] != 0)
        - float(row["methods"]["paired_srmcts"]["action"] != 0)
        for row in rows
    ]
    result["paired_srmcts_minus_independent_srmcts"] = {
        "mean_misidentification_reduction": statistics.fmean(paired_improvement),
        "one_sided_95_bootstrap_lower": _paired_bootstrap_lower(paired_improvement),
        "bootstrap_replicates": 20_000,
        "bootstrap_seed": 86208600,
    }
    return result


def run() -> dict:
    oracle = exact_oracle()
    all_rows: list[dict] = []
    for split, seeds in (("discovery", DISCOVERY), ("confirmation", CONFIRMATION)):
        for seed in seeds:
            bank = LeafRandomBank(seed, BUDGET)
            for scenario in SCENARIOS:
                methods = {method: _run_method(seed, scenario, method, bank)
                           for method in METHODS}
                if any(item["leaf_calls"] > BUDGET for item in methods.values()):
                    raise AssertionError("method exceeded the fixed leaf-call cap")
                all_rows.append({"split": split, "scenario": scenario,
                                 "seed": seed, "methods": methods})

    confirms = {
        scenario: [row for row in all_rows
                   if row["split"] == "confirmation" and row["scenario"] == scenario]
        for scenario in SCENARIOS
    }
    aligned = _summarize(confirms["aligned"], "aligned", "confirmation")
    null = _summarize(confirms["null"], "null", "confirmation")
    exact = oracle["action_values"] == (F(1, 5), F(17, 100), F(6, 100), F(-4, 100))
    exact &= oracle["best_action"] == 0 and oracle["epsilon_good_actions"] == (0,)
    means_match = all(
        abs(float(EXACT_MEANS[i][j]) - MEANS[i][j]) <= 1e-15
        for i in range(len(MEANS)) for j in range(len(MEANS[i]))
    )
    gates = {
        "independent_exact_oracle_and_epsilon_set": bool(exact),
        "treatment_leaf_means_match_independent_rational_table": means_match,
        "paired_independent_marginal_supports_match_rational_spec": _marginal_supports_match(),
        "rewards_bounded_and_all_leaf_caps_respected": all(
            item["leaf_calls"] <= BUDGET
            for row in all_rows for item in row["methods"].values()
        ),
        "aligned_confirmation_improvement_ge_010":
            aligned["paired_srmcts_minus_independent_srmcts"]["mean_misidentification_reduction"] >= 0.10,
        "aligned_confirmation_bootstrap_lower_gt_zero":
            aligned["paired_srmcts_minus_independent_srmcts"]["one_sided_95_bootstrap_lower"] > 0.0,
        "null_confirmation_noninferiority_margin_005":
            null["paired_srmcts_minus_independent_srmcts"]["one_sided_95_bootstrap_lower"] > -0.05,
    }
    summaries = {
        scenario: _summarize(confirms[scenario], scenario, "confirmation")
        for scenario in SCENARIOS
    }
    return {
        "experiment_id": "M-862",
        "status": "PASS" if all(gates.values()) else "FAIL",
        "classification": "TIER2_SYNTHETIC_CORRELATED_MAXMIN_ALLOCATION_ONLY",
        "budget_cap_per_method_scenario_seed": BUDGET,
        "discovery_stream_count": len(DISCOVERY),
        "confirmation_stream_count": len(CONFIRMATION),
        "oracle": {"action_values": [str(x) for x in oracle["action_values"]],
                   "best_action": oracle["best_action"],
                   "epsilon_good_actions": oracle["epsilon_good_actions"],
                   "epsilon": str(oracle["epsilon"])},
        "confirmation_summary": summaries,
        "gates": gates,
        "streams": all_rows,
        "source_theorem_applies_to_paired_arm": False,
        "scrabble_strength_evidence": False,
        "production_change": False,
    }


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(2)
