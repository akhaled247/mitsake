"""Exact two-root-decision value references for M683's frozen horizon."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial

from .agents import GreedyAgent
from .endgame import _clone_for_search
from .m675_exact_search import (
    SearchBudget,
    WeightedState,
    _apply_with_chance,
    clairvoyant_value,
    observation_consistent_value,
)
from .m675_information_set import enumerate_hidden_worlds
from .moves import Move
from .tiles import Tile


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def _complete_after_first_move(template, root_player: int, first_action: Move,
                               *, budget: SearchBudget, physical: bool) -> tuple[WeightedState, ...]:
    """Enumerate states after root action and one Greedy reply by two weight paths."""
    view = template.public_view(root_player)
    greedy = GreedyAgent()
    states: list[WeightedState] = []

    if physical:
        unseen = [
            token
            for token, count in sorted(view.unseen.items())
            for _ in range(int(count))
        ]
        rack_size = view.opponent_rack_size
        bag_size = view.bag_count
        if len(unseen) != rack_size + bag_size:
            raise ValueError("public unseen count does not match rack plus bag")
        denominator = comb(len(unseen), rack_size) * factorial(bag_size)
        branch_probability = Fraction(1, denominator)
        for rack_indices in combinations(range(len(unseen)), rack_size):
            selected = set(rack_indices)
            opponent_tokens = [unseen[index] for index in rack_indices]
            bag_indices = [index for index in range(len(unseen)) if index not in selected]
            for ordered_bag_indices in permutations(bag_indices):
                budget.visit()
                game = _clone_for_search(template)
                game.racks[1 - root_player] = [_tile(token) for token in opponent_tokens]
                ordered_bag = [unseen[index] for index in ordered_bag_indices]
                game.bag = [_tile(token) for token in reversed(ordered_bag)]
                game.assert_tile_invariant()
                game.apply(first_action)
                if not game.over:
                    reply = greedy.choose(game.public_view(game.turn))
                    game.apply(reply)
                states.append(WeightedState(game, branch_probability))
    else:
        partitions = enumerate_hidden_worlds(
            Counter({str(k): int(v) for k, v in view.unseen.items() if v}),
            opponent_rack_size=view.opponent_rack_size,
            bag_count=view.bag_count,
        )
        for world in partitions:
            game = _clone_for_search(template)
            game.racks[1 - root_player] = [_tile(token) for token in world.opponent_rack]
            game.bag = [_tile(token) for token in world.bag]
            game.assert_tile_invariant()
            for child, move_probability in _apply_with_chance(game, first_action):
                if child.over:
                    states.append(WeightedState(child, world.probability * move_probability))
                    continue
                budget.visit()
                reply = greedy.choose(child.public_view(child.turn))
                for grandchild, reply_probability in _apply_with_chance(child, reply):
                    states.append(WeightedState(
                        grandchild,
                        world.probability * move_probability * reply_probability,
                    ))

    total = sum((state.probability for state in states), Fraction())
    if total != 1:
        raise AssertionError(f"M683 hidden transition probability mass is {total}, not one")
    return tuple(states)


def physical_index_root_value(template, *, root_player: int, first_action: Move,
                              budget: SearchBudget | None = None) -> Fraction:
    """Exact physical-index value; second root action respects public observations."""
    budget = budget or SearchBudget()
    states = _complete_after_first_move(
        template, root_player, first_action, budget=budget, physical=True
    )
    return observation_consistent_value(
        states, root_player=root_player, root_decisions=1, budget=budget
    )


def multiset_root_value(template, *, root_player: int, first_action: Move,
                        budget: SearchBudget | None = None) -> Fraction:
    """Independent multiset-partition prior and exact chance transition reference."""
    budget = budget or SearchBudget()
    states = _complete_after_first_move(
        template, root_player, first_action, budget=budget, physical=False
    )
    return observation_consistent_value(
        states, root_player=root_player, root_decisions=1, budget=budget
    )


def physical_index_clairvoyant_root_value(
    template, *, root_player: int, first_action: Move,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Upper bound that lets root condition its second action on hidden world."""
    budget = budget or SearchBudget()
    states = _complete_after_first_move(
        template, root_player, first_action, budget=budget, physical=True
    )
    return clairvoyant_value(
        states, root_player=root_player, root_decisions=1, budget=budget
    )
