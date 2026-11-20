from __future__ import annotations

import pytest

from scrabble_engine.m741_coupling import EventKeyedRandom, encode_event_key, fisher_yates


def test_event_values_are_independent_of_call_order() -> None:
    rng = EventKeyedRandom(7410001)
    shared = ("world", 12, "reply_tiebreak", 0)
    other = ("world", 12, "reply_tiebreak", 1)
    expected = rng.randbelow(shared, 17)
    rng.randbelow(other, 5)
    rng.randbelow(("world", 13, "tile_shuffle", 4), 5)
    assert rng.randbelow(shared, 17) == expected


def test_counterfactual_actions_share_only_when_event_key_is_shared() -> None:
    rng = EventKeyedRandom(7410002)
    world_event = ("world", 4, "reply_policy", 2)
    assert rng.randbelow(world_event, 11) == rng.randbelow(world_event, 11)
    assert encode_event_key(("a", 1, "bc")) != encode_event_key(("a1", "b", "c"))
    assert encode_event_key(("world", 4, "reply_policy", 3)) != encode_event_key(world_event)


@pytest.mark.parametrize("upper", [1, 2, 3, 7, 257, 2**64 + 13])
def test_randbelow_range_and_reproducibility(upper: int) -> None:
    rng = EventKeyedRandom(7410003)
    key = ("world", 0, "categorical", upper)
    value = rng.randbelow(key, upper)
    assert 0 <= value < upper
    assert rng.randbelow(key, upper) == value


def test_fisher_yates_is_repeatable_and_does_not_mutate_source() -> None:
    source = ["A", "A", "B", "?", "C"]
    before = list(source)
    rng = EventKeyedRandom(7410004)
    first = fisher_yates(source, rng, world_id=9)
    second = fisher_yates(source, rng, world_id=9)
    assert first == second
    assert sorted(first) == sorted(source)
    assert source == before


def test_invalid_keys_and_bounds_fail_closed() -> None:
    rng = EventKeyedRandom(7410005)
    with pytest.raises(ValueError):
        rng.randbelow(("bad",), 0)
    with pytest.raises(ValueError):
        rng.uniform53(())
    with pytest.raises(TypeError):
        encode_event_key(("turn", True))
