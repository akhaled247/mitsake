import pytest

from scrabble_engine.m718_delayed_resolution import (
    delayed_resolution_pure_value,
    game_information_set_key,
    perfect_information_value,
    scrabble_information_set_key,
)
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile


WORLDS = (
    ((-0.6, -0.6), (1.0, -1.0)),
    ((-0.6, -0.6), (-1.0, 1.0)),
)


def independent_mixed_strategy_oracle(worlds):
    # Solve the tiny zero-sum matrix by enumerating endpoints and pairwise
    # intersections of the root's mixed-action payoff lines. The opponent
    # chooses one shared column after expected world payoffs are formed.
    means = [[sum(world[r][c] for world in worlds) / len(worlds)
              for c in range(len(worlds[0][0]))]
             for r in range(len(worlds[0]))]
    candidates = {0.0, 1.0}
    for first in range(len(means[0])):
        for second in range(first + 1, len(means[0])):
            left_slope = means[0][first] - means[1][first]
            right_slope = means[0][second] - means[1][second]
            denominator = left_slope - right_slope
            if denominator:
                p = (means[1][second] - means[1][first]) / denominator
                if 0.0 <= p <= 1.0:
                    candidates.add(p)
    values = {
        p: min(p * means[0][c] + (1.0 - p) * means[1][c]
               for c in range(len(means[0])))
        for p in candidates
    }
    best_probability = max(values, key=lambda p: (values[p], -p))
    return values[best_probability], best_probability


def test_delayed_resolution_matches_independent_information_set_oracle():
    exact_value, root_probability = independent_mixed_strategy_oracle(WORLDS)
    value, root_action, opponent_action = delayed_resolution_pure_value(WORLDS)
    pimc_value, pimc_action = perfect_information_value(WORLDS)

    assert value == exact_value and root_probability == 0.0
    assert opponent_action == 0
    assert value == 0.0 and root_action == 1
    assert pimc_value == pytest.approx(-0.6) and pimc_action == 0
    assert value > pimc_value


def test_information_set_key_merges_hidden_worlds_but_retains_private_observation():
    public = {
        "actor": 0, "board_fingerprint": 123, "scores": (10, 12),
        "own_rack": ("A", "B", "C"), "bag_count": 20,
        "consecutive_zeros": 0, "public_history": ((1, "A1", 8),),
        "opponent_rack": ("D", "E"), "ordered_bag": ("F", "G"),
    }
    other_world = {**public, "opponent_rack": ("Q", "R"), "ordered_bag": ("Z", "Y")}
    assert scrabble_information_set_key(public) == scrabble_information_set_key(other_world)
    assert scrabble_information_set_key(public) != scrabble_information_set_key(
        {**public, "own_rack": ("A", "B", "D")})
    assert scrabble_information_set_key(public) != scrabble_information_set_key(
        {**public, "public_history": ((1, "A1", 8), (0, "B2", 5))})


def test_game_key_merges_hidden_world_at_root_and_splits_at_opponent_turn():
    first = Game(Lexicon(["ACT"]), seed=1)
    first.racks = [[Tile("A"), Tile("C")], [Tile("D"), Tile("E")]]
    first.bag = [Tile("F"), Tile("G")]
    second = Game(Lexicon(["ACT"]), seed=2)
    second.racks = [[Tile("C"), Tile("A")], [Tile("Q"), Tile("R")]]
    second.bag = [Tile("G"), Tile("F")]

    assert game_information_set_key(first, 0) == game_information_set_key(second, 0)
    assert game_information_set_key(first, 1) != game_information_set_key(second, 1)


@pytest.mark.parametrize("invalid", [(), (((1.0,),), ((1.0, 2.0),))])
def test_matrix_oracle_rejects_empty_or_incompatible_worlds(invalid):
    with pytest.raises(ValueError):
        delayed_resolution_pure_value(invalid)
