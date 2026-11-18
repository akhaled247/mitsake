"""Small exact decision rules for finite opponent-model payoff tables.

This module is a research diagnostic. It is not wired into SearchAgent.
"""

from __future__ import annotations

import math
from collections.abc import Sequence


def score_root_actions(
    payoff_rows: Sequence[Sequence[float]],
    *,
    model_weights: Sequence[float],
    criterion: str,
) -> tuple[int, tuple[float, ...]]:
    """Return the first best row and per-row scores under a frozen model prior.

    ``posterior_predictive`` computes the prior-weighted expected payoff.
    ``worst_case`` computes the minimum payoff over supported models.
    Weights are normalized internally and zero-weight models remain in the
    support for ``worst_case`` only when their weight is positive.
    """
    if criterion not in {"posterior_predictive", "worst_case"}:
        raise ValueError("criterion must be posterior_predictive or worst_case")
    if not payoff_rows or not model_weights:
        raise ValueError("payoff rows and model weights must be nonempty")
    width = len(model_weights)
    if width == 0 or any(len(row) != width for row in payoff_rows):
        raise ValueError("payoff table must be rectangular and match model count")
    if any(not math.isfinite(float(value)) for row in payoff_rows for value in row):
        raise ValueError("payoffs must be finite")
    weights = tuple(float(weight) for weight in model_weights)
    if any(not math.isfinite(weight) or weight < 0.0 for weight in weights):
        raise ValueError("model weights must be finite and nonnegative")
    total = sum(weights)
    if total <= 0.0:
        raise ValueError("model weights must have positive mass")
    normalized = tuple(weight / total for weight in weights)
    if criterion == "posterior_predictive":
        scores = tuple(
            sum(float(value) * weight for value, weight in zip(row, normalized))
            for row in payoff_rows
        )
    else:
        supported = tuple(index for index, weight in enumerate(normalized) if weight > 0.0)
        scores = tuple(min(float(row[index]) for index in supported) for row in payoff_rows)
    best = max(range(len(scores)), key=scores.__getitem__)
    return best, scores


def score_root_actions_tv_robust(
    payoff_rows: Sequence[Sequence[float]],
    *,
    model_weights: Sequence[float],
    delta: float,
) -> tuple[int, tuple[float, ...]]:
    """Maximize each action's worst expected payoff in a TV ball around a prior.

    The uncertainty set contains distributions over the positive-prior model
    support whose total-variation distance from the normalized prior is at
    most ``delta``. For each action, probability mass is moved from the
    highest-payoff models to the lowest-payoff models, up to the TV radius.
    This is the exact finite-support inner minimization, not a sampled bound.
    """
    if not payoff_rows or not model_weights:
        raise ValueError("payoff rows and model weights must be nonempty")
    width = len(model_weights)
    if any(len(row) != width for row in payoff_rows):
        raise ValueError("payoff table must be rectangular and match model count")
    values = tuple(tuple(float(value) for value in row) for row in payoff_rows)
    if any(not math.isfinite(value) for row in values for value in row):
        raise ValueError("payoffs must be finite")
    raw_weights = tuple(float(weight) for weight in model_weights)
    if any(not math.isfinite(weight) or weight < 0.0 for weight in raw_weights):
        raise ValueError("model weights must be finite and nonnegative")
    total = sum(raw_weights)
    if total <= 0.0:
        raise ValueError("model weights must have positive mass")
    if not math.isfinite(delta) or not 0.0 <= delta <= 1.0:
        raise ValueError("delta must be finite and in [0, 1]")

    support = tuple(index for index, weight in enumerate(raw_weights) if weight > 0.0)
    prior_total = sum(raw_weights[index] for index in support)
    prior = tuple(raw_weights[index] / prior_total for index in support)
    scores: list[float] = []
    for row in values:
        utilities = tuple(row[index] for index in support)
        score = sum(weight * utility for weight, utility in zip(prior, utilities))
        remaining = delta
        donor_mass = list(prior)
        receiver_room = [1.0 - weight for weight in prior]
        donors = sorted(range(len(support)), key=lambda i: (-utilities[i], i))
        receivers = sorted(range(len(support)), key=lambda i: (utilities[i], i))
        donor_at = 0
        receiver_at = 0
        while remaining > 1e-15 and donor_at < len(donors) and receiver_at < len(receivers):
            donor = donors[donor_at]
            receiver = receivers[receiver_at]
            if utilities[donor] <= utilities[receiver]:
                break
            if donor_mass[donor] <= 1e-15:
                donor_at += 1
                continue
            if receiver_room[receiver] <= 1e-15:
                receiver_at += 1
                continue
            amount = min(remaining, donor_mass[donor], receiver_room[receiver])
            score -= amount * (utilities[donor] - utilities[receiver])
            remaining -= amount
            donor_mass[donor] -= amount
            receiver_room[receiver] -= amount
        scores.append(score)
    result = tuple(scores)
    best = max(range(len(result)), key=result.__getitem__)
    return best, result
