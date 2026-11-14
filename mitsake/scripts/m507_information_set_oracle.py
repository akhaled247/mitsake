"""Frozen deterministic oracle for M507's hidden-refill response choice."""

from __future__ import annotations

import json
import random
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-507_oracle_results.json"
REPORT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-507_oracle_results.md"
FIXED_PAYOFFS = ((0, 100), (100, 0))  # [reply][hidden refill]
FIXED_WEIGHTS = (1, 1)
PRNG_SEED = 507_2026
TOLERANCE = 1e-9


def candidate_selector(payoffs: tuple[tuple[int, ...], ...], weights: tuple[int, ...]) -> tuple[int, float]:
    """One response for the information set, chosen by weighted expected value."""
    total_weight = float(sum(weights))
    means = [
        sum(float(weight) * float(payoff) for weight, payoff in zip(weights, row, strict=True)) / total_weight
        for row in payoffs
    ]
    selected = min(range(len(means)), key=lambda action: (means[action], action))
    return selected, means[selected]


def exhaustive_information_set_reference(
    payoffs: tuple[tuple[int, ...], ...], weights: tuple[int, ...]
) -> tuple[int, Fraction]:
    """Exact rational expectation for every legal reply, then minimization."""
    denominator = sum(weights)
    action_values = []
    for action_index in range(len(payoffs)):
        numerator = sum(Fraction(weight * payoff) for weight, payoff in zip(weights, payoffs[action_index], strict=True))
        action_values.append(numerator / denominator)
    selected = min(range(len(action_values)), key=lambda action: (action_values[action], action))
    return selected, action_values[selected]


def clairvoyant_worldwise_reference(
    payoffs: tuple[tuple[int, ...], ...], weights: tuple[int, ...]
) -> Fraction:
    """Invalid perfect-information policy: chooses a different reply per hidden draw."""
    denominator = sum(weights)
    numerator = sum(
        Fraction(weight * min(row[world] for row in payoffs))
        for world, weight in enumerate(weights)
    )
    return numerator / denominator


def fixtures() -> list[tuple[tuple[tuple[int, ...], ...], tuple[int, ...]]]:
    rng = random.Random(PRNG_SEED)
    cases = []
    for index in range(100):
        world_count = 2 + index % 5
        action_count = 2 + (index * 3) % 4
        weights = tuple(rng.randint(1, 10) for _ in range(world_count))
        rows = [tuple(rng.randint(-100, 100) for _ in range(world_count)) for _ in range(action_count)]
        # Frozen tie cases exercise deterministic action-index tie-breaking.
        if index % 10 == 0:
            rows[-1] = rows[0]
        if index % 13 == 0:
            rows = [rows[0] for _ in rows]
        cases.append((tuple(rows), weights))
    return cases


def main() -> None:
    cases = [(FIXED_PAYOFFS, FIXED_WEIGHTS), *fixtures()]
    exact_checks = []
    total_strategy_fusion_bias = Fraction(0)
    bias_count = 0
    for index, (payoffs, weights) in enumerate(cases):
        candidate_action, candidate_value = candidate_selector(payoffs, weights)
        exact_action, exact_value = exhaustive_information_set_reference(payoffs, weights)
        if candidate_action != exact_action or abs(candidate_value - float(exact_value)) > TOLERANCE:
            raise AssertionError(f"candidate/reference mismatch in fixture {index}")
        clairvoyant = clairvoyant_worldwise_reference(payoffs, weights)
        bias = exact_value - clairvoyant
        if bias > 0:
            bias_count += 1
        total_strategy_fusion_bias += bias
        exact_checks.append({
            "fixture": index,
            "action_count": len(payoffs),
            "world_count": len(weights),
            "selected_action_index": candidate_action,
            "expected_value": float(exact_value),
            "clairvoyant_value": float(clairvoyant),
            "information_leak_penalty": float(bias),
        })

    if exact_checks[0]["expected_value"] != 50.0 or exact_checks[0]["clairvoyant_value"] != 0.0:
        raise AssertionError("fixed strategy-fusion counterexample did not reproduce its preregistered values")
    result = {
        "experiment_id": "M-507",
        "status": "MECHANISM_ORACLE_PASS",
        "seed_use": "none; deterministic synthetic payoff fixtures only",
        "fixture_count": len(cases),
        "exact_candidate_reference_matches": len(exact_checks),
        "tolerance": TOLERANCE,
        "fixed_counterexample": exact_checks[0],
        "generated_fixture_prng_seed": PRNG_SEED,
        "generated_fixture_count": 100,
        "generated_world_counts": sorted({case[0].__len__() for case in cases[1:]}),
        "generated_action_counts": sorted({len(case[0]) for case in cases[1:]}),
        "generated_fixtures_with_positive_information_leak_penalty": bias_count,
        "mean_generated_information_leak_penalty": float(total_strategy_fusion_bias / len(cases[1:])),
        "fixtures": exact_checks,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    REPORT.write_text(
        "# M507 mechanism oracle results\n\n"
        "**PASS: the shared-information-set selector matches exact finite enumeration on the frozen fixtures.** This is a deterministic mechanism test, not a Scrabble-strength result.\n\n"
        f"- Exact fixtures: {len(exact_checks)}/101 action/value matches within {TOLERANCE:g}\n"
        "- Fixed two-world counterexample: clairvoyant response value 0; one response chosen before the hidden refill yields 50\n"
        f"- Generated fixtures: 100, PRNG seed {PRNG_SEED}; positive clairvoyance penalty in {bias_count}/100\n"
        f"- Mean clairvoyance penalty over generated fixtures: {result['mean_generated_information_leak_penalty']:.3f}\n\n"
        "No engine code, match seed, champion configuration, or promotion criterion changed. Next gate: source-level confirmation of the exact sampled-refill visibility in EX-224's native call path; only then consider an opt-in expected-response implementation.\n",
        encoding="utf-8",
    )
    print(json.dumps({key: value for key, value in result.items() if key != "fixtures"}, indent=2))


if __name__ == "__main__":
    main()
