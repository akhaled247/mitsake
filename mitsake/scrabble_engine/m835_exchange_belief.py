"""Exact research model for rack inference after observing an exchange.

This module is intentionally not wired into any agent. Its action prior is
uniform over distinct legal exchange multisets from a known rack.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import comb
from typing import Mapping


Rack = tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ExchangeBelief:
    probabilities: tuple[tuple[Rack, Fraction], ...]
    compatible_old_racks: int
    legal_exchange_actions_weighted: int
    redraw_branches: int
    evidence_probability: Fraction


def _multisets(counts: Mapping[str, int], choose: int):
    """Yield (sorted multiset, physical subset multiplicity) pairs."""
    tokens = tuple(sorted(token for token, n in counts.items() if n))
    selected: list[str] = []

    def visit(index: int, left: int, ways: int):
        if index == len(tokens):
            if left == 0:
                yield tuple(selected), ways
            return
        token = tokens[index]
        available = counts[token]
        for take in range(min(available, left) + 1):
            selected.extend([token] * take)
            yield from visit(index + 1, left - take, ways * comb(available, take))
            if take:
                del selected[-take:]

    yield from visit(0, choose, 1)


def _exchange_action_count(rack: Mapping[str, int], max_exchange: int) -> int:
    """Count distinct nonempty exchange multisets, not physical copies."""
    if max_exchange <= 0:
        return 0
    ways_by_size = [0] * (max_exchange + 1)

    def visit(tokens: tuple[str, ...], index: int, total: int) -> None:
        if index == len(tokens):
            ways_by_size[total] += 1
            return
        token = tokens[index]
        for take in range(min(rack[token], max_exchange - total) + 1):
            visit(tokens, index + 1, total + take)

    visit(tuple(sorted(rack)), 0, 0)
    return sum(ways_by_size[1:])


def exchange_conditioned_rack_belief(
    unseen: Mapping[str, int],
    rack_size: int,
    exchanged: tuple[str, ...],
    *,
    minimum_exchange_bag: int = 7,
    max_old_racks: int = 250_000,
) -> ExchangeBelief:
    """Return the exact post-redraw rack posterior after a public exchange.

    ``unseen`` is the physical tile multiset partitioned between the opponent's
    old rack and the pre-exchange bag. The observed action is a face multiset.
    Conditional on an old rack, every distinct legal exchange multiset is
    assigned equal probability. The redraw comes from the pre-exchange bag;
    returned tiles join the bag only after the redraw.
    """
    pool = {str(tile): int(count) for tile, count in unseen.items() if count}
    if any(count < 0 for count in pool.values()):
        raise ValueError("tile counts cannot be negative")
    if rack_size < 0 or minimum_exchange_bag < 0 or max_old_racks <= 0:
        raise ValueError("invalid rack size or bound")
    if any(not tile for tile in pool):
        raise ValueError("tile faces must be nonempty")
    action = tuple(sorted(str(tile) for tile in exchanged))
    if not action:
        raise ValueError("exchange action must contain at least one tile")
    exchanged_counts = Counter(action)
    total = sum(pool.values())
    bag_size = total - rack_size
    if not 0 <= rack_size <= total or bag_size < minimum_exchange_bag:
        raise ValueError("exchange is unavailable at this rack/bag size")
    if len(action) > min(rack_size, bag_size):
        raise ValueError("exchange size exceeds a legal bound")

    prior_denominator = comb(total, rack_size)
    old_racks = list(_multisets(pool, rack_size))
    if len(old_racks) > max_old_racks:
        raise OverflowError("old-rack support exceeds max_old_racks")
    redraw_size = len(action)
    mass: dict[Rack, Fraction] = {}
    compatible = 0
    weighted_actions = 0
    redraw_branches = 0
    evidence = Fraction()

    for old_rack, physical_ways in old_racks:
        old_counts = Counter(old_rack)
        if any(old_counts[tile] < count for tile, count in exchanged_counts.items()):
            continue
        action_count = _exchange_action_count(old_counts, min(rack_size, bag_size))
        if action_count <= 0:
            raise AssertionError("nonempty rack has no legal exchange action")
        action_likelihood = Fraction(1, action_count)
        prior = Fraction(physical_ways, prior_denominator)
        bag = Counter(pool)
        bag.subtract(old_counts)
        if any(count < 0 for count in bag.values()):
            raise AssertionError("old rack is not contained in unseen pool")
        bag += Counter()  # discard zero counts
        draw_denominator = comb(sum(bag.values()), redraw_size)
        kept = old_counts - exchanged_counts
        compatible += 1
        weighted_actions += action_count
        for draw, draw_ways in _multisets(bag, redraw_size):
            rack = tuple(sorted((*kept.elements(), *draw)))
            branch = prior * action_likelihood * Fraction(draw_ways, draw_denominator)
            mass[rack] = mass.get(rack, Fraction()) + branch
            evidence += branch
            redraw_branches += 1

    if evidence <= 0:
        raise ValueError("observed exchange has zero probability under every old rack")
    posterior = tuple(
        (rack, probability / evidence) for rack, probability in sorted(mass.items())
    )
    if sum((p for _, p in posterior), Fraction()) != 1:
        raise AssertionError("posterior mass does not sum to one")
    return ExchangeBelief(
        posterior, compatible, weighted_actions, redraw_branches, evidence
    )
