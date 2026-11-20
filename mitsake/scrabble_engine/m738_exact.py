"""Exact fixed-first-action counterpart to the M675 diagnostic oracle."""
from __future__ import annotations

from fractions import Fraction
from time import monotonic

from .agents import GreedyAgent
from .m675_exact_search import (
    SearchBudget, WeightedState, _apply_with_chance, _expected_terminal,
    _group_by_observation, _legal_actions, _search_key, root_observation_key,
    observation_consistent_value,
)
from .moves import Move


def observation_consistent_fixed_first_value(
    states: tuple[WeightedState, ...],
    *,
    root_player: int,
    root_action: Move,
    root_decisions: int = 2,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Value a fixed root move, optimizing later decisions under shared observations.

    This preserves M675's exact chance model, Greedy opponent, terminal utility,
    information-set grouping, and later root best responses. Only the first root
    action is constrained.
    """
    if not states or root_decisions < 1:
        raise ValueError("M738 fixed-action value needs states and at least one root decision")
    if sum((state.probability for state in states), Fraction()) != 1:
        raise ValueError("M738 hidden-world probabilities must sum to one")
    if any(state.game.turn != root_player for state in states):
        raise ValueError("M738 fixed action must start at the root player's turn")
    if any(state.game.over for state in states):
        raise ValueError("M738 fixed action cannot start from a terminal state")
    budget = budget or SearchBudget(started=monotonic())
    legal = _legal_actions(states[0].game)
    if root_action not in legal:
        raise ValueError("M738 fixed root action is not legal in the public root state")
    root_key = root_observation_key(states[0].game, root_player)
    if any(root_observation_key(state.game, root_player) != root_key for state in states[1:]):
        raise ValueError("M738 worlds do not share the same root observation")
    greedy = GreedyAgent()
    greedy_cache: dict = {}
    legal_cache: dict = {}

    def choose_greedy(game):
        key = _search_key(game)
        if key not in greedy_cache:
            greedy_cache[key] = greedy.choose(game.public_view(game.turn))
        return greedy_cache[key]

    def solve_group(group: tuple[WeightedState, ...], remaining: int) -> Fraction:
        if remaining <= 0 or all(item.game.over for item in group):
            return _expected_terminal(group, root_player)
        if len(group) != 1 and any(
            _observation_key(item, root_player) != _observation_key(group[0], root_player)
            for item in group[1:]
        ):
            return sum(
                (solve_group(part, remaining) for part in _group_by_observation(group, root_player)),
                Fraction(),
            )
        first = group[0].game
        if first.over:
            return _expected_terminal(group, root_player)
        if first.turn == root_player:
            actions = (root_action,) if remaining == root_decisions else _legal_actions(first, legal_cache)
            best: Fraction | None = None
            for action in actions:
                budget.visit()
                successors: list[WeightedState] = []
                for item in group:
                    for child, probability in _apply_with_chance(item.game, action):
                        successors.append(WeightedState(child, item.probability * probability))
                value = sum(
                    (solve_group(part, remaining - 1)
                     for part in _group_by_observation(tuple(successors), root_player)),
                    Fraction(),
                )
                if best is None or value > best:
                    best = value
            assert best is not None
            return best
        successors = []
        for item in group:
            budget.visit()
            response = choose_greedy(item.game)
            for child, probability in _apply_with_chance(item.game, response):
                successors.append(WeightedState(child, item.probability * probability))
        return sum(
            (solve_group(part, remaining)
             for part in _group_by_observation(tuple(successors), root_player)),
            Fraction(),
        )

    return solve_group(states, root_decisions)


def _observation_key(state: WeightedState, root_player: int) -> tuple:
    return root_observation_key(state.game, root_player)


def exact_root_regret(
    states: tuple[WeightedState, ...], *, root_player: int, champion_action: Move,
    root_decisions: int = 2, budget: SearchBudget | None = None,
) -> tuple[Fraction, Fraction, Fraction]:
    """Return (regret, best value, champion-first value) under one shared budget."""
    budget = budget or SearchBudget(started=monotonic())
    best = observation_consistent_value(
        states, root_player=root_player, root_decisions=root_decisions, budget=budget
    )
    fixed = observation_consistent_fixed_first_value(
        states, root_player=root_player, root_action=champion_action,
        root_decisions=root_decisions, budget=budget,
    )
    regret = best - fixed
    if regret < 0:
        raise AssertionError("M738 exact champion regret must be nonnegative")
    return regret, best, fixed
