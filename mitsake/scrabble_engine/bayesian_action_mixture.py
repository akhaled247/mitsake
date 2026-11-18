"""Finite online Bayesian model averaging for action-choice likelihoods.

This is an experiment primitive: callers provide one observed action's log
likelihood under each frozen policy model. The prediction is scored using the
pre-action weights; only then are those weights updated with that observation.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import NamedTuple


class PrequentialActionScore(NamedTuple):
    mixture_log_probability: float
    baseline_log_probability: float
    posterior_log_weights: tuple[float, ...]


def _logsumexp(values: Sequence[float]) -> float:
    if not values:
        raise ValueError("at least one log value is required")
    maximum = max(values)
    if not math.isfinite(maximum):
        if maximum == -math.inf:
            return -math.inf
        raise ValueError("log values must be finite or negative infinity")
    total = math.fsum(math.exp(value - maximum) for value in values)
    return maximum + math.log(total)


def normalized_log_weights(log_weights: Sequence[float]) -> tuple[float, ...]:
    """Normalize log weights without changing their represented distribution."""
    if not log_weights or any(math.isnan(value) or value == math.inf for value in log_weights):
        raise ValueError("log weights must be a nonempty finite vector")
    normalizer = _logsumexp(log_weights)
    if normalizer == -math.inf:
        raise ValueError("at least one model must have nonzero weight")
    return tuple(value - normalizer for value in log_weights)


def uniform_log_weights(model_count: int) -> tuple[float, ...]:
    """Return the preregistered uniform prior over a finite model grid."""
    if model_count < 1:
        raise ValueError("model_count must be positive")
    return (-math.log(model_count),) * model_count


def predict_then_update(
    log_weights: Sequence[float],
    action_log_likelihoods: Sequence[float],
) -> tuple[float, tuple[float, ...]]:
    """Score the current action before incorporating it into the posterior.

    Returns `(predictive_log_probability, posterior_log_weights)`. The input
    weights are normalized internally. A `-inf` likelihood is allowed for a
    model that assigns zero probability to the observed action.
    """
    if len(log_weights) != len(action_log_likelihoods) or not log_weights:
        raise ValueError("weights and action likelihoods must have equal nonzero length")
    if any(math.isnan(value) or value == math.inf for value in action_log_likelihoods):
        raise ValueError("action log likelihoods must be finite or negative infinity")
    prior = normalized_log_weights(log_weights)
    predictive = _logsumexp(tuple(w + lp for w, lp in zip(prior, action_log_likelihoods)))
    if predictive == -math.inf:
        raise ValueError("all candidate models assign zero probability to the action")
    posterior = normalized_log_weights(tuple(w + lp for w, lp in zip(prior, action_log_likelihoods)))
    return predictive, posterior


def softmax_action_log_likelihoods(
    scores: Sequence[float],
    leaves: Sequence[float],
    gammas: Sequence[float],
    chosen_index: int,
    *,
    scale: float = 6.0,
) -> tuple[float, ...]:
    """Compute M640-style chosen-action log likelihood for each gamma."""
    if len(scores) == 0 or len(scores) != len(leaves):
        raise ValueError("scores and leaves must have equal nonzero length")
    if not 0 <= chosen_index < len(scores):
        raise IndexError("chosen action index is outside the legal-action vector")
    if not gammas or scale <= 0 or not math.isfinite(scale):
        raise ValueError("a nonempty gamma grid and positive finite scale are required")
    if any(not math.isfinite(x) for x in (*scores, *leaves, *gammas)):
        raise ValueError("scores, leaves, and gamma values must be finite")

    results = []
    for gamma in gammas:
        logits = tuple((score + gamma * leave) / scale for score, leave in zip(scores, leaves))
        normalizer = _logsumexp(logits)
        results.append(logits[chosen_index] - normalizer)
    return tuple(results)


def prequential_log_scores(
    turn_log_likelihoods: Sequence[Sequence[float]],
) -> tuple[tuple[float, ...], tuple[float, ...]]:
    """Return per-turn mixture scores and final normalized log weights.

    Each row contains the observed action's log likelihood under each model.
    To score multiple games independently, call this function separately per
    game so each game starts with the frozen prior.
    """
    if not turn_log_likelihoods:
        return (), ()
    model_count = len(turn_log_likelihoods[0])
    if model_count < 1 or any(len(row) != model_count for row in turn_log_likelihoods):
        raise ValueError("all turn rows must use the same nonempty model grid")
    weights = uniform_log_weights(model_count)
    scores = []
    for row in turn_log_likelihoods:
        predictive, weights = predict_then_update(weights, row)
        scores.append(predictive)
    return tuple(scores), weights


def score_prequential_actions(
    actions: Sequence[tuple[Sequence[float], Sequence[float], int]],
    gammas: Sequence[float],
    *,
    baseline_gamma: float = 1.25,
    scale: float = 6.0,
) -> tuple[PrequentialActionScore, ...]:
    """Score one game's `(scores, leaves, chosen_index)` rows online.

    Every action is scored with the weights that existed before observing it;
    those weights are updated only after the prequential score is recorded.
    Call once per game to reset the uniform prior at game boundaries.
    """
    if not actions:
        return ()
    if baseline_gamma not in gammas:
        raise ValueError("baseline gamma must be present in the fixed model grid")
    baseline_index = tuple(gammas).index(baseline_gamma)
    weights = uniform_log_weights(len(gammas))
    rows = []
    for scores, leaves, chosen_index in actions:
        likelihoods = softmax_action_log_likelihoods(
            scores, leaves, gammas, chosen_index, scale=scale
        )
        mixture_logp, weights = predict_then_update(weights, likelihoods)
        rows.append(PrequentialActionScore(
            mixture_log_probability=mixture_logp,
            baseline_log_probability=likelihoods[baseline_index],
            posterior_log_weights=weights,
        ))
    return tuple(rows)
