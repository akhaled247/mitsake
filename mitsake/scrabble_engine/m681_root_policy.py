"""M681 exact public-information root policy diagnostic.

This module is intentionally isolated from production agent selection.
"""
from __future__ import annotations

from fractions import Fraction
from time import monotonic

from .agents import GreedyAgent
from .endgame import _utility
from .evaluate import equity
from .m675_exact_search import (
    SearchBudget,
    WeightedState,
    _apply_with_chance,
    _legal_actions,
    _search_key,
    observation_consistent_value,
)
from .moves import Move, generate_plays, pass_move, tie_key


def static_equity_action(game) -> Move:
    """Select the frozen equity baseline's legal root action."""
    plays = generate_plays(game.board, game.racks[game.turn], game.lexicon)
    if not plays:
        return pass_move()
    return max(
        plays,
        key=lambda move: (
            equity(game.board, game.racks[game.turn], move, lexicon_name=game.lexicon.name),
            move.score,
            tie_key(move),
        ),
    )


def _advance(states: tuple[WeightedState, ...], move_for_state, budget: SearchBudget):
    result: list[WeightedState] = []
    for item in states:
        budget.visit()
        move = move_for_state(item.game)
        for child, chance in _apply_with_chance(item.game, move):
            result.append(WeightedState(child, item.probability * chance))
    return tuple(result)


def baseline_value(
    states: tuple[WeightedState, ...], *, root_player: int, budget: SearchBudget | None = None
) -> tuple[Move, Fraction]:
    """Equity root move then frozen GreedyAgent for both later decisions."""
    budget = budget or SearchBudget(started=monotonic())
    root = states[0].game
    first = static_equity_action(root)
    after_root = _advance(states, lambda _game: first, budget)
    greedy = GreedyAgent()
    cache: dict[tuple, Move] = {}

    def greedy_move(game):
        key = _search_key(game)
        if key not in cache:
            cache[key] = greedy.choose(game.public_view(game.turn))
        return cache[key]

    after_opponent = _advance(
        tuple(item for item in after_root if not item.game.over),
        greedy_move,
        budget,
    )
    terminal = tuple(item for item in after_root if item.game.over)
    terminal += tuple(item for item in after_opponent if item.game.over)
    after_second = _advance(
        tuple(item for item in after_opponent if not item.game.over),
        greedy_move,
        budget,
    )
    value = sum(
        (item.probability * _utility(item.game, root_player) for item in terminal + after_second),
        Fraction(),
    )
    return first, value


def public_information_value(
    states: tuple[WeightedState, ...], *, root_player: int, budget: SearchBudget | None = None
) -> tuple[Move, Fraction]:
    """Optimize a shared first action and observation-consistent second action."""
    budget = budget or SearchBudget(started=monotonic())
    first_state = states[0].game
    best_move: Move | None = None
    best_value: Fraction | None = None
    for action in _legal_actions(first_state):
        budget.visit()
        successors: list[WeightedState] = []
        for item in states:
            for child, chance in _apply_with_chance(item.game, action):
                successors.append(WeightedState(child, item.probability * chance))
        value = observation_consistent_value(
            tuple(successors), root_player=root_player, root_decisions=1, budget=budget
        )
        if best_value is None or value > best_value:
            best_move, best_value = action, value
    if best_move is None or best_value is None:
        raise AssertionError("root action set is empty")
    return best_move, best_value


def public_complexity(states: tuple[WeightedState, ...]) -> tuple[int, int, int]:
    """Frozen cohort descriptor: hidden worlds times legal root plays."""
    game = states[0].game
    play_count = len(generate_plays(game.board, game.racks[game.turn], game.lexicon))
    worlds = len(states)
    return worlds * play_count, worlds, play_count
