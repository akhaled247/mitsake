from collections import Counter

import pytest

from scrabble_engine.exact_rack_belief import (
    _submultisets,
    exact_expected_current_composition,
)


def _likelihoods(pool, played, old_size):
    residual_size = old_size - sum(played.values())
    result = {}
    for residual, _ in _submultisets(pool, residual_size, max_worlds=1000):
        old = tuple(sorted((
            *residual,
            *(tile for t, n in played.items() for tile in [t] * n),
        )))
        # Deterministic, rack-dependent likelihood in [0, 1]; positive support
        # ensures the comparison covers the whole physical-subset posterior.
        result[old] = 0.05 + (sum((i + 1) * ord(t) for i, t in enumerate(old)) % 90) / 100.0
    return result


def _full_rack_physical_subset_oracle(pool_after_play, played, old_size, refill, likelihoods):
    """Independent enumeration from the pre-play pool and complete old racks."""
    original = Counter(pool_after_play)
    original.update(played)
    residual_size = old_size - sum(played.values())
    old_racks = _submultisets(original, old_size, max_worlds=1000)
    mass = {}
    for old_rack, prior in old_racks:
        old_counts = Counter(old_rack)
        if any(old_counts[token] < count for token, count in played.items()):
            continue
        likelihood = float(likelihoods.get(old_rack, 0.0))
        if likelihood <= 0.0:
            continue
        residual = old_counts - Counter(played)
        if sum(residual.values()) != residual_size:
            raise AssertionError("oracle residual rack size mismatch")
        bag = original - old_counts
        for draw, draw_probability in _submultisets(bag, refill, max_worlds=1000):
            current = tuple(sorted((*tuple(residual.elements()), *draw)))
            mass[current] = mass.get(current, 0.0) + float(prior) * likelihood * float(draw_probability)
    evidence = sum(mass.values())
    if evidence <= 0:
        raise AssertionError("oracle has zero evidence")
    rack_size = residual_size + refill
    composition = Counter()
    for rack, weight in mass.items():
        for token, count in Counter(rack).items():
            composition[token] += (weight / evidence) * count / rack_size
    return dict(composition)


@pytest.mark.parametrize(
    "pool,played,old_size,refill",
    [
        ({"A": 2, "B": 1, "?": 1, "C": 1}, {"A": 1}, 3, 0),
        ({"A": 2, "B": 2, "?": 1, "C": 1, "D": 1}, {"A": 1, "B": 1}, 4, 2),
        ({"A": 3, "B": 2, "?": 2, "C": 2, "D": 1}, {"?": 1}, 4, 1),
        ({"A": 2, "B": 2, "C": 2, "?": 1, "D": 2, "E": 1}, {}, 3, 3),
    ],
)
def test_expected_composition_matches_full_refill_enumeration(pool, played, old_size, refill):
    likelihoods = _likelihoods(pool, played, old_size)
    expected_full = _full_rack_physical_subset_oracle(
        pool, played, old_size, refill, likelihoods
    )
    expected_direct, candidate_count, supported_count = exact_expected_current_composition(
        remaining_pool=pool,
        played=played,
        old_rack_size=old_size,
        refill_count=refill,
        action_likelihood=likelihoods,
        max_worlds=1000,
    )
    assert candidate_count == len(_submultisets(pool, old_size - sum(played.values()), max_worlds=1000))
    assert supported_count == len(likelihoods)
    for token in set(expected_direct) | set(expected_full):
        assert abs(float(expected_full.get(token, 0.0)) - expected_direct.get(token, 0.0)) <= 1e-12
    assert abs(sum(expected_direct.values()) - 1.0) <= 1e-12


def test_expected_composition_rejects_zero_evidence_and_invalid_refill():
    with pytest.raises(ValueError, match="zero probability"):
        exact_expected_current_composition(
            remaining_pool={"A": 2, "B": 2}, played={}, old_rack_size=1,
            refill_count=0, action_likelihood={},
        )
    with pytest.raises(ValueError, match="refill exceeds"):
        exact_expected_current_composition(
            remaining_pool={"A": 1}, played={}, old_rack_size=1,
            refill_count=1, action_likelihood={("A",): 1.0},
        )
    with pytest.raises(ValueError, match=r"in \[0, 1\]"):
        exact_expected_current_composition(
            remaining_pool={"A": 2}, played={}, old_rack_size=1,
            refill_count=0, action_likelihood={("A",): 1.5, ("A",): 1.5},
        )
