"""Exact finite-model information scoring for active opponent-style contexts."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence


def _probabilities(values: Sequence[float], *, label: str) -> tuple[float, ...]:
    if isinstance(values, (str, bytes)) or not values:
        raise ValueError(f"{label} must be a nonempty probability sequence")
    result = tuple(float(value) for value in values)
    if any(not math.isfinite(value) or value < 0.0 for value in result):
        raise ValueError(f"{label} must contain finite nonnegative values")
    if not math.isclose(sum(result), 1.0, rel_tol=0.0, abs_tol=1e-10):
        raise ValueError(f"{label} must sum to one")
    return result


def _model(
    style_prior: Sequence[float],
    rack_prior: Sequence[float],
    likelihoods: Sequence[Sequence[Sequence[float]]],
) -> tuple[tuple[float, ...], tuple[float, ...], tuple[tuple[tuple[float, ...], ...], ...]]:
    styles = _probabilities(style_prior, label="style prior")
    racks = _probabilities(rack_prior, label="rack prior")
    if len(likelihoods) != len(styles) or not likelihoods:
        raise ValueError("likelihood style dimension must match style prior")
    normalized = []
    action_count = None
    for style_rows in likelihoods:
        if len(style_rows) != len(racks):
            raise ValueError("likelihood rack dimension must match rack prior")
        rows = []
        for row in style_rows:
            probabilities = _probabilities(row, label="action likelihood")
            if action_count is None:
                action_count = len(probabilities)
            elif len(probabilities) != action_count:
                raise ValueError("action likelihood rows must have equal length")
            rows.append(probabilities)
        normalized.append(tuple(rows))
    return styles, racks, tuple(normalized)


def mutual_information_style_action(
    style_prior: Sequence[float],
    rack_prior: Sequence[float],
    likelihoods: Sequence[Sequence[Sequence[float]]],
) -> float:
    """Compute I(style; action | context), marginalizing the hidden rack."""
    styles, racks, model = _model(style_prior, rack_prior, likelihoods)
    joint = []
    action_marginal = [0.0] * len(model[0][0])
    for style_index, style_probability in enumerate(styles):
        action_probs = [
            style_probability
            * sum(racks[r] * model[style_index][r][a] for r in range(len(racks)))
            for a in range(len(action_marginal))
        ]
        joint.append(action_probs)
        for action, probability in enumerate(action_probs):
            action_marginal[action] += probability
    information = 0.0
    for style, row in enumerate(joint):
        for action, mass in enumerate(row):
            if mass > 0.0 and action_marginal[action] > 0.0:
                information += mass * math.log(
                    mass / (styles[style] * action_marginal[action])
                )
    return information


def posterior_style_after_action(
    style_prior: Sequence[float],
    rack_prior: Sequence[float],
    likelihoods: Sequence[Sequence[Sequence[float]]],
    observed_action: int,
) -> tuple[float, ...]:
    """Return p(style | observed action, public context), summing over racks."""
    styles, racks, model = _model(style_prior, rack_prior, likelihoods)
    if type(observed_action) is not int or not 0 <= observed_action < len(model[0][0]):
        raise ValueError("observed action index is out of range")
    masses = tuple(
        styles[s] * sum(racks[r] * model[s][r][observed_action] for r in range(len(racks)))
        for s in range(len(styles))
    )
    evidence = sum(masses)
    if evidence <= 0.0:
        raise ValueError("observed action has zero model probability")
    return tuple(mass / evidence for mass in masses)


def expected_style_log_loss(
    style_prior: Sequence[float],
    rack_prior: Sequence[float],
    generator_likelihoods: Sequence[Sequence[Sequence[float]]],
    inference_likelihoods: Sequence[Sequence[Sequence[float]]],
) -> float:
    """Exhaustively score inferred style posteriors under a finite generator."""
    styles, racks, generator = _model(style_prior, rack_prior, generator_likelihoods)
    inferred_styles, inferred_racks, inference = _model(
        style_prior, rack_prior, inference_likelihoods
    )
    if styles != inferred_styles or racks != inferred_racks:
        raise ValueError("generator and inference priors must match")
    loss = 0.0
    for s, style_probability in enumerate(styles):
        for r, rack_probability in enumerate(racks):
            for action, action_probability in enumerate(generator[s][r]):
                mass = style_probability * rack_probability * action_probability
                if mass == 0.0:
                    continue
                posterior = posterior_style_after_action(
                    styles, racks, inference, action
                )
                if posterior[s] <= 0.0:
                    return math.inf
                loss -= mass * math.log(posterior[s])
    return loss


def rank_contexts(
    contexts: Mapping[str, tuple[Sequence[float], Sequence[float], Sequence[Sequence[Sequence[float]]]]]
) -> tuple[tuple[str, float], ...]:
    """Rank named public contexts by exact style/action information, then ID."""
    if not contexts or any(not isinstance(key, str) or not key for key in contexts):
        raise ValueError("contexts must have nonempty string identifiers")
    scores = [
        (key, mutual_information_style_action(*model)) for key, model in contexts.items()
    ]
    return tuple(sorted(scores, key=lambda item: (-item[1], item[0])))
