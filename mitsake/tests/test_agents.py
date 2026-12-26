import random
from collections import Counter

import pytest

from scrabble_engine.agents import GreedyAgent, HeuristicAgent, RandomAgent, SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.evaluate import exposure_penalty, leave_value
from scrabble_engine.game import Game
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.macondo_match import _search_agent
from scrabble_engine.moves import generate_plays
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import DISTRIBUTION, Tile
from scrabble_engine.evaluate import equity


WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"])


def test_search_agent_rejects_zero_candidate_support():
    with pytest.raises(ValueError, match="candidates must be at least 1"):
        SearchAgent(candidates=0)


def test_immediate_rackout_override_is_opt_in():
    assert SearchAgent().immediate_rackout_override is False
    assert SearchAgent(immediate_rackout_override=True).immediate_rackout_override is True


def test_search_agent_cached_equity_rank_flag_defaults_on_and_is_configurable():
    assert SearchAgent().search_cached_equity_rank_keys is True
    assert SearchAgent(search_cached_equity_rank_keys=False).search_cached_equity_rank_keys is False


def test_symmetric_root_support_is_default_off_and_guarded_to_m952_court():
    assert SearchAgent().search_depth2_symmetric_root_support is False
    agent = SearchAgent(
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_depth2_symmetric_root_support=True,
    )
    assert agent.search_depth2_symmetric_root_support is True
    with pytest.raises(ValueError, match="M952"):
        SearchAgent(
            candidates=12,
            trials=8,
            rollout_depth=2,
            rollout_depth_ms_cap=6000.0,
            candidate_pool="equity_score_union",
            pair_trial_samples=True,
            search_depth2_symmetric_root_support=True,
        )


def test_wide_paired_halving_accepts_matched_24_by_4_budget():
    agent = SearchAgent(
        candidates=24,
        trials=4,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_depth2_allocator="wide_paired_sequential_halving",
    )
    assert (agent.candidates, agent.trials, agent.search_depth2_allocator) == (
        24, 4, "wide_paired_sequential_halving"
    )


def test_wide_paired_halving_accepts_12_by_4_union_court_capped_at_24_roots():
    agent = SearchAgent(
        candidates=12,
        trials=4,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_depth2_allocator="wide_paired_sequential_halving",
    )
    assert (agent.candidates, agent.trials, agent.search_depth2_allocator) == (
        12, 4, "wide_paired_sequential_halving"
    )


@pytest.mark.parametrize("candidate_width", [12, 24])
def test_wide_paired_halving_runs_with_a_total_decision_deadline(candidate_width):
    native = pytest.importorskip("scrabble_native")
    rack = tuple(Tile(ch) if ch != "?" else Tile("?", True) for ch in "AEIRST?")
    unseen = Counter(DISTRIBUTION)
    for tile in rack:
        unseen[tile.token()] -= 1
    unseen = Counter({letter: count for letter, count in unseen.items() if count})
    view = PublicView(
        board=Board(), rack=rack, unseen=unseen, opponent_rack_size=7,
        bag_count=sum(unseen.values()) - 7, scores=(0, 0), player=0, lexicon=WORDS,
        endgame_mode="wespa_double", consecutive_zeros=0,
    )
    agent = SearchAgent(
        candidates=candidate_width,
        trials=4,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        total_decision_deadline_ms=400.0,
        search_decision_deadline_reserve_ms=100.0,
        candidate_pool="equity_score_union",
        search_depth2_allocator="wide_paired_sequential_halving",
        decision_trace=True,
    )
    move = agent.choose(view)
    assert move is not None
    assert agent.last_stats is not None


def test_macondo_search_agent_builder_preserves_cached_equity_rank_flag():
    assert _search_agent(1).search_cached_equity_rank_keys is True
    assert _search_agent(1, search_cached_equity_rank_keys=False).search_cached_equity_rank_keys is False


def test_native_search_entrypoints_reject_zero_candidate_support():
    native = pytest.importorskip("scrabble_native")
    with pytest.raises(ValueError, match="candidates must be at least 1"):
        native.search_choose(bytes(225), [], [], [], 0, 0, 0, 4, False, random.Random(0))
    with pytest.raises(ValueError, match="candidates must be at least 1"):
        native.search_choose_depth2(
            bytes(225), [], [], [], 0, 0, 0, 4, 1.0, False, random.Random(0)
        )


def test_leave_preferences_are_the_placeholder_model():
    assert leave_value(["?"]) > leave_value(["Z"])
    assert leave_value(["Q", "U"]) > leave_value(["Q", "A"])
    assert leave_value(list("AEIOU")) < leave_value(list("AEIRST"))


def test_opening_a_triple_word_is_penalised():
    penalty = exposure_penalty(Board(), [Placement(0, 1, "A", False)])
    assert penalty == 3.0


def test_greedy_takes_the_highest_score_and_heuristic_takes_max_equity():
    game = Game.new(WORDS, seed=0)
    game.racks[0] = [Tile(letter) for letter in "ATE"]
    # Keep the removed tiles somewhere so the 100-tile invariant still holds.
    displaced = []
    while len(game.racks[0]) > 3:
        displaced.append(game.racks[0].pop())
    # The constructor above replaced the rack; rebuild from the original deal instead.
    game = Game.new(WORDS, seed=0)
    original = game.racks[0] + game.racks[1] + game.bag
    wanted = []
    for letter in "ATE":
        for index, tile in enumerate(original):
            if not tile.is_blank and tile.letter == letter:
                wanted.append(original.pop(index))
                break
    game.racks[0] = wanted
    game.racks[1] = original[:7]
    game.bag = original[7:]
    game.assert_tile_invariant()
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    greedy = GreedyAgent().choose(view)
    heuristic = HeuristicAgent().choose(view)
    assert greedy.score == max(move.score for move in plays)
    assert equity(view.board, view.rack, heuristic) == max(
        equity(view.board, view.rack, move) for move in plays
    )


def test_full_game_conserves_tiles_and_search_is_deterministic():
    game = Game.new(WORDS, seed=11)
    agent = RandomAgent(seed=3, mode="plays")
    steps = 0
    while not game.over and steps < 100:
        game.apply(agent.choose(game.public_view()))
        game.assert_tile_invariant()
        steps += 1
    assert game.over
    assert game.end_reason in ("playout", "six_zeros")

    fresh = Game.new(WORDS, seed=11)
    view = fresh.public_view()
    first = SearchAgent(seed=5, candidates=2, trials=2).choose(view)
    second = SearchAgent(seed=5, candidates=2, trials=2).choose(view)
    assert first.placement_key() == second.placement_key()
    assert first.kind == "play" or first.kind in ("pass", "exchange")
