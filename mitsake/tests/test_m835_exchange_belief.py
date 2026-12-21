from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb

import pytest

from scrabble_engine.m835_exchange_belief import (
    exchange_conditioned_rack_belief,
    exchange_conditioned_rack_probability,
    exchange_count_conditioned_rack_probability,
)


def _action_multisets(rack: tuple[str, ...], maximum: int) -> tuple[tuple[str, ...], ...]:
    counts = Counter(rack)
    actions: set[tuple[str, ...]] = set()
    for size in range(1, min(maximum, len(rack)) + 1):
        for indexes in combinations(range(len(rack)), size):
            actions.add(tuple(sorted(rack[i] for i in indexes)))
    return tuple(sorted(actions))


def _physical_oracle(
    unseen: dict[str, int], rack_size: int, exchanged: tuple[str, ...]
) -> dict[tuple[str, ...], Fraction]:
    tiles = tuple(
        (face, copy)
        for face, count in sorted(unseen.items())
        for copy in range(count)
    )
    bag_size = len(tiles) - rack_size
    prior_denominator = comb(len(tiles), rack_size)
    posterior: Counter[tuple[str, ...]] = Counter()
    evidence = Fraction()
    for rack_indexes in combinations(range(len(tiles)), rack_size):
        rack_tiles = tuple(tiles[i] for i in rack_indexes)
        rack_faces = tuple(sorted(face for face, _ in rack_tiles))
        actions = _action_multisets(rack_faces, bag_size)
        if exchanged not in actions:
            continue
        selected = Counter(exchanged)
        bag_faces = Counter(face for i, (face, _) in enumerate(tiles) if i not in rack_indexes)
        kept = Counter(rack_faces) - selected
        draw_size = len(exchanged)
        draw_denominator = comb(bag_size, draw_size)
        physical_draws = tuple(
            (face, copy)
            for face, count in sorted(bag_faces.items())
            for copy in range(count)
        )
        action_weight = Fraction(1, len(actions))
        for draw_indexes in combinations(range(len(physical_draws)), draw_size):
            draw_faces = Counter(physical_draws[i][0] for i in draw_indexes)
            new_rack = tuple(sorted((kept + draw_faces).elements()))
            weight = Fraction(1, prior_denominator) * action_weight * Fraction(
                1, draw_denominator
            )
            posterior[new_rack] += weight
            evidence += weight
    assert evidence > 0
    return {rack: weight / evidence for rack, weight in posterior.items()}


@pytest.mark.parametrize(
    ("unseen", "rack_size"),
    [
        ({"A": 2, "B": 2, "?": 1, "C": 3}, 1),
        ({"A": 3, "B": 2, "?": 1, "C": 3}, 2),
        ({"A": 3, "B": 2, "?": 1, "C": 3, "D": 1}, 3),
        ({"A": 2, "B": 2, "?": 2, "C": 3, "D": 1}, 3),
        ({"A": 3, "B": 2, "?": 1, "C": 3, "D": 2}, 4),
    ],
)
def test_exact_posterior_matches_physical_instance_oracle_for_every_action(unseen, rack_size):
    tiles = tuple(
        face for face, count in sorted(unseen.items()) for _ in range(count)
    )
    possible_actions: set[tuple[str, ...]] = set()
    bag_size = len(tiles) - rack_size
    for rack_indexes in combinations(range(len(tiles)), rack_size):
        rack = tuple(tiles[i] for i in rack_indexes)
        possible_actions.update(_action_multisets(rack, bag_size))

    for exchanged in sorted(possible_actions):
        actual = exchange_conditioned_rack_belief(unseen, rack_size, exchanged)
        actual_distribution = dict(actual.probabilities)
        expected_distribution = _physical_oracle(unseen, rack_size, exchanged)
        assert actual_distribution == expected_distribution
        assert sum(actual_distribution.values(), Fraction()) == 1
        assert all(len(rack) == rack_size for rack in actual_distribution)


def test_exchange_must_be_legal_and_available():
    with pytest.raises(ValueError, match="unavailable"):
        exchange_conditioned_rack_belief({"A": 6, "B": 1}, 1, ("A",))
    with pytest.raises(ValueError, match="zero probability"):
        exchange_conditioned_rack_belief({"A": 8}, 1, ("B",))
    with pytest.raises(ValueError, match="at least one"):
        exchange_conditioned_rack_belief({"A": 8}, 1, ())


def test_exchange_redraw_excludes_tiles_until_after_the_draw():
    posterior = exchange_conditioned_rack_belief(
        {"A": 1, "B": 7}, 1, ("A",)
    )
    assert posterior.probabilities == ((("B",), Fraction(1)),)


def test_target_rack_probability_matches_full_exact_posterior():
    unseen = {"A": 2, "B": 2, "C": 4}
    rack_size = 2
    possible_racks = {
        tuple(sorted(unseen_tiles[i] for i in indexes))
        for unseen_tiles in [tuple(face for face, count in unseen.items() for _ in range(count))]
        for indexes in combinations(range(len(unseen_tiles)), rack_size)
    }
    for exchanged in (("A",), ("B",), ("A", "B")):
        full = exchange_conditioned_rack_belief(
            unseen, rack_size, exchanged, minimum_exchange_bag=1
        )
        expected = dict(full.probabilities)
        for rack in possible_racks:
            actual = exchange_conditioned_rack_probability(
                unseen, rack_size, exchanged, rack, minimum_exchange_bag=1
            )
            assert actual == expected.get(rack, Fraction())
        assert sum(
            exchange_conditioned_rack_probability(
                unseen, rack_size, exchanged, rack, minimum_exchange_bag=1
            )
            for rack in possible_racks
        ) == 1


def test_count_only_posterior_matches_physical_exchange_oracle():
    unseen = {"A": 3, "B": 2, "C": 3}
    rack_size = 2
    tiles = tuple(face for face, count in unseen.items() for _ in range(count))
    bag_size = len(tiles) - rack_size
    prior_denominator = comb(len(tiles), rack_size)
    draw_denominator = comb(bag_size, 1)
    masses: Counter[tuple[str, ...]] = Counter()
    evidence = Fraction()

    for rack_indexes in combinations(range(len(tiles)), rack_size):
        rack_faces = tuple(sorted(tiles[i] for i in rack_indexes))
        actions = _action_multisets(rack_faces, bag_size)
        bag_tiles = tuple(tiles[i] for i in range(len(tiles)) if i not in rack_indexes)
        for action in actions:
            if len(action) != 1:
                continue
            kept = Counter(rack_faces) - Counter(action)
            for draw_index in range(len(bag_tiles)):
                drawn = Counter((bag_tiles[draw_index],))
                new_rack = tuple(sorted((kept + drawn).elements()))
                weight = Fraction(
                    1, prior_denominator * len(actions) * draw_denominator
                )
                masses[new_rack] += weight
                evidence += weight

    for rack, mass in masses.items():
        actual = exchange_count_conditioned_rack_probability(
            unseen, rack_size, 1, rack, minimum_exchange_bag=1
        )
        assert actual == mass / evidence
    assert sum(
        exchange_count_conditioned_rack_probability(
            unseen, rack_size, 1, rack, minimum_exchange_bag=1
        )
        for rack in masses
    ) == 1

