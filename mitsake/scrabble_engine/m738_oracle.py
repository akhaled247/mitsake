"""M738 fixed-action exact verifier using physical tile-index enumeration."""
from __future__ import annotations

from fractions import Fraction

from .game import Game
from .m675_exact_search import SearchBudget, _legal_actions, root_observation_key
from .m675_oracle import (
    _advance_opponent, _advance_root_move, _finish_second_root_move, _physical_worlds,
)
from .moves import Move


def fixed_first_action_physical_oracle(
    template: Game, *, root_player: int, root_action: Move,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Explicitly enumerate physical rack subsets and fix only the first root move."""
    budget = budget or SearchBudget()
    worlds = _physical_worlds(template, root_player)
    if not worlds or any(state.game.turn != root_player or state.game.over for state in worlds):
        raise ValueError("M738 oracle requires a nonterminal root-player state")
    if root_action not in _legal_actions(worlds[0].game):
        raise ValueError("M738 oracle fixed action is illegal")
    after_root = _advance_root_move(worlds, root_action, budget)
    after_opponent = _advance_opponent(after_root, root_player, budget, {})
    groups: dict[tuple, list] = {}
    for item in after_opponent:
        groups.setdefault(root_observation_key(item.game, root_player), []).append(item)
    return sum(
        (_finish_second_root_move(tuple(group), root_player, budget, {})
         for group in groups.values()),
        Fraction(),
    )
