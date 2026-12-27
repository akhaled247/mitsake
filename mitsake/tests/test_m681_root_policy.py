from fractions import Fraction

from scrabble_engine.lexicon import Lexicon
from scrabble_engine.m675_exact_search import SearchBudget, worlds_from_public_state
from scrabble_engine.m675_exact_search import _legal_actions, _clone_for_search
from scrabble_engine.m675_exact_search import root_observation_key
from scrabble_engine.m681_oracle import fixed_action_value
from scrabble_engine.m681_root_policy import (
    baseline_value,
    public_information_value,
    static_equity_action,
)
from scrabble_engine.tiles import Tile
from tests.abstract_inventory import repeated_a_game


def _small_public_fixture():
    lexicon = Lexicon(["A" * n for n in range(2, 16)])
    game = repeated_a_game(lexicon, seed=681, other="B")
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


def test_m681_policy_and_independent_physical_oracle_agree():
    template = _small_public_fixture()
    worlds = worlds_from_public_state(template, root_player=0)
    assert sum((item.probability for item in worlds), Fraction()) == 1

    chosen, treatment = public_information_value(
        worlds, root_player=0, budget=SearchBudget(max_expansions=100_000)
    )
    assert len({root_observation_key(item.game, 0) for item in worlds}) == 1
    assert chosen in _legal_actions(template)
    for item in worlds:
        _clone_for_search(item.game).apply(chosen)
    treatment_oracle = fixed_action_value(
        template,
        root_player=0,
        first_action=chosen,
        second_policy="optimal-information",
        budget=SearchBudget(max_expansions=100_000),
    )
    assert treatment == treatment_oracle

    baseline_move, baseline = baseline_value(
        worlds, root_player=0, budget=SearchBudget(max_expansions=100_000)
    )
    assert baseline_move == static_equity_action(template)
    baseline_oracle = fixed_action_value(
        template,
        root_player=0,
        first_action=baseline_move,
        second_policy="greedy",
        budget=SearchBudget(max_expansions=100_000),
    )
    assert baseline == baseline_oracle

