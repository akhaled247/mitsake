"""Exact finite-style marginalization primitives for M650 research only.

These functions do not alter SearchAgent defaults or participate in gameplay.
They represent log posterior mass over a finite, fixed opponent-style support.
"""
from __future__ import annotations

import math
from collections.abc import Sequence


def _logsumexp(values: Sequence[float]) -> float:
    if not values:
        raise ValueError("style support must be nonempty")
    maximum = max(values)
    if maximum == -math.inf:
        return -math.inf
    if not math.isfinite(maximum):
        raise ValueError("log weights must be finite or negative infinity")
    return maximum + math.log(sum(math.exp(value - maximum) for value in values))


def normalize_log_weights(log_weights: Sequence[float]) -> tuple[float, ...]:
    """Normalize finite log weights, rejecting an impossible all-zero posterior."""
    values = tuple(float(value) for value in log_weights)
    if not values or any(math.isnan(value) or value == math.inf for value in values):
        raise ValueError("log weights must be a nonempty sequence without NaN or +infinity")
    normalizer = _logsumexp(values)
    if normalizer == -math.inf:
        raise ValueError("all styles have zero posterior support")
    return tuple(value - normalizer for value in values)


def update_style_log_posterior(
    prior_log_weights: Sequence[float], action_log_likelihoods: Sequence[float]
) -> tuple[tuple[float, ...], float]:
    """Bayes-update the finite style posterior and return the log evidence.

    `action_log_likelihoods[g]` is log P(observed legal action | rack trajectory,
    style g). The style set and its prior are fixed externally for the game.
    The normalized log posterior is suitable for carrying to the next action.
    """
    if len(prior_log_weights) != len(action_log_likelihoods) or not prior_log_weights:
        raise ValueError("prior and likelihood vectors must have the same nonzero length")
    prior = normalize_log_weights(prior_log_weights)
    likelihoods = tuple(float(value) for value in action_log_likelihoods)
    if any(math.isnan(value) or value == math.inf or value > 1e-12 for value in likelihoods):
        raise ValueError("log action likelihoods must be <= 0, finite, or negative infinity")
    joint = tuple(p + likelihood for p, likelihood in zip(prior, likelihoods))
    log_evidence = _logsumexp(joint)
    if log_evidence == -math.inf:
        raise ValueError("observed action has zero likelihood under every style")
    return tuple(value - log_evidence for value in joint), log_evidence
