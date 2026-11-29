"""M843 exact counterexamples to entropy-only information ranking."""
from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
if str(MITSake) not in sys.path:
    sys.path.insert(0, str(MITSake))

from scrabble_engine.m843_decision_voi import SignalResult, choose_signal, evaluate_signal

F = Fraction
PRIOR = (F(1, 4),) * 4
UTILITIES = {
    "A": (F(10), F(10), F(0), F(0)),
    "B": (F(0), F(0), F(10), F(10)),
}
RELEVANT_PERFECT = {
    "low": (F(1), F(1), F(0), F(0)),
    "high": (F(0), F(0), F(1), F(1)),
}
IRRELEVANT_PERFECT = {
    "z0": (F(1), F(0), F(1), F(0)),
    "z1": (F(0), F(1), F(0), F(1)),
}
RELEVANT_NOISY = {
    "low": (F(3, 4), F(3, 4), F(1, 4), F(1, 4)),
    "high": (F(1, 4), F(1, 4), F(3, 4), F(3, 4)),
}
NULL_SIGNAL = {"null": (F(1),) * 4}


def independent_oracle(prior, utilities, likelihoods):
    """Directly sum joint masses by observation, independent of treatment API."""
    prior_value = max(sum(prior[s] * row[s] for s in range(len(prior))) for row in utilities.values())
    signal_value = F(0)
    outcome_mass = {}
    for obs in likelihoods:
        joint = [prior[s] * likelihoods[obs][s] for s in range(len(prior))]
        mass = sum(joint, F(0))
        outcome_mass[obs] = mass
        if mass:
            best = max(
                sum(joint[s] * utilities[action][s] for s in range(len(prior))) / mass
                for action in utilities
            )
            signal_value += mass * best
    return prior_value, signal_value, signal_value - prior_value, outcome_mass


def run() -> dict:
    perfect = evaluate_signal(PRIOR, UTILITIES, RELEVANT_PERFECT)
    irrelevant = evaluate_signal(PRIOR, UTILITIES, IRRELEVANT_PERFECT)
    noisy = evaluate_signal(PRIOR, UTILITIES, RELEVANT_NOISY)
    null = evaluate_signal(PRIOR, UTILITIES, NULL_SIGNAL)
    cases = {
        "null_signal": (null, NULL_SIGNAL),
        "relevant_perfect": (perfect, RELEVANT_PERFECT),
        "irrelevant_perfect": (irrelevant, IRRELEVANT_PERFECT),
        "relevant_noisy": (noisy, RELEVANT_NOISY),
    }
    oracle_rows = {}
    for name, (actual, likelihoods) in cases.items():
        base, with_signal, voi, outcome_mass = independent_oracle(PRIOR, UTILITIES, likelihoods)
        oracle_rows[name] = {
            "base": str(base),
            "with_signal": str(with_signal),
            "voi": str(voi),
            "outcome_mass": {k: str(v) for k, v in outcome_mass.items()},
            "treatment_exact_match": (
                actual.expected_value_without_signal == base
                and actual.expected_value_with_signal == with_signal
                and actual.voi == voi
            ),
        }

    # Compare two equally costly information sources for the frozen case.
    candidates = {"relevant_noisy": noisy, "irrelevant_perfect": irrelevant}
    costs = {name: F(0) for name in candidates}
    selected_by_voi = choose_signal(candidates, costs)
    selected_by_entropy = max(candidates, key=lambda name: candidates[name].information_bits)
    gates = {
        "null_signal_voi_is_zero": null.voi == 0,
        "perfect_relevant_voi_is_5": perfect.voi == F(5),
        "irrelevant_perfect_voi_is_zero": irrelevant.voi == 0,
        "irrelevant_perfect_information_is_one_bit": math.isclose(irrelevant.information_bits, 1.0),
        "noisy_relevant_signal_has_positive_voi": noisy.voi > 0,
        "voi_selects_relevant_noisy_signal": selected_by_voi == "relevant_noisy",
        "entropy_selects_irrelevant_perfect_signal": selected_by_entropy == "irrelevant_perfect",
        "all_independent_oracles_match": all(row["treatment_exact_match"] for row in oracle_rows.values()),
        "all_voi_nonnegative": all(result.voi >= 0 for result, _ in cases.values()),
    }
    return {
        "experiment_id": "M-843",
        "status": "PASS" if all(gates.values()) else "FAIL",
        "gates": gates,
        "signals": {
            name: {
                "expected_value_without_signal": str(result.expected_value_without_signal),
                "expected_value_with_signal": str(result.expected_value_with_signal),
                "voi": str(result.voi),
                "information_bits": result.information_bits,
            }
            for name, (result, _) in cases.items()
        },
        "selected_by_voi": selected_by_voi,
        "selected_by_entropy": selected_by_entropy,
        "independent_oracle": oracle_rows,
        "synthetic_only": True,
        "scrabble_strength_evidence": False,
    }


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(2)
