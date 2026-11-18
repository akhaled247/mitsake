"""Disjoint exhaustive verifier for tiny M675 two-root-decision trees.

Unlike the primary solver, this reference enumerates physical tile-index
subsets and explicitly expands the two root plies instead of recursively
propagating a belief-state dynamic program.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb

from .agents import GreedyAgent
from .endgame import _clone_for_search, _utility
from .game import Game
from .m675_exact_search import SearchBudget, WeightedState, _legal_actions, _search_key, root_observation_key
from .moves import Move
from .tiles import RACK_SIZE, Tile


def _tile(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    if token.islower():
        return Tile(token.upper(), True)
    return Tile(token, False)


def _physical_worlds(template: Game, root_player: int) -> tuple[WeightedState, ...]:
    view = template.public_view(root_player)
    unseen = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    rack_size = view.opponent_rack_size
    denominator = comb(len(unseen), rack_size)
    result = []
    for chosen_indices in combinations(range(len(unseen)), rack_size):
        chosen = set(chosen_indices)
        rack_tokens = [token for index, token in enumerate(unseen) if index in chosen]
        bag_tokens = [token for index, token in enumerate(unseen) if index not in chosen]
        state = _clone_for_search(template)
        state.racks[1 - root_player] = [_tile(token) for token in rack_tokens]
        state.bag = [_tile(token) for token in bag_tokens]
        state.assert_tile_invariant()
        result.append(WeightedState(state, Fraction(1, denominator)))
    return tuple(result)


def _apply_physical_chance(state: Game, move: Move) -> tuple[tuple[Game, Fraction], ...]:
    if move.kind != "play":
        child = _clone_for_search(state)
        child.apply(move)
        return ((child, Fraction(1)),)
    left = len(state.racks[state.turn]) - len(move.placements)
    draw_count = min(max(0, RACK_SIZE - left), len(state.bag))
    if not draw_count:
        child = _clone_for_search(state)
        child.apply(move)
        return ((child, Fraction(1)),)
    denominator = comb(len(state.bag), draw_count)
    branches = []
    for indices in combinations(range(len(state.bag)), draw_count):
        selected = set(indices)
        drawn = [state.bag[i].token() for i in indices]
        remaining = [tile.token() for i, tile in enumerate(state.bag) if i not in selected]
        child = _clone_for_search(state)
        child.bag = [_tile(token) for token in remaining]
        child.bag.extend(_tile(token) for token in reversed(drawn))
        child.apply(move)
        branches.append((child, Fraction(1, denominator)))
    return tuple(branches)


def _advance_root_move(
    states: tuple[WeightedState, ...], move: Move, budget: SearchBudget
) -> tuple[WeightedState, ...]:
    result = []
    for item in states:
        budget.visit()
        for child, p in _apply_physical_chance(item.game, move):
            result.append(WeightedState(child, item.probability * p))
    return tuple(result)


def _advance_opponent(
    states: tuple[WeightedState, ...], root_player: int, budget: SearchBudget,
    response_cache: dict | None = None,
) -> tuple[WeightedState, ...]:
    greedy = GreedyAgent()
    result = []
    for item in states:
        if item.game.over:
            result.append(item)
            continue
        budget.visit()
        cache_key = _search_key(item.game)
        if response_cache is not None and cache_key in response_cache:
            response = response_cache[cache_key]
        else:
            response = greedy.choose(item.game.public_view(item.game.turn))
            if response_cache is not None:
                response_cache[cache_key] = response
        for child, p in _apply_physical_chance(item.game, response):
            result.append(WeightedState(child, item.probability * p))
    return tuple(result)


def _finish_second_root_move(
    group: tuple[WeightedState, ...], root_player: int, budget: SearchBudget,
    legal_cache: dict | None = None,
) -> Fraction:
    if group[0].game.over:
        return sum((x.probability * _utility(x.game, root_player) for x in group), Fraction())
    best = None
    for action in _legal_actions(group[0].game, legal_cache):
        value = Fraction()
        for item in group:
            budget.visit()
            for child, p in _apply_physical_chance(item.game, action):
                value += item.probability * p * _utility(child, root_player)
        if best is None or value > best:
            best = value
    if best is None:
        raise AssertionError("root has no legal action in oracle")
    return best


def observation_consistent_oracle(
    template: Game, *, root_player: int, budget: SearchBudget | None = None
) -> Fraction:
    """Exhaustively enumerate initial physical worlds and explicit two-ply policy."""
    budget = budget or SearchBudget()
    states = _physical_worlds(template, root_player)
    legal_cache: dict = {}
    response_cache: dict = {}
    first_actions = _legal_actions(states[0].game, legal_cache)
    best = None
    for first in first_actions:
        budget.visit()
        after_root = _advance_root_move(states, first, budget)
        after_opponent = _advance_opponent(after_root, root_player, budget, response_cache)
        groups: dict[tuple, list[WeightedState]] = {}
        for item in after_opponent:
            groups.setdefault(root_observation_key(item.game, root_player), []).append(item)
        value = sum(
            (
                _finish_second_root_move(tuple(group), root_player, budget, legal_cache)
                for group in groups.values()
            ),
            Fraction(),
        )
        if best is None or value > best:
            best = value
    if best is None:
        raise AssertionError("root has no first action in oracle")
    return best


def _clairvoyant_one_world(
    item: WeightedState, root_player: int, budget: SearchBudget,
    legal_cache: dict, response_cache: dict,
) -> Fraction:
    first_best = None
    for first in _legal_actions(item.game, legal_cache):
        budget.visit()
        after_root = _advance_root_move((item,), first, budget)
        after_opponent = _advance_opponent(after_root, root_player, budget, response_cache)
        total = Fraction()
        for branch in after_opponent:
            if branch.game.over:
                total += branch.probability * _utility(branch.game, root_player)
            else:
                total += _finish_second_root_move((branch,), root_player, budget, legal_cache)
        if first_best is None or total > first_best:
            first_best = total
    if first_best is None:
        raise AssertionError("root has no clairvoyant action")
    return first_best


def clairvoyant_oracle(
    template: Game, *, root_player: int, budget: SearchBudget | None = None
) -> Fraction:
    budget = budget or SearchBudget()
    worlds = _physical_worlds(template, root_player)
    legal_cache: dict = {}
    response_cache: dict = {}
    return sum(
        (
            item.probability
            * _clairvoyant_one_world(WeightedState(item.game, Fraction(1)), root_player, budget, legal_cache, response_cache)
            for item in worlds
        ),
        Fraction(),
    )
