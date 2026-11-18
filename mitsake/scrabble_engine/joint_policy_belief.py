"""M697 finite joint belief over a hidden rack and opponent policy type.

Research-only primitives. No production agent imports this module. Rack and
style dependence is retained through the action update before either marginal
is computed.
"""
from __future__ import annotations

import math
from collections.abc import Sequence


def _logsumexp(values: Sequence[float]) -> float:
    if not values:
        raise ValueError("log-weight support must be nonempty")
    maximum = max(values)
    if maximum == -math.inf:
        return -math.inf
    if not math.isfinite(maximum):
        raise ValueError("log weights must be finite or negative infinity")
    return maximum + math.log(sum(math.exp(value - maximum) for value in values))


def _normalized(log_weights: Sequence[float]) -> tuple[float, ...]:
    values = tuple(float(value) for value in log_weights)
    if (not values or any(math.isnan(value) or value == math.inf for value in values)):
        raise ValueError("log weights must be nonempty and cannot contain NaN or +infinity")
    normalizer = _logsumexp(values)
    if normalizer == -math.inf:
        raise ValueError("posterior has zero total support")
    return tuple(value - normalizer for value in values)


def update_joint_log_posterior(
    rack_log_prior: Sequence[float],
    style_log_prior: Sequence[float],
    action_log_likelihoods: Sequence[Sequence[float]],
) -> tuple[tuple[tuple[float, ...], ...], float]:
    """Update `P(rack, style)` with one observed action.

    `rack_log_prior` and `style_log_prior` are separately normalized log
    marginals, so the prior assumes rack and style are independent before this
    observation. `action_log_likelihoods[r][z]` is `log P(action|rack_r,style_z)`.
    Returns the normalized joint log posterior and log evidence.
    """
    racks = tuple(float(value) for value in rack_log_prior)
    styles = tuple(float(value) for value in style_log_prior)
    matrix = tuple(tuple(float(value) for value in row) for row in action_log_likelihoods)
    if not racks or not styles or len(matrix) != len(racks):
        raise ValueError("rack, style, and likelihood supports must be nonempty and aligned")
    if any(len(row) != len(styles) for row in matrix):
        raise ValueError("action likelihood matrix must have one column per style")
    rack_prior = _normalized(racks)
    style_prior = _normalized(styles)
    if any(math.isnan(value) or value == math.inf or value > 1e-12
           for row in matrix for value in row):
        raise ValueError("action log likelihoods must be <= 0, finite, or negative infinity")
    joint = tuple(
        tuple(rack_prior[i] + style_prior[j] + matrix[i][j] for j in range(len(styles)))
        for i in range(len(racks))
    )
    evidence = _logsumexp(tuple(value for row in joint for value in row))
    if evidence == -math.inf:
        raise ValueError("observed action has zero likelihood under all rack/style pairs")
    posterior = tuple(tuple(value - evidence for value in row) for row in joint)
    return posterior, evidence


def marginal_log_weights(joint_log_posterior: Sequence[Sequence[float]]) -> tuple[
    tuple[float, ...], tuple[float, ...]
]:
    """Return normalized rack and style marginals from a joint log posterior."""
    rows = tuple(tuple(float(value) for value in row) for row in joint_log_posterior)
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("joint posterior must be a nonempty rectangular matrix")
    if any(math.isnan(value) or value == math.inf for row in rows for value in row):
        raise ValueError("joint log posterior cannot contain NaN or +infinity")
    rack = _normalized(tuple(_logsumexp(row) for row in rows))
    style = _normalized(tuple(
        _logsumexp(tuple(rows[i][j] for i in range(len(rows))))
        for j in range(len(rows[0]))
    ))
    return rack, style
