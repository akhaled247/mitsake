from collections import Counter
from itertools import combinations, product

import pytest

from scrabble_engine.rack_support import RackSupportIndex, naive_compatible_indices


def physical_rack_support(pool, rack_size):
    physical = [token for token, count in sorted(pool.items()) for _ in range(count)]
    return tuple(sorted({tuple(sorted(physical[i] for i in indices))
                         for indices in combinations(range(len(physical)), rack_size)}))


@pytest.mark.parametrize(
    ("pool", "rack_size"),
    [
        ({"A": 2, "B": 2, "?": 1}, 3),
        ({"A": 3, "B": 2, "C": 1, "?": 1}, 4),
    ],
)
def test_every_tile_requirement_matches_per_rack_oracle(pool, rack_size):
    racks = physical_rack_support(pool, rack_size)
    index = RackSupportIndex.build(racks)
    tokens = tuple(sorted(pool))
    for counts in product(*(range(min(pool[token], rack_size) + 1) for token in tokens)):
        if sum(counts) > rack_size:
            continue
        required = {token: count for token, count in zip(tokens, counts) if count}
        expected = naive_compatible_indices(racks, required)
        actual = index.indices(index.compatible_mask(required))
        assert actual == expected


def test_incremental_natural_and_blank_transitions_match_oracle():
    racks = physical_rack_support({"A": 2, "B": 1, "?": 2}, 3)
    index = RackSupportIndex.build(racks)
    assert index.indices(index.advance(index.all_racks_mask, "A", 1)) == tuple(
        i for i, rack in enumerate(racks) if Counter(rack)["A"] >= 1
    )

    for sequence in product(("A", "B", "?"), repeat=3):
        active = index.all_racks_mask
        used = Counter()
        for token in sequence:
            used[token] += 1
            active = index.advance(active, token, used[token])
            assert index.indices(active) == naive_compatible_indices(racks, used)


def test_sibling_path_updates_are_independent():
    racks = physical_rack_support({"A": 2, "B": 1, "?": 1}, 2)
    index = RackSupportIndex.build(racks)
    parent = index.all_racks_mask
    natural_a = index.advance(parent, "A", 1)
    blank_a = index.advance(parent, "?", 1)
    assert index.indices(natural_a) == naive_compatible_indices(racks, {"A": 1})
    assert index.indices(blank_a) == naive_compatible_indices(racks, {"?": 1})
    assert parent == index.all_racks_mask


def test_invalid_support_and_requirements_are_rejected():
    with pytest.raises(ValueError, match="cannot be empty"):
        RackSupportIndex.build([])
    with pytest.raises(ValueError, match="duplicate"):
        RackSupportIndex.build([("A", "B"), ("B", "A")])
    index = RackSupportIndex.build([("A",), ("B",)])
    with pytest.raises(ValueError, match="cannot be negative"):
        index.compatible_mask({"A": -1})
    with pytest.raises(ValueError, match="positive"):
        index.advance(index.all_racks_mask, "A", 0)
