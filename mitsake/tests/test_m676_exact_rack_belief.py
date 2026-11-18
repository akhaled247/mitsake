from collections import Counter
from fractions import Fraction
from itertools import combinations
import random

import pytest

from scrabble_engine.exact_rack_belief import (
    _submultisets,
    exact_action_conditioned_belief,
    normalized_tile_composition,
)


def _physical_subset_oracle(pool, played, old_size, refill_count, likelihoods):
    physical = [tile for tile, count in sorted(pool.items()) for _ in range(count)]
    prior_denominator = len(list(combinations(range(len(physical)), old_size - sum(played.values()))))
    masses = Counter()
    for indices in combinations(range(len(physical)), old_size - sum(played.values())):
        residual = tuple(sorted(physical[index] for index in indices))
        old_rack = tuple(sorted((*residual, *(t for t, n in played.items() for _ in range(n)))))
        probability = likelihoods.get(old_rack, Fraction())
        remainder = [tile for index, tile in enumerate(physical) if index not in set(indices)]
        for refill_indices in combinations(range(len(remainder)), refill_count):
            refill = tuple(sorted(remainder[index] for index in refill_indices))
            current = tuple(sorted((*residual, *refill)))
            masses[current] += probability / prior_denominator / comb_fraction(len(remainder), refill_count)
    normalizer = sum(masses.values())
    return {rack: weight / normalizer for rack, weight in masses.items() if weight}


def comb_fraction(n, k):
    from math import comb

    return comb(n, k)


def test_multiset_weights_match_physical_tile_subsets():
    worlds = _submultisets({"A": 2, "B": 1, "?": 1}, 2, max_worlds=20)
    assert dict(worlds) == {
        ("A", "A"): Fraction(1, 6),
        ("A", "B"): Fraction(1, 3),
        ("?", "A"): Fraction(1, 3),
        ("?", "B"): Fraction(1, 6),
    }


def test_exact_action_conditioned_posterior_matches_physical_subset_oracle():
    pool = {"A": 2, "B": 1, "?": 1}
    played = {"C": 1}
    likelihoods = {
        ("A", "A", "C"): Fraction(1, 5),
        ("A", "B", "C"): Fraction(1, 2),
        ("?", "A", "C"): Fraction(1, 4),
        ("?", "B", "C"): Fraction(1, 10),
    }
    belief = exact_action_conditioned_belief(
        remaining_pool=pool,
        played=played,
        old_rack_size=3,
        refill_count=1,
        action_likelihood=likelihoods,
    )
    expected = _physical_subset_oracle(pool, played, 3, 1, likelihoods)
    assert dict(belief.probabilities) == expected
    assert sum((p for _, p in belief.probabilities), Fraction()) == 1
    assert all(len(rack) == 3 for rack, _ in belief.probabilities)
    assert belief.action_supported_worlds == 4
    assert belief.refill_branches > 0
    assert belief.effective_sample_size > 0


def test_exact_composition_matches_large_weighted_particle_estimate():
    pool = {"A": 3, "B": 2, "?": 1}
    played = {"C": 1}
    likelihoods = {
        ("A", "A", "C"): Fraction(1, 5),
        ("A", "B", "C"): Fraction(1, 2),
        ("?", "A", "C"): Fraction(1, 4),
        ("?", "B", "C"): Fraction(1, 10),
        ("B", "B", "C"): Fraction(1, 3),
        ("?", "?", "C"): Fraction(1, 8),
    }
    exact = exact_action_conditioned_belief(
        remaining_pool=pool, played=played, old_rack_size=3,
        refill_count=1, action_likelihood=likelihoods,
    )
    exact_composition = normalized_tile_composition(exact, rack_size=3)
    physical = [tile for tile, amount in sorted(pool.items()) for _ in range(amount)]
    rng = random.Random(676101)
    totals = Counter()
    weight_sum = 0.0
    for _ in range(50_000):
        selected = set(rng.sample(range(len(physical)), 2))
        residual = tuple(sorted(physical[index] for index in selected))
        old_rack = tuple(sorted((*residual, "C")))
        weight = float(likelihoods.get(old_rack, 0))
        if not weight:
            continue
        bag = [tile for index, tile in enumerate(physical) if index not in selected]
        refill = rng.sample(bag, 1)[0]
        rack = (*residual, refill)
        weight_sum += weight
        for tile, count in Counter(rack).items():
            totals[tile] += weight * count / 3
    sampled = {tile: amount / weight_sum for tile, amount in totals.items()}
    for tile in set(exact_composition) | set(sampled):
        assert abs(float(exact_composition.get(tile, 0)) - sampled.get(tile, 0.0)) < 0.01


def test_composition_is_expected_tile_fraction():
    belief = exact_action_conditioned_belief(
        remaining_pool={"A": 1, "B": 1},
        played={},
        old_rack_size=1,
        refill_count=0,
        action_likelihood={("A",): 1.0, ("B",): 3.0 / 4.0},
    )
    assert normalized_tile_composition(belief, rack_size=1) == {
        "A": Fraction(4, 7),
        "B": Fraction(3, 7),
    }


@pytest.mark.parametrize(
    "kwargs",
    [
        {"remaining_pool": {"A": -1}, "played": {}, "old_rack_size": 0, "refill_count": 0},
        {"remaining_pool": {"A": 1}, "played": {"B": 1}, "old_rack_size": 0, "refill_count": 0},
        {"remaining_pool": {"A": 1}, "played": {}, "old_rack_size": -1, "refill_count": 0},
        {"remaining_pool": {"A": 1}, "played": {}, "old_rack_size": 0, "refill_count": 2},
    ],
)
def test_invalid_transition_sizes_are_rejected(kwargs):
    with pytest.raises(ValueError):
        exact_action_conditioned_belief(action_likelihood={}, **kwargs)


def test_zero_likelihood_support_is_rejected():
    with pytest.raises(ValueError, match="zero probability"):
        exact_action_conditioned_belief(
            remaining_pool={"A": 1}, played={}, old_rack_size=1,
            refill_count=0, action_likelihood={},
        )


def test_action_likelihood_must_be_probability():
    with pytest.raises(ValueError, match="cannot exceed one"):
        exact_action_conditioned_belief(
            remaining_pool={"A": 1}, played={}, old_rack_size=1,
            refill_count=0, action_likelihood={("A",): 1.01},
        )

