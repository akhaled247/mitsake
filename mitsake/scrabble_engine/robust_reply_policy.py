"""Pure decision rules for frozen opponent-model utility matrices."""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class RobustReplyDecision:
    action: str
    baseline_action: str
    worst_case_regret: Mapping[str, float]
    per_model_regret: Mapping[str, Mapping[str, float]]


def _validate(utilities: Mapping[str, Mapping[str, float]]) -> tuple[list[str], list[str]]:
    if not utilities:
        raise ValueError("at least one reply model is required")
    models = list(utilities)
    actions = list(next(iter(utilities.values())))
    if not actions:
        raise ValueError("at least one root action is required")
    expected = set(actions)
    for model, values in utilities.items():
        if set(values) != expected:
            raise ValueError(f"reply model {model!r} has different root action support")
        if any(not math.isfinite(float(value)) for value in values.values()):
            raise ValueError(f"reply model {model!r} contains a non-finite utility")
    return models, actions


def minimax_regret_action(
    utilities: Mapping[str, Mapping[str, float]],
    *,
    reference_model: str,
    tie_order: Sequence[str] | None = None,
) -> RobustReplyDecision:
    """Select the action minimizing maximum regret over reply models.

    ``utilities[model][action]`` must contain comparable expected utilities over
    the same root action support. Ties follow ``tie_order``; absent it, mapping
    insertion order is used. The baseline is the best action under one named
    reference model (normally the current max-score reply model).
    """
    models, actions = _validate(utilities)
    if reference_model not in utilities:
        raise ValueError(f"unknown reference model: {reference_model}")
    order = list(tie_order) if tie_order is not None else actions
    if len(order) != len(actions) or set(order) != set(actions):
        raise ValueError("tie_order must contain each root action exactly once")
    rank = {action: index for index, action in enumerate(order)}
    model_best = {model: max(utilities[model].values()) for model in models}
    regrets = {
        model: {action: model_best[model] - float(utilities[model][action]) for action in actions}
        for model in models
    }
    worst = {action: max(regrets[model][action] for model in models) for action in actions}
    selected = min(actions, key=lambda action: (worst[action], rank[action]))
    baseline = min(actions, key=lambda action: (-float(utilities[reference_model][action]), rank[action]))
    return RobustReplyDecision(selected, baseline, worst, regrets)
