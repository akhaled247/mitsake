from fractions import Fraction
from types import SimpleNamespace

import pytest

from scrabble_engine.m675_information_set import (
    enumerate_hidden_worlds,
    public_observation_key,
)
from scrabble_engine.m675_exact_search import _chance_draws, _tile
from scrabble_engine.tiles import Tile


def test_hidden_worlds_use_physical_tile_hypergeometric_weights():
    worlds = enumerate_hidden_worlds(
        {"A": 2, "B": 1}, opponent_rack_size=1, bag_count=2
    )
    assert sorted((w.opponent_rack, w.bag, w.probability) for w in worlds) == [
        (("A",), ("A", "B"), Fraction(2, 3)),
        (("B",), ("A", "A"), Fraction(1, 3)),
    ]


def test_hidden_world_support_bound_for_distinct_tiles():
    worlds = enumerate_hidden_worlds(
        {letter: 1 for letter in "ABCDEFGH"},
        opponent_rack_size=7,
        bag_count=1,
    )
    assert len(worlds) == 8
    assert sum((world.probability for world in worlds), Fraction()) == 1


@pytest.mark.parametrize(
    "unseen,rack_size,bag_count",
    [({"A": 1}, 0, 0), ({"A": -1, "B": 2}, 1, 0), ({"A": 2}, 1, 0)],
)
def test_hidden_world_enumerator_rejects_invalid_totals(unseen, rack_size, bag_count):
    with pytest.raises(ValueError):
        enumerate_hidden_worlds(
            unseen, opponent_rack_size=rack_size, bag_count=bag_count
        )


def test_public_observation_key_does_not_accept_hidden_tiles():
    args = dict(
        board_tokens=((None,),),
        scores=(12, 7),
        player=0,
        rack_tokens=("A", "B"),
        bag_count=1,
        consecutive_zeros=0,
        public_history=(("A1", 4),),
    )
    reversed_args = {**args, "rack_tokens": tuple(reversed(args["rack_tokens"]))}
    assert public_observation_key(**args) == public_observation_key(**reversed_args)


def test_chance_draws_are_enumerated_without_replacement():
    state = SimpleNamespace(bag=[Tile("A"), Tile("A"), Tile("B")])
    draws = _chance_draws(state, 1)
    assert sorted(draws) == sorted(
        [(("A",), ("A", "B"), Fraction(2, 3)), (("B",), ("A", "A"), Fraction(1, 3))]
    )


def test_public_state_tile_tokens_round_trip_blank_assignments():
    assert _tile("?").token() == "?"
    assert _tile("a").token() == "a"
    assert _tile("A").token() == "A"
