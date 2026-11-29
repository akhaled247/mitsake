"""Exact finite-state decision value of information research primitive."""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class SignalResult:
    expected_value_without_signal: Fraction
    expected_value_with_signal: Fraction
    voi: Fraction
    information_bits: float
    outcome_probabilities: tuple[tuple[str, Fraction], ...]
    posterior_by_outcome: tuple[tuple[str, tuple[Fraction, ...]], ...]


def _validate(
    prior: Sequence[Fraction],
    utilities: Mapping[str, Sequence[Fraction]],
    likelihoods: Mapping[str, Sequence[Fraction]],
) -> None:
    if not prior or any(p < 0 for p in prior) or sum(prior, Fraction(0)) != 1:
        raise ValueError("prior must be a nonempty normalized distribution")
    if not utilities or any(len(row) != len(prior) for row in utilities.values()):
        raise ValueError("each action must have one utility per hidden state")
    if not likelihoods or any(len(row) != len(prior) for row in likelihoods.values()):
        raise ValueError("each signal outcome must have one likelihood per state")
    if any(p < 0 or p > 1 for row in likelihoods.values() for p in row):
        raise ValueError("signal likelihoods must be probabilities")
    for state_index in range(len(prior)):
        if sum((row[state_index] for row in likelihoods.values()), Fraction(0)) != 1:
            raise ValueError("signal outcome likelihoods must sum to one in each state")


def _bayes_value(
    belief: Sequence[Fraction], utilities: Mapping[str, Sequence[Fraction]]
) -> Fraction:
    return max(
        sum((belief[i] * utility[i] for i in range(len(belief))), Fraction(0))
        for utility in utilities.values()
    )


def evaluate_signal(
    prior: Sequence[Fraction],
    utilities: Mapping[str, Sequence[Fraction]],
    likelihoods: Mapping[str, Sequence[Fraction]],
) -> SignalResult:
    """Compute exact expected Bayes value and VOI; entropy is diagnostic only."""
    _validate(prior, utilities, likelihoods)
    base_value = _bayes_value(prior, utilities)
    outcome_rows = []
    posterior_rows = []
    expected_value = Fraction(0)
    posterior_entropy = 0.0
    prior_entropy = -sum(float(p) * math.log2(float(p)) for p in prior if p)
    for outcome, likelihood_by_state in likelihoods.items():
        joint = tuple(prior[i] * likelihood_by_state[i] for i in range(len(prior)))
        probability = sum(joint, Fraction(0))
        outcome_rows.append((outcome, probability))
        if probability == 0:
            posterior = tuple(Fraction(0) for _ in prior)
        else:
            posterior = tuple(mass / probability for mass in joint)
            expected_value += probability * _bayes_value(posterior, utilities)
            posterior_entropy += float(probability) * -sum(
                float(p) * math.log2(float(p)) for p in posterior if p
            )
        posterior_rows.append((outcome, posterior))
    if sum((p for _, p in outcome_rows), Fraction(0)) != 1:
        raise AssertionError("signal outcome probabilities do not sum to one")
    voi = expected_value - base_value
    if voi < 0:
        raise AssertionError("free information cannot lower the optimal Bayes value")
    return SignalResult(
        expected_value_without_signal=base_value,
        expected_value_with_signal=expected_value,
        voi=voi,
        information_bits=prior_entropy - posterior_entropy,
        outcome_probabilities=tuple(outcome_rows),
        posterior_by_outcome=tuple(posterior_rows),
    )


def choose_signal(
    results: Mapping[str, SignalResult], costs: Mapping[str, Fraction]
) -> str:
    if set(results) != set(costs) or not results:
        raise ValueError("every signal needs exactly one cost")
    return min(results, key=lambda name: (-(results[name].voi - costs[name]), name))
