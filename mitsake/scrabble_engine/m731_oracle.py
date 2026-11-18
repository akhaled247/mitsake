"""Independent physical-index oracle for M731's fixed-root information value."""
from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb

from .agents import GreedyAgent
from .endgame import _clone_for_search, _utility
from .game import Game
from .m675_exact_search import SearchBudget
from .moves import Move, generate_plays, pass_move
from .tiles import RACK_SIZE, Tile


def _tile(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    return Tile(token.upper(), token.islower())


def _observation(game: Game, actor: int) -> tuple:
    return (
        tuple(tuple(None if cell is None else cell.token() for cell in row)
              for row in game.board.grid),
        tuple(game.scores), actor,
        tuple(sorted(tile.token() for tile in game.racks[actor])),
        len(game.bag), game.consecutive_zeros,
        tuple((int(row["player"]), str(row["notation"]), int(row["score"]),
               tuple(map(int, row["scores"]))) for row in game.history),
        game.over, game.end_reason,
    )


def _worlds(template: Game, root_player: int, budget: SearchBudget):
    unseen = template.public_view(root_player).unseen
    physical = [token for token, count in sorted(unseen.items()) for _ in range(int(count))]
    rack_size = len(template.racks[1 - root_player])
    if len(physical) != rack_size + len(template.bag):
        raise ValueError("M731 public unseen tile conservation failed")
    denominator = comb(len(physical), rack_size)
    worlds = []
    for chosen_indices in combinations(range(len(physical)), rack_size):
        budget.visit()
        chosen = set(chosen_indices)
        rack = [physical[i] for i in chosen_indices]
        bag = [physical[i] for i in range(len(physical)) if i not in chosen]
        state = _clone_for_search(template)
        state.racks[1 - root_player] = [_tile(token) for token in rack]
        state.bag = [_tile(token) for token in bag]
        state.assert_tile_invariant()
        worlds.append((state, Fraction(1, denominator)))
    if sum((weight for _, weight in worlds), Fraction()) != 1:
        raise AssertionError("physical-index world weights do not sum to one")
    return tuple(worlds)


def _advance(state: Game, move: Move, probability: Fraction, budget: SearchBudget):
    if move.kind == "play":
        remaining = len(state.racks[state.turn]) - len(move.placements)
        draw_count = min(max(0, RACK_SIZE - remaining), len(state.bag))
    else:
        draw_count = 0
    if draw_count == 0:
        child = _clone_for_search(state)
        child.apply(move)
        return ((child, probability),)
    denominator = comb(len(state.bag), draw_count)
    branches = []
    for indices in combinations(range(len(state.bag)), draw_count):
        budget.visit()
        chosen = set(indices)
        drawn = [state.bag[i].token() for i in indices]
        remaining_bag = [state.bag[i].token() for i in range(len(state.bag)) if i not in chosen]
        child = _clone_for_search(state)
        child.bag = [_tile(token) for token in remaining_bag]
        child.bag.extend(_tile(token) for token in reversed(drawn))
        child.apply(move)
        branches.append((child, probability * Fraction(1, denominator)))
    return tuple(branches)


def _public_actions(game: Game) -> tuple[Move, ...]:
    return tuple(generate_plays(game.board, game.racks[game.turn], game.lexicon) + [pass_move()])


def _fixed_action_value_worlds(worlds, *, root_player: int, action: Move,
                               budget: SearchBudget) -> Fraction:
    if not worlds or worlds[0][0].turn != root_player or worlds[0][0].over:
        raise ValueError("M731 fixed action requires an active root decision")
    root_actions = _public_actions(worlds[0][0])
    if action not in root_actions:
        raise ValueError("M731 root action is illegal")
    after_root = []
    for state, weight in worlds:
        budget.visit()
        after_root.extend(_advance(state, action, weight, budget))

    greedy = GreedyAgent()
    after_opponent = []
    for state, weight in after_root:
        if state.over:
            after_opponent.append((state, weight))
            continue
        budget.visit()
        response = greedy.choose(state.public_view(state.turn))
        after_opponent.extend(_advance(state, response, weight, budget))

    groups: dict[tuple, list[tuple[Game, Fraction]]] = defaultdict(list)
    for state, weight in after_opponent:
        groups[_observation(state, root_player)].append((state, weight))

    total = Fraction()
    for group in groups.values():
        first = group[0][0]
        if first.over:
            total += sum((weight * _utility(state, root_player) for state, weight in group), Fraction())
            continue
        best: Fraction | None = None
        final_actions = _public_actions(first)
        for final_action in final_actions:
            budget.visit()
            value = Fraction()
            for state, weight in group:
                if _observation(state, root_player) != _observation(first, root_player):
                    raise AssertionError("observation group has inconsistent legal actions")
                for child, branch_weight in _advance(state, final_action, weight, budget):
                    value += branch_weight * _utility(child, root_player)
            if best is None or value > best:
                best = value
        if best is None:
            raise AssertionError("M731 observation group has no root action")
        total += best
    return total


def fixed_action_value(template: Game, *, root_player: int, action: Move,
                       budget: SearchBudget | None = None) -> Fraction:
    """Score one public root action, then choose one action per observed root information set."""
    budget = budget or SearchBudget(max_expansions=250_000, max_seconds=60.0,
                                    max_rss_bytes=2 * 1024**3)
    if template.turn != root_player or template.over:
        raise ValueError("M731 fixed action requires an active root decision")
    return _fixed_action_value_worlds(
        _worlds(template, root_player, budget), root_player=root_player,
        action=action, budget=budget,
    )


def exact_root_action_values(template: Game, *, root_player: int,
                             budget: SearchBudget | None = None):
    budget = budget or SearchBudget(max_expansions=250_000, max_seconds=60.0,
                                    max_rss_bytes=2 * 1024**3)
    if template.turn != root_player or template.over:
        raise ValueError("M731 root values require an active root decision")
    worlds = _worlds(template, root_player, budget)
    return tuple((action, _fixed_action_value_worlds(
        worlds, root_player=root_player, action=action, budget=budget
    )) for action in _public_actions(template))
