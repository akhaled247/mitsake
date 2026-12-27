from fractions import Fraction

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.agents import SearchAgent
from scrabble_engine.m675_exact_search import SearchBudget
from scrabble_engine.m731_oracle import _observation, _worlds
from scrabble_engine.tiles import Tile
from scrabble_engine.m718_delayed_resolution import (
    delayed_resolution_pure_value,
    perfect_information_value,
)


def _bag_one_synthetic_game():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=0)
    removed = [game.bag.pop() for _ in range(len(game.bag) - 1)]
    for index, tile in enumerate(removed):
        row, col = divmod(index, 15)
        game.board.grid[row][col] = Tile("E", True) if tile.is_blank else tile
    game.board.sync_placed_count()
    game.assert_tile_invariant()
    return game


def test_observation_key_merges_hidden_rack_bag_assignments_only():
    first = _bag_one_synthetic_game()
    second = Game.from_dict(first.to_dict(), first.lexicon)
    hidden = second.racks[1][0]
    bag_tile = second.bag.pop()
    second.racks[1][0] = bag_tile
    second.bag.append(hidden)
    second.assert_tile_invariant()

    assert _observation(first, 0) == _observation(second, 0)
    second.scores[0] += 1
    assert _observation(first, 0) != _observation(second, 0)


def test_physical_index_oracle_enumerates_all_eight_bag_one_worlds():
    game = _bag_one_synthetic_game()
    budget = SearchBudget(max_expansions=1000, max_seconds=10.0, max_rss_bytes=2**31)
    worlds = _worlds(game, 0, budget)
    assert len(worlds) == 8
    assert sum((weight for _state, weight in worlds), Fraction()) == 1
    assert all(len(state.bag) == 1 and len(state.racks[1]) == 7 for state, _ in worlds)
    assert budget.expansions == 8


def test_two_world_shared_action_value_matches_manual_matrix_calculation():
    worlds = (
        ((-0.6, -0.6), (1.0, -1.0)),
        ((-0.6, -0.6), (-1.0, 1.0)),
    )
    shared, root_action, opponent_action = delayed_resolution_pure_value(worlds)
    clairvoyant, clairvoyant_action = perfect_information_value(worlds)
    # The shared response is selected after averaging worlds: the second root
    # action gives 0 against either response. The PIMC control averages its
    # per-world minima, (-0.6 + -0.6)/2.
    assert (shared, root_action, opponent_action) == (0.0, 1, 0)
    assert (clairvoyant, clairvoyant_action) == (-0.6, 0)


def test_registered_searchagent_baseline_matches_validated_champion_parameters():
    agent = SearchAgent(
        seed=1, candidates=6, trials=4, exact_endgame=True,
        exact_endgame_tile_threshold=6, opponent_rack_model="uniform",
        reply_eval="max_score", rollout_utility="legacy", rollout_depth=1,
        reject_score_sacrifice_override=True,
    )
    assert agent.candidates == 6 and agent.trials == 4
    assert agent.exact_endgame and agent.exact_endgame_tile_threshold == 6
    assert agent.opponent_rack_model == "uniform"
    assert agent.reply_eval == "max_score" and agent.rollout_depth == 1
    assert agent.rollout_utility == "legacy"
    assert agent.reject_score_sacrifice_override is True
