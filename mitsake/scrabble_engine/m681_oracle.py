"""Independent physical-tile-index evaluator for M681 fixed root actions."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb

from .agents import GreedyAgent
from .endgame import _clone_for_search, _utility
from .m675_exact_search import SearchBudget, WeightedState, _legal_actions, _search_key, root_observation_key
from .moves import Move
from .tiles import RACK_SIZE, Tile


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def _worlds(template, root_player: int) -> tuple[WeightedState, ...]:
    view = template.public_view(root_player)
    physical = [token for token, count in sorted(view.unseen.items()) for _ in range(count)]
    denominator = comb(len(physical), view.opponent_rack_size)
    worlds = []
    for indices in combinations(range(len(physical)), view.opponent_rack_size):
        chosen = set(indices)
        rack = [physical[i] for i in indices]
        bag = [token for i, token in enumerate(physical) if i not in chosen]
        game = _clone_for_search(template)
        game.racks[1 - root_player] = [_tile(token) for token in rack]
        game.bag = [_tile(token) for token in bag]
        game.assert_tile_invariant()
        worlds.append(WeightedState(game, Fraction(1, denominator)))
    return tuple(worlds)


def _physical_apply(game, move: Move):
    draw = 0
    if move.kind == "play":
        draw = min(max(0, RACK_SIZE - len(game.racks[game.turn]) + len(move.placements)), len(game.bag))
    if not draw:
        child = _clone_for_search(game)
        child.apply(move)
        return ((child, Fraction(1)),)
    denominator = comb(len(game.bag), draw)
    children = []
    for indices in combinations(range(len(game.bag)), draw):
        selected = set(indices)
        drawn = [game.bag[i].token() for i in indices]
        remaining = [tile.token() for i, tile in enumerate(game.bag) if i not in selected]
        child = _clone_for_search(game)
        child.bag = [_tile(token) for token in remaining]
        child.bag.extend(_tile(token) for token in reversed(drawn))
        child.apply(move)
        children.append((child, Fraction(1, denominator)))
    return tuple(children)


def _advance(states, move_fn, budget):
    out = []
    for item in states:
        budget.visit()
        for child, probability in _physical_apply(item.game, move_fn(item.game)):
            out.append(WeightedState(child, item.probability * probability))
    return tuple(out)


def fixed_action_value(
    template,
    *,
    root_player: int,
    first_action: Move,
    second_policy: str,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Value one chosen root action through physical-index chance expansion."""
    if second_policy not in {"greedy", "optimal-information"}:
        raise ValueError("unknown second policy")
    budget = budget or SearchBudget()
    worlds = _worlds(template, root_player)
    after_first = _advance(worlds, lambda _game: first_action, budget)
    greedy = GreedyAgent()
    cache: dict = {}

    def greedy_move(game):
        key = _search_key(game)
        if key not in cache:
            cache[key] = greedy.choose(game.public_view(game.turn))
        return cache[key]

    active = tuple(item for item in after_first if not item.game.over)
    after_opp = _advance(active, greedy_move, budget)
    terminal = tuple(item for item in after_first if item.game.over)
    terminal += tuple(item for item in after_opp if item.game.over)
    value = sum(
        (item.probability * _utility(item.game, root_player) for item in terminal),
        Fraction(),
    )
    active = tuple(item for item in after_opp if not item.game.over)
    if second_policy == "greedy":
        final = _advance(active, greedy_move, budget)
        value += sum(
            (item.probability * _utility(item.game, root_player) for item in final),
            Fraction(),
        )
    else:
        groups: dict[tuple, list[WeightedState]] = {}
        for item in active:
            groups.setdefault(root_observation_key(item.game, root_player), []).append(item)
        for group in groups.values():
            group_best = None
            for action in _legal_actions(group[0].game):
                budget.visit()
                action_value = sum(
                    (
                        item.probability * chance * _utility(child, root_player)
                        for item in group
                        for child, chance in _physical_apply(item.game, action)
                    ),
                    Fraction(),
                )
                if group_best is None or action_value > group_best:
                    group_best = action_value
            if group_best is None:
                raise AssertionError("empty second-action set")
            value += group_best
    return value
