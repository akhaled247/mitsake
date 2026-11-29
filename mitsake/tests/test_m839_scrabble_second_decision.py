from collections import Counter
from fractions import Fraction

from scripts.m839_scrabble_second_decision import (
    grouped_worlds,
    physical_worlds,
    preflight,
)


def test_m839_multiset_world_weights_match_physical_instance_enumeration():
    unseen = Counter({"A": 4, "B": 3, "?": 3})
    physical = Counter(physical_worlds(unseen, 7))
    grouped = {
        (rack, order): weight
        for rack, order, weight in grouped_worlds(unseen, 7)
    }
    assert sum(physical.values()) == 720
    assert sum(grouped.values(), Fraction(0)) == 1
    assert set(physical) == set(grouped)
    assert all(Fraction(count, 720) == grouped[world]
               for world, count in physical.items())


def test_m839_seed_free_preflight_does_not_load_game_data():
    result = preflight()
    assert result["status"] == "PASS"
    assert result["seed_frame_touched"] is False
    assert result["nwl23_loaded"] is False
    assert result["game_evaluations"] == 0
