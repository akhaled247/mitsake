"""Independent physical-index one-response value oracle for M682."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial

from .agents import GreedyAgent
from .endgame import _clone_for_search, _utility
from .m675_exact_search import SearchBudget
from .moves import Move
from .tiles import Tile


def _tile(token: str) -> Tile:
    return Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())


def physical_index_value(
    template,
    *,
    root_player: int,
    action: Move,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Enumerate physical rack subsets and bag orders, then apply one reply."""
    rewards = physical_index_rewards(
        template, root_player=root_player, action=action, budget=budget
    )
    return Fraction(sum(rewards), len(rewards))


def physical_index_rewards(
    template,
    *,
    root_player: int,
    action: Move,
    budget: SearchBudget | None = None,
) -> tuple[int, ...]:
    """Return each equiprobable reward centered on the starting score spread."""
    budget = budget or SearchBudget()
    view = template.public_view(root_player)
    initial_spread = view.scores[root_player] - view.scores[1 - root_player]
    unseen = [
        token
        for token, count in sorted(view.unseen.items())
        for _ in range(int(count))
    ]
    rack_size = view.opponent_rack_size
    bag_size = view.bag_count
    if len(unseen) != rack_size + bag_size:
        raise ValueError("public unseen count does not match rack plus bag size")
    denominator = comb(len(unseen), rack_size) * factorial(bag_size)
    rewards = []
    scenario_count = 0
    greedy = GreedyAgent()

    for rack_indices in combinations(range(len(unseen)), rack_size):
        selected = set(rack_indices)
        opponent_tokens = [unseen[index] for index in rack_indices]
        bag_indices = [index for index in range(len(unseen)) if index not in selected]
        for bag_order in permutations(bag_indices):
            budget.visit()
            game = _clone_for_search(template)
            game.racks[1 - root_player] = [_tile(token) for token in opponent_tokens]
            ordered_tokens = [unseen[index] for index in bag_order]
            game.bag = [_tile(token) for token in reversed(ordered_tokens)]
            game.assert_tile_invariant()
            game.apply(action)
            if not game.over:
                reply = greedy.choose(game.public_view(game.turn))
                game.apply(reply)
            rewards.append(_utility(game, root_player) - initial_spread)
            scenario_count += 1
    if scenario_count != denominator:
        raise AssertionError("physical-index oracle scenario count mismatch")
    return tuple(rewards)


def multiset_partition_value(
    template,
    *,
    root_player: int,
    action: Move,
    budget: SearchBudget | None = None,
) -> Fraction:
    """Second implementation using multiset rack/bag splits plus bag permutations."""
    from .m675_information_set import enumerate_hidden_worlds

    budget = budget or SearchBudget()
    view = template.public_view(root_player)
    partitions = enumerate_hidden_worlds(
        Counter({str(k): int(v) for k, v in view.unseen.items()}),
        opponent_rack_size=view.opponent_rack_size,
        bag_count=view.bag_count,
    )
    greedy = GreedyAgent()
    value = Fraction()
    initial_spread = view.scores[root_player] - view.scores[1 - root_player]
    for partition in partitions:
        bag_tokens = partition.bag
        if not bag_tokens:
            orders = (((), Fraction(1)),)
        else:
            orders = tuple(
                (tuple(order), Fraction(multiplicity, factorial(len(bag_tokens))))
                for order, multiplicity in Counter(permutations(bag_tokens)).items()
            )
        for ordered_bag, order_probability in orders:
            budget.visit()
            game = _clone_for_search(template)
            game.racks[1 - root_player] = [_tile(token) for token in partition.opponent_rack]
            game.bag = [_tile(token) for token in reversed(ordered_bag)]
            game.apply(action)
            if not game.over:
                game.apply(greedy.choose(game.public_view(game.turn)))
            value += partition.probability * order_probability * (
                _utility(game, root_player) - initial_spread
            )
    return value
