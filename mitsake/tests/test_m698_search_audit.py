from fractions import Fraction

import pytest

from scrabble_engine.lexicon import Lexicon
from scrabble_engine.m675_exact_search import (
    SearchBudget,
    _legal_actions,
    _clone_for_search,
    worlds_from_public_state,
)
from scrabble_engine.m681_oracle import fixed_action_value as physical_oracle
from scrabble_engine.m698_search_audit import fixed_action_value
from scrabble_engine.tiles import Tile
from tests.abstract_inventory import repeated_a_game


def _small_public_fixture():
    lexicon = Lexicon(["A" * n for n in range(2, 16)])
    game = repeated_a_game(lexicon, seed=698, other="B")
    game.board.grid = [[None for _ in range(15)] for _ in range(15)]
    for row in range(6):
        game.board.grid[row] = [Tile("A") for _ in range(15)]
    game.board.grid[6][:5] = [Tile("A") for _ in range(5)]
    game.board.grid[0][0] = Tile("A", True)
    game.board.grid[1][1] = Tile("A", True)
    game.board.sync_placed_count()
    game.turn = 0
    game.scores = [20, 18]
    game.racks = [[Tile("A"), Tile("A")], [Tile("A"), Tile("A")]]
    game.bag = [Tile("B")]
    game.assert_tile_invariant()
    return game


def test_m698_fixed_action_value_matches_physical_index_oracle():
    template = _small_public_fixture()
    worlds = worlds_from_public_state(template, root_player=0)
    assert sum((item.probability for item in worlds), Fraction()) == 1
    assert len(worlds) == 2
    actions = _legal_actions(template)

    # One placement and pass exercise both draw and no-draw transitions while
    # keeping the exact cross-check small and deterministic.
    selected = (next(action for action in actions if action.kind == "play"), next(
        action for action in actions if action.kind == "pass"
    ))
    for action in selected:
        value = fixed_action_value(
            worlds,
            root_player=0,
            action=action,
            budget=SearchBudget(max_expansions=100_000),
        )
        independent = physical_oracle(
            template,
            root_player=0,
            first_action=action,
            second_policy="optimal-information",
            budget=SearchBudget(max_expansions=100_000),
        )
        assert value == independent


def test_m698_fixed_action_requires_one_shared_public_information_set():
    template = _small_public_fixture()
    worlds = worlds_from_public_state(template, root_player=0)
    changed = _clone_for_search(worlds[1].game)
    changed.scores[0] += 1
    inconsistent = (worlds[0], type(worlds[1])(changed, worlds[1].probability))
    with pytest.raises(ValueError, match="one public observation"):
        fixed_action_value(
            inconsistent,
            root_player=0,
            action=_legal_actions(template)[0],
        )


def test_m698_fixed_action_rejects_incomplete_probability_mass():
    worlds = worlds_from_public_state(_small_public_fixture(), root_player=0)
    with pytest.raises(ValueError, match="sum to one"):
        fixed_action_value(
            (worlds[0],),
            root_player=0,
            action=_legal_actions(worlds[0].game)[0],
        )
