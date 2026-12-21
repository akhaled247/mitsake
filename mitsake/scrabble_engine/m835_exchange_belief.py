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


def exchange_conditioned_rack_probability(
    unseen: Mapping[str, int],
    rack_size: int,
    exchanged: tuple[str, ...],
    observed_rack: tuple[str, ...],
    *,
    minimum_exchange_bag: int = 7,
) -> Fraction:
    """Score one post-exchange rack exactly without enumerating all racks.

    This uses the same uniform-distinct-action and draw-before-return model as
    :func:`exchange_conditioned_rack_belief`. The evidence normalizer is
    computed by dynamic programming over rack size and action count. For the
    observed rack, only its retained old-tile submultisets (at most 2**7 in
    Scrabble) can contribute.
    """
    pool = Counter({str(tile): int(count) for tile, count in unseen.items() if count})
    if any(count < 0 for count in pool.values()):
        raise ValueError("tile counts cannot be negative")
    action = tuple(sorted(str(tile) for tile in exchanged))
    actual = tuple(sorted(str(tile) for tile in observed_rack))
    if not action:
        raise ValueError("exchange action must contain at least one tile")
    if rack_size < 0 or minimum_exchange_bag < 0 or len(actual) != rack_size:
        raise ValueError("invalid rack size, exchange bag bound, or observed rack")
    if any(not tile for tile in (*pool, *action, *actual)):
        raise ValueError("tile faces must be nonempty")
    total = sum(pool.values())
    bag_size = total - rack_size
    draw_size = len(action)
    if not 0 <= rack_size <= total or bag_size < minimum_exchange_bag:
        raise ValueError("exchange is unavailable at this rack/bag size")
    if bag_size < rack_size:
        raise ValueError("exact rack score requires every old-rack subset to be exchange-legal")
    if draw_size > rack_size or draw_size > bag_size:
        raise ValueError("exchange size exceeds a legal bound")
    action_counts = Counter(action)
    actual_counts = Counter(actual)
    if any(actual_counts[tile] > pool[tile] for tile in actual_counts):
        raise ValueError("observed rack is not contained in unseen pool")
    if any(action_counts[tile] > pool[tile] for tile in action_counts):
        return Fraction(0)

    # Sum physical old-rack prior mass / number of distinct legal actions,
    # conditional on the observed exchange being a subset of that rack.
    states: dict[tuple[int, int], int] = {(0, 1): 1}
    for face, available in sorted(pool.items()):
        required = action_counts[face]
        updated: dict[tuple[int, int], int] = {}
        for (used, product), weight in states.items():
            for take in range(required, min(available, rack_size - used) + 1):
                key = (used + take, product * (take + 1))
                updated[key] = updated.get(key, 0) + weight * comb(available, take)
        states = updated
    evidence_mass = sum(
        (Fraction(weight, product - 1) for (used, product), weight in states.items()
         if used == rack_size and product > 1),
        Fraction(),
    )
    if evidence_mass <= 0:
        return Fraction(0)

    kept_size = rack_size - draw_size
    numerator = Fraction()
    for kept, _ in _multisets(actual_counts, kept_size):
        old_counts = Counter(kept) + action_counts
        if any(old_counts[face] > pool[face] for face in old_counts):
            continue
        action_count = 1
        old_ways = 1
        for face, count in old_counts.items():
            action_count *= count + 1
            old_ways *= comb(pool[face], count)
        action_count -= 1
        if action_count <= 0:
            continue
        draw_counts = actual_counts - Counter(kept)
        bag = pool - old_counts
        draw_ways = 1
        for face, count in draw_counts.items():
            if count > bag[face]:
                draw_ways = 0
                break
            draw_ways *= comb(bag[face], count)
        if draw_ways:
            numerator += Fraction(old_ways * draw_ways, action_count)

    return numerator / (evidence_mass * comb(bag_size, draw_size))


def exchange_count_conditioned_rack_probability(
    unseen: Mapping[str, int],
    rack_size: int,
    exchange_size: int,
    observed_rack: tuple[str, ...],
    *,
    minimum_exchange_bag: int = 7,
) -> Fraction:
    """Score a post-exchange rack using only the public exchange count.

    Conditional on an old rack, the model selects uniformly from its distinct
    nonempty exchange multisets. Exchanged face identities are marginalized;
    only their announced count is evidence. Draw-before-return semantics match
    :func:`exchange_conditioned_rack_belief`.
    """
    pool = Counter({str(tile): int(count) for tile, count in unseen.items() if count})
    actual = tuple(sorted(str(tile) for tile in observed_rack))
    if any(count < 0 for count in pool.values()):
        raise ValueError("tile counts cannot be negative")
    if rack_size < 0 or exchange_size < 1 or len(actual) != rack_size:
        raise ValueError("invalid rack or exchange size")
    if any(not tile for tile in (*pool, *actual)):
        raise ValueError("tile faces must be nonempty")
    total = sum(pool.values())
    bag_size = total - rack_size
    if not 0 <= rack_size <= total or bag_size < minimum_exchange_bag:
        raise ValueError("exchange is unavailable at this rack/bag size")
    if bag_size < rack_size:
        raise ValueError("exact rack score requires every old-rack subset to be exchange-legal")
    if exchange_size > min(rack_size, bag_size):
        raise ValueError("exchange size exceeds a legal bound")
    actual_counts = Counter(actual)
    if any(actual_counts[tile] > pool[tile] for tile in actual_counts):
        raise ValueError("observed rack is not contained in unseen pool")

    # Evidence normalizer: sum physical old-rack mass times
    # (# distinct actions of this size) / (# all distinct nonempty actions).
    width = exchange_size + 1
    states: dict[tuple[int, int, tuple[int, ...]], int] = {
        (0, 1, (1,) + (0,) * exchange_size): 1
    }
    for _, available in sorted(pool.items()):
        updated: dict[tuple[int, int, tuple[int, ...]], int] = {}
        for (used, product, coefficients), physical_ways in states.items():
            for take in range(min(available, rack_size - used) + 1):
                next_coefficients = tuple(
                    sum(coefficients[degree - j] for j in range(min(degree, take) + 1))
                    for degree in range(width)
                )
                key = (used + take, product * (take + 1), next_coefficients)
                updated[key] = updated.get(key, 0) + physical_ways * comb(available, take)
        states = updated
    evidence_mass = sum(
        (Fraction(ways * coefficients[exchange_size], product - 1)
         for (used, product, coefficients), ways in states.items()
         if used == rack_size and product > 1 and coefficients[exchange_size]),
        Fraction(),
    )
    if evidence_mass <= 0:
        return Fraction(0)

    # For each possible kept old submultiset of the observed rack, sum over
    # every hidden exchanged multiset with a small DP on its size and action
    # count. Each face-count action is one distinct action, regardless of
    # physical duplicate multiplicity.
    numerator_mass = Fraction()
    kept_size = rack_size - exchange_size
    for kept, _ in _multisets(actual_counts, kept_size):
        kept_counts = Counter(kept)
        draw_counts = actual_counts - kept_counts
        draw_states: dict[tuple[int, int], int] = {(0, 1): 1}
        for face, available in sorted(pool.items()):
            updated_draw: dict[tuple[int, int], int] = {}
            retained = kept_counts[face]
            drawn = draw_counts[face]
            for (used, product), physical_ways in draw_states.items():
                maximum = min(available - retained - drawn, exchange_size - used)
                for exchanged in range(maximum + 1):
                    old_count = retained + exchanged
                    ways = comb(available, old_count) * comb(available - old_count, drawn)
                    key = (used + exchanged, product * (old_count + 1))
                    updated_draw[key] = updated_draw.get(key, 0) + physical_ways * ways
            draw_states = updated_draw
        numerator_mass += sum(
            (Fraction(ways, product - 1) for (used, product), ways in draw_states.items()
             if used == exchange_size and product > 1),
            Fraction(),
        )
    return numerator_mass / (evidence_mass * comb(bag_size, exchange_size))
