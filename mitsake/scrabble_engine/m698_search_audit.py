"""Exact fixed-root-action values for the M698 search audit.

This module is research-only. It evaluates a public root action over the exact
physical hidden-world prior, then lets the root use one observation-consistent
action at its next decision against the frozen Greedy response model.
"""
from __future__ import annotations

from fractions import Fraction

from .m675_exact_search import (
    SearchBudget,
    WeightedState,
    _apply_with_chance,
    _group_by_observation,
    _legal_actions,
    observation_consistent_value,
    root_observation_key,
    worlds_from_public_state,
)
from .moves import Move


def fixed_action_value(
    states: tuple[WeightedState, ...],
    *,
    root_player: int,
    action: Move,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Evaluate one shared root action, followed by one optimal root decision.

    The initial states must describe one public information set. Applying the
    same action to every hidden world prevents root strategy fusion. Chance
    outcomes are expanded without replacement; subsequent indistinguishable
    states are grouped by their public observation before optimizing the next
    root action.
    """
    if not states:
        raise ValueError("at least one hidden state is required")
    keys = {root_observation_key(item.game, root_player) for item in states}
    if len(keys) != 1:
        raise ValueError("root states do not share one public observation")
    if sum((item.probability for item in states), Fraction()) != 1:
        raise ValueError("root state probabilities must sum to one")

    reference = states[0].game
    if reference.turn != root_player or reference.over:
        raise ValueError("root action must be evaluated at an active root turn")
    legal = _legal_actions(reference)
    if action not in legal:
        raise ValueError("root action is not legal in the public root state")
    # Legal support is public at the root, but check every hidden state so a
    # malformed cohort cannot silently enter the exact value calculation.
    for item in states[1:]:
        if action not in _legal_actions(item.game):
            raise ValueError("root action is not legal in every hidden world")

    budget = budget or SearchBudget()
    successors: list[WeightedState] = []
    for item in states:
        budget.visit()
        for child, chance_probability in _apply_with_chance(item.game, action):
            successors.append(
                WeightedState(child, item.probability * chance_probability)
            )
    after_action = tuple(successors)
    if sum((item.probability for item in after_action), Fraction()) != 1:
        raise AssertionError("root action and chance expansion changed total mass")

    # One remaining root decision includes the intervening Greedy turn and
    # groups worlds by the observations available when the root acts again.
    return observation_consistent_value(
        after_action,
        root_player=root_player,
        root_decisions=1,
        budget=budget,
    )


def action_values_from_public_root(
    template,
    *,
    root_player: int,
    budget: SearchBudget | None = None,
) -> tuple[tuple[Move, Fraction], ...]:
    """Return exact values for every legal action using a public root template."""
    worlds = worlds_from_public_state(template, root_player=root_player)
    if not worlds:
        raise ValueError("public root has no physical hidden worlds")
    actions = _legal_actions(worlds[0].game)
    values = []
    for action in actions:
        values.append(
            (
                action,
                fixed_action_value(
                    worlds,
                    root_player=root_player,
                    action=action,
                    budget=budget,
                ),
            )
        )
    return tuple(values)
