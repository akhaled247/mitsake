"""EX-017 opt-in depth-2 rollout. Defaults stay on the depth-1 path."""

import copy
import random
import math
import time
from collections import Counter
from dataclasses import replace

import pytest

from scrabble_engine.agents import (
    SearchAgent,
    _depth2_trial_value,
    _draw_tiles,
    _candidate_adaptive_trials,
    _max_score_play,
    _opponent_reply_after_our_move,
    _rank_search_candidates,
    _tile_key,
    make_agent,
)
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, Game, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, generate_plays, generate_plays_best, pass_move
from scrabble_engine.rules import Placement
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.search_sampling import stable_candidate_id
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.native_bridge import native_rank_search_candidates
from scrabble_engine.tiles import Tile

WORDS = Lexicon(["AT", "TA", "AA", "ATE", "EAT", "TEA", "HAT", "CAT", "ACT", "THE", "HER", "HI"])


def test_total_decision_deadline_budget_accounting():
    agent = SearchAgent(rollout_depth=2, total_decision_deadline_ms=6000.0)
    assert agent._remaining_decision_budget_ms(6000.0, 6000.0, 0.0) == 6000.0
    assert agent._remaining_decision_budget_ms(6000.0, 6000.0, 2500.0) == 3500.0
    assert agent._remaining_decision_budget_ms(6000.0, 6000.0, 6000.0) == 0.0
    assert agent._remaining_decision_budget_ms(6000.0, 6000.0, 6100.0) == 0.0
    assert agent._remaining_decision_budget_ms(3000.0, 6000.0, 2500.0) == 3000.0
    assert agent._remaining_decision_budget_ms(3000.0, None, -1.0) == 3000.0
    assert agent._remaining_decision_budget_ms(6000.0, 6000.0, 0.0, 250.0) == 5750.0
    assert agent._remaining_decision_budget_ms(6000.0, 6000.0, 50.0, 250.0) == 5700.0
    assert agent._remaining_decision_budget_ms(6000.0, 6000.0, 0.0, 0.0) == 6000.0
    with pytest.raises(ValueError, match="total_decision_deadline_ms"):
        SearchAgent(total_decision_deadline_ms=6000.0, rollout_depth=1)
    with pytest.raises(ValueError, match="decision reserve"):
        SearchAgent(search_decision_deadline_reserve_ms=250.0)


def test_decision_deadline_reserve_reduces_only_internal_search_cap(monkeypatch):
    game = _playable_game()
    agent = SearchAgent(
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        total_decision_deadline_ms=6000.0,
        search_decision_deadline_reserve_ms=250.0,
    )
    seen_caps = []

    def choose_with_recorded_cap(view):
        seen_caps.append(agent.rollout_depth_ms_cap)
        return pass_move()

    monkeypatch.setattr(agent, "_choose_impl", choose_with_recorded_cap)
    agent.choose(game.public_view())
    assert len(seen_caps) == 1
    assert seen_caps[0] <= 5750.0
    assert agent.rollout_depth_ms_cap == 6000.0


def test_total_decision_deadline_is_enforced_by_rust_depth2_bridge(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=267,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=1.0,
        total_decision_deadline_ms=6000.0,
        candidate_pool="equity_score_union",
        exact_endgame=False,
    )
    move = agent.choose(game.public_view())
    assert move is not None
    assert agent.last_stats is not None
    diagnostics = agent.last_stats.to_dict()
    assert diagnostics["decision_deadline_overrun_ms"] >= 0.0
    assert diagnostics["decision_deadline_overrun_ms"] < 100.0
    assert diagnostics["depth2_cap_hit"] is True


@pytest.mark.parametrize("cap_ms", [6000.0, 0.001])
def test_m383_nested_search_timers_cover_native_and_capped_choices(monkeypatch, cap_ms):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=383,
        candidates=12,
        trials=12,
        rollout_depth=2,
        rollout_depth_ms_cap=cap_ms,
        candidate_pool="equity_score_union",
        search_depth2_allocator="paired_sequential_halving",
        exact_endgame=False,
    )
    assert agent.choose(game.public_view()) is not None
    assert agent.last_stats is not None
    stats = agent.last_stats
    assert len(stats.depth2_candidate_visits) == 12
    assert len(stats.depth2_candidate_root_ids) == 12
    assert all(math.isfinite(value) and value > 0.0 for value in (
        stats.root_movegen_ms,
        stats.native_search_call_ms,
        stats.full_decision_wall_ms,
    ))
    assert stats.root_movegen_ms <= stats.native_search_call_ms + 2.0
    assert stats.native_search_call_ms <= stats.full_decision_wall_ms + 2.0
    if cap_ms < 1.0:
        assert stats.depth2_cap_hit


def _playable_game() -> Game:
    for seed in range(40):
        game = Game.new(WORDS, seed=seed)
        if generate_plays(game.board, game.racks[0], WORDS):
            return game
    raise AssertionError("no seed produced a root play")


def test_equity4_score8_candidate_pool_membership_and_engine_paths(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    equity_rank = sorted(
        plays,
        key=lambda move: (equity(view.board, view.rack, move, lexicon_name=view.lexicon.name), move.score, tie_key(move)),
        reverse=True,
    )
    score_rank = sorted(plays, key=lambda move: (move.score, tie_key(move)), reverse=True)
    expected = {stable_candidate_id(move) for move in equity_rank[:4] + score_rank[:8]}
    assert {stable_candidate_id(move) for move in score_rank[:8]} - {
        stable_candidate_id(move) for move in equity_rank[:4]
    }
    assert len({move.score for move in plays}) < len(plays)  # tied scores are common
    ranked = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity4_score8"
    )
    assert {stable_candidate_id(move) for move in ranked} == expected
    assert len(ranked) <= 12
    assert ranked == sorted(
        ranked,
        key=lambda move: (
            equity(view.board, view.rack, move, lexicon_name=view.lexicon.name),
            move.score,
            tie_key(move),
        ),
        reverse=True,
    )
    blank_view = replace(view, rack=view.rack[:-1] + (Tile("?", True),))
    blank_plays = generate_plays(blank_view.board, blank_view.rack, blank_view.lexicon)
    blank_ranked = _rank_search_candidates(
        blank_plays, blank_view, candidates=12, candidate_pool="equity4_score8"
    )
    assert {stable_candidate_id(move) for move in blank_ranked} == {
        stable_candidate_id(move)
        for move in sorted(
            blank_plays,
            key=lambda move: (equity(blank_view.board, blank_view.rack, move, lexicon_name=blank_view.lexicon.name), move.score, tie_key(move)),
            reverse=True,
        )[:4]
        + sorted(blank_plays, key=lambda move: (move.score, tie_key(move)), reverse=True)[:8]
    }
    short_view = replace(view, rack=tuple(Tile("Z") for _ in range(7)))
    short_plays = generate_plays(short_view.board, short_view.rack, short_view.lexicon)
    assert len(short_plays) < 12
    assert _rank_search_candidates(
        short_plays, short_view, candidates=12, candidate_pool="equity4_score8"
    ) == []
    legacy = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity_score_union"
    )
    legacy_expected = {
        stable_candidate_id(move) for move in equity_rank[:12] + score_rank[:12]
    }
    assert {stable_candidate_id(move) for move in legacy} == legacy_expected
    assert SearchAgent(
        candidates=12, trials=1, rollout_depth=2, exact_endgame=False,
        candidate_pool="equity4_score8", rollout_depth_ms_cap=1e9,
    ).candidate_pool == "equity4_score8"
    rust_ranked = native_rank_search_candidates(
        view, candidates=12, candidate_pool="equity4_score8"
    )
    expected_ids = [stable_candidate_id(move) for move in ranked]
    assert [stable_candidate_id(move) for move in rust_ranked] == expected_ids

    observed = []
    original_ranker = _rank_search_candidates

    def recording_ranker(*args, **kwargs):
        result = original_ranker(*args, **kwargs)
        observed.append([stable_candidate_id(move) for move in result])
        return result

    monkeypatch.setattr("scrabble_engine.agents._rank_search_candidates", recording_ranker)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_agent = SearchAgent(
        seed=17, candidates=12, trials=1, rollout_depth=2, exact_endgame=False,
        candidate_pool="equity4_score8", rollout_depth_ms_cap=1e9,
    )
    rust_move = rust_agent.choose(view)
    copy.deepcopy(game).apply(rust_move)
    monkeypatch.setattr("scrabble_engine.agents.rust_engine_enabled", lambda: False)
    python_agent = SearchAgent(
        seed=17, candidates=12, trials=1, rollout_depth=2, exact_endgame=False,
        candidate_pool="equity4_score8", rollout_depth_ms_cap=1e9,
    )
    python_move = python_agent.choose(view)
    copy.deepcopy(game).apply(python_move)
    assert observed == [expected_ids]


def test_equity4_score8_budget96_preserves_pool_and_requested_call_budget(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    fixed = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity4_score8"
    )
    adaptive = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool="equity4_score8_budget96"
    )
    assert [stable_candidate_id(m) for m in adaptive] == [
        stable_candidate_id(m) for m in fixed
    ]
    for roots in range(1, 13):
        per_root = _candidate_adaptive_trials(
            "equity4_score8_budget96", 12, 8, roots
        )
        assert roots * per_root >= 96
        assert roots * per_root <= 96 + roots - 1
        assert _candidate_adaptive_trials("equity4_score8", 12, 8, roots) == 8

    monkeypatch.setattr("scrabble_engine.agents.rust_engine_enabled", lambda: False)
    agent = SearchAgent(
        seed=29, candidates=12, trials=8, rollout_depth=2, exact_endgame=False,
        candidate_pool="equity4_score8_budget96", rollout_depth_ms_cap=1e9,
    )
    move = agent.choose(view)
    copy.deepcopy(game).apply(move)
    stats = agent.last_stats
    assert stats is not None
    assert stats.depth2_candidate_visits == [
        _candidate_adaptive_trials(
            "equity4_score8_budget96", 12, 8, len(adaptive)
        )
    ] * len(adaptive)
    assert stats.depth2_trials_full == sum(stats.depth2_candidate_visits)


@pytest.mark.parametrize(
    ("candidate_pool", "baseline_pool"),
    [
        ("equity4_score8_capfill", "equity4_score8_budget96"),
        ("equity_score_union_capfill", "equity_score_union"),
    ],
)
def test_capfill_python_uses_actual_balanced_visits(monkeypatch, candidate_pool, baseline_pool):
    game = _playable_game()
    view = game.public_view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    fixed = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool=baseline_pool
    )
    capfill = _rank_search_candidates(
        plays, view, candidates=12, candidate_pool=candidate_pool
    )
    assert [stable_candidate_id(m) for m in capfill] == [
        stable_candidate_id(m) for m in fixed
    ]
    monkeypatch.setattr("scrabble_engine.agents.rust_engine_enabled", lambda: False)
    agent = SearchAgent(
        seed=30, candidates=12, trials=8, rollout_depth=2, exact_endgame=False,
        candidate_pool=candidate_pool, rollout_depth_ms_cap=150.0,
    )
    move = agent.choose(view)
    copy.deepcopy(game).apply(move)
    stats = agent.last_stats
    assert stats is not None
    assert move in capfill
    assert len(stats.depth2_candidate_visits) == len(capfill)
    assert sum(stats.depth2_candidate_visits) > 0
    assert max(stats.depth2_candidate_visits) - min(stats.depth2_candidate_visits) <= 1
    assert sum(stats.depth2_candidate_visits) == (
        stats.depth2_trials_full + stats.depth2_trials_fallback_depth1
    )


def _view(board, rack, lexicon, unseen, *, bag_count, opponent_rack_size):
    return PublicView(
        board=board,
        rack=tuple(rack),
        unseen=unseen,
        opponent_rack_size=opponent_rack_size,
        bag_count=bag_count,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def test_depth_defaults_and_rejected_combinations():
    agent = SearchAgent()
    assert agent.rollout_depth == 1
    assert agent.rollout_depth_ms_cap == 2500.0
    assert make_agent("search").rollout_depth == 1
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=3)
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, rollout_utility="equity_minus_reply_score")
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, reply_eval="max_equity")
    rave_agent = SearchAgent(
        candidates=12,
        trials=8,
        rollout_depth=2,
        candidate_pool="equity_score_union",
        search_depth2_rave_rack_leave=True,
    )
    assert rave_agent.search_depth2_rave_rack_leave is True
    with pytest.raises(ValueError):
        SearchAgent(search_depth2_rave_rack_leave=True)
    assert SearchAgent(rollout_depth=2, search_clock_policy="branch_complexity").search_clock_policy == "branch_complexity"


def test_move_stability_clock_requires_and_accepts_registered_court():
    agent = SearchAgent(
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        candidate_pool="equity_score_union",
        search_clock_policy="move_stability",
    )
    assert agent.search_clock_policy == "move_stability"
    with pytest.raises(ValueError, match="serial 12x64, 6000 ms"):
        SearchAgent(
            candidates=12,
            trials=8,
            rollout_depth=2,
            candidate_pool="equity_score_union",
            search_clock_policy="move_stability",
        )


def test_move_stability_clock_runs_native_rounds_and_reports_diagnostics(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=277,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        candidate_pool="equity_score_union",
        search_clock_policy="move_stability",
    )
    move = agent.choose(_playable_game().public_view())
    assert move is not None
    assert agent.last_stats is not None
    diagnostics = agent.last_stats.to_dict()
    assert 0 < diagnostics["move_stability_rounds"] <= 16
    assert diagnostics["move_stability_leader_changes"] >= 0


def test_despot_bound_guidance_requires_the_frozen_policy_court():
    agent = SearchAgent(
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=500,
        candidate_pool="equity_score_union",
        depth2_objective="despot_bound",
    )
    assert agent.depth2_objective == "despot_bound"
    with pytest.raises(ValueError, match="DESPOT objectives"):
        SearchAgent(
            candidates=12,
            trials=64,
            rollout_depth=2,
            candidate_pool="equity_score_union",
            depth2_objective="despot_bound",
            search_clock_policy="branch_complexity",
        )


def test_despot_bound_guidance_requires_the_frozen_policy_court_in_rust(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=50,
        candidate_pool="equity_score_union",
        depth2_objective="despot_bound",
    )
    game = _playable_game()
    agent.choose(game.public_view(0))
    diagnostics = agent.last_stats.to_dict()
    assert "despot_bound_gap" in diagnostics
    assert "despot_bound_expansions" in diagnostics


def test_rave_rack_leave_uses_rust_depth2_bridge(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=23,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=50,
        candidate_pool="equity_score_union",
        search_depth2_rave_rack_leave=True,
    )
    move = agent.choose(game.public_view())
    assert move is not None
    assert agent.last_stats is not None
    assert agent.last_stats.rave_shared_roots >= 0
    with pytest.raises(ValueError):
        SearchAgent(search_clock_policy="branch_complexity")


def test_parallel_rollouts_use_four_native_workers(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=238,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=500,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
    )
    assert agent.search_parallel_rollouts is True
    move = agent.choose(_playable_game().public_view())
    assert move is not None
    assert agent.last_stats is not None
    assert len(agent.last_stats.parallel_worker_jobs) == 4
    assert sum(agent.last_stats.parallel_worker_jobs) == agent.last_stats.depth2_trials_full
    with pytest.raises(ValueError, match="frozen EX-182"):
        SearchAgent(search_parallel_rollouts=True)


@pytest.mark.parametrize("root_policy", ["fixed", "wu_uct"])
def test_parallel_root_policies_share_exact_12_root_768_job_budget(monkeypatch, root_policy):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=272,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=500,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
        search_parallel_root_policy=root_policy,
    )
    assert agent.choose(_playable_game().public_view()) is not None
    stats = agent.last_stats
    assert stats is not None
    assert len(stats.parallel_root_visits) == 12
    assert sum(stats.parallel_root_visits) == 768
    assert stats.parallel_root_peak_in_flight == 4
    assert sum(stats.parallel_worker_jobs) + stats.depth2_trials_fallback_depth1 == 768


def test_top_two_thompson_accepts_only_registered_24_by_32_court(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=273,
        candidates=24,
        trials=32,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
        search_parallel_root_policy="top_two_thompson",
    )
    move = agent.choose(_playable_game().public_view())
    assert move is not None
    stats = agent.last_stats
    assert stats is not None
    assert len(stats.parallel_root_visits) == 24
    assert sum(stats.parallel_root_visits) == 768
    assert all(8 <= visits <= 64 for visits in stats.parallel_root_visits)
    assert sum(stats.parallel_worker_jobs) + stats.depth2_trials_fallback_depth1 == 768
    with pytest.raises(ValueError, match="24x32"):
        SearchAgent(
            candidates=12,
            trials=64,
            rollout_depth=2,
            candidate_pool="equity_score_union",
            search_parallel_rollouts=True,
            search_parallel_root_policy="top_two_thompson",
        )


def test_parallel_root_movegen_uses_fixed_parallel_court(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=274,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=500,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
        search_parallel_root_policy="fixed",
        search_parallel_root_movegen=True,
    )
    assert agent.choose(_playable_game().public_view()) is not None
    assert agent.last_stats is not None
    assert agent.last_stats.root_gen_seconds > 0
    assert len(agent.last_stats.parallel_worker_jobs) == 4
    with pytest.raises(ValueError, match="parallel root movegen"):
        SearchAgent(search_parallel_root_movegen=True)


def test_depth2_movegen_context_cache_reuses_board_only_context(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=245,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=1000,
        candidate_pool="equity_score_union",
        search_depth2_movegen_context_cache=True,
    )
    move = agent.choose(_playable_game().public_view())
    assert move is not None
    assert agent.last_stats is not None
    assert agent.last_stats.depth2_movegen_contexts_built > 0
    assert agent.last_stats.depth2_movegen_contexts_reused > 0
    assert agent.search_depth2_movegen_context_cache is True
    with pytest.raises(ValueError, match="serial depth-2"):
        SearchAgent(search_depth2_movegen_context_cache=True)


def test_antithetic_rack_pairs_preserve_eight_trial_accounting(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=239,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=500,
        candidate_pool="equity_score_union",
        search_antithetic_rack_pairs=True,
    )
    assert agent.search_antithetic_rack_pairs is True
    move = agent.choose(_playable_game().public_view())
    assert move is not None
    assert agent.last_stats is not None
    assert agent.last_stats.antithetic_pair_count == 48
    assert agent.last_stats.parallel_worker_jobs == []
    assert agent.last_stats.depth2_trials_full + agent.last_stats.depth2_trials_fallback_depth1 == 96
    with pytest.raises(ValueError, match="serial frozen EX-182"):
        SearchAgent(search_antithetic_rack_pairs=True)


def test_complete_game_rollouts_return_terminal_spreads_and_diagnostics(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    view = replace(game.public_view(), scores=(200, -200))
    agent = SearchAgent(
        seed=240,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_complete_game_rollouts=True,
    )
    move = agent.choose(view)
    assert move is not None
    stats = agent.last_stats
    assert stats is not None
    assert stats.full_game_rollout_decisions == (
        stats.full_game_rollouts_completed + stats.full_game_rollouts_incomplete
    )
    assert stats.full_game_rollouts_completed > 0
    terminal_mean = stats.to_dict()["full_game_rollout_mean_spread"]
    assert terminal_mean is not None
    # The determinized terminal value includes the public root score margin.
    assert terminal_mean > 0
    assert stats.full_game_rollout_elapsed_ms >= 0
    with pytest.raises(ValueError, match="registered EX-240 court"):
        SearchAgent(
            candidates=12,
            trials=8,
            rollout_depth=2,
            rollout_depth_ms_cap=6001.0,
            candidate_pool="equity_score_union",
            search_complete_game_rollouts=True,
        )


def test_mccfr_rack_response_is_opt_in_legal_and_reports_strategy(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=241,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_depth2_mccfr_rack_response=True,
    )
    move = agent.choose(game.public_view())
    assert move is not None
    assert move in generate_plays(game.board, game.racks[0], WORDS)
    stats = agent.last_stats
    assert stats is not None
    assert stats.mccfr_iterations > 0
    assert len(stats.mccfr_root_strategy) == 12
    assert sum(stats.mccfr_root_strategy) == pytest.approx(1.0)
    assert stats.mccfr_root_entropy >= 0.0
    assert stats.mccfr_response_visits > 0
    assert stats.mccfr_information_sets > 0
    assert stats.mccfr_fallback is False

    with pytest.raises(ValueError, match="registered EX-241 court"):
        SearchAgent(rollout_depth=2, search_depth2_mccfr_rack_response=True)


def test_mccfr_rack_response_does_not_read_actual_hidden_rack(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    first_view = game.public_view()
    other_rack = list(game.racks[1])
    drawn = list(game.bag[: len(other_rack)])
    game.racks[1] = drawn
    game.bag[: len(other_rack)] = other_rack
    second_view = game.public_view()
    assert first_view.unseen == second_view.unseen
    assert first_view.rack == second_view.rack
    assert first_view.board.fingerprint() == second_view.board.fingerprint()
    assert first_view.scores == second_view.scores
    assert first_view.bag_count == second_view.bag_count

    kwargs = dict(
        seed=242,
        candidates=12,
        trials=1,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_depth2_mccfr_rack_response=True,
    )
    first_move = SearchAgent(**kwargs).choose(first_view)
    second_move = SearchAgent(**kwargs).choose(second_view)
    assert first_move == second_move


def test_ismcts_rack_response_is_opt_in_legal_and_reports_information_set_stats(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=243,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_depth2_ismcts_rack_response=True,
    )
    move = agent.choose(game.public_view())
    assert move is not None
    assert move in generate_plays(game.board, game.racks[0], WORDS)
    stats = agent.last_stats
    assert stats is not None
    assert stats.ismcts_iterations > 0
    assert len(stats.ismcts_root_visits) == 12
    assert sum(stats.ismcts_root_visits) == stats.ismcts_iterations
    assert len(stats.ismcts_root_values) == 12
    assert stats.ismcts_root_entropy >= 0.0
    assert stats.ismcts_response_visits == stats.ismcts_iterations
    assert stats.ismcts_response_availability >= stats.ismcts_response_visits
    assert stats.ismcts_information_sets > 0
    assert stats.ismcts_sampled_rack_worlds > 0
    assert stats.ismcts_fallback is False

    with pytest.raises(ValueError, match="registered EX-242 court"):
        SearchAgent(rollout_depth=2, search_depth2_ismcts_rack_response=True)
    with pytest.raises(ValueError, match="registered EX-242 court"):
        SearchAgent(
            candidates=12,
            trials=8,
            rollout_depth=2,
            rollout_depth_ms_cap=6000.0,
            candidate_pool="equity_score_union",
            search_depth2_ismcts_rack_response=True,
        )


def test_ismcts_rack_response_does_not_read_actual_hidden_rack(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    first_view = game.public_view()
    other_rack = list(game.racks[1])
    drawn = list(game.bag[: len(other_rack)])
    game.racks[1] = drawn
    game.bag[: len(other_rack)] = other_rack
    second_view = game.public_view()
    assert first_view.unseen == second_view.unseen
    assert first_view.rack == second_view.rack
    assert first_view.board.fingerprint() == second_view.board.fingerprint()
    assert first_view.scores == second_view.scores
    assert first_view.bag_count == second_view.bag_count

    kwargs = dict(
        seed=244,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_depth2_ismcts_rack_response=True,
    )
    first_move = SearchAgent(**kwargs).choose(first_view)
    second_move = SearchAgent(**kwargs).choose(second_view)
    assert first_move == second_move


def test_bingo_quiescence_requires_frozen_ex182_depth2_court():
    agent = SearchAgent(
        rollout_depth=2, candidates=12, trials=8,
        candidate_pool="equity_score_union", bingo_quiescence_extension=True,
    )
    assert agent.bingo_quiescence_extension
    with pytest.raises(ValueError, match="EX-182"):
        SearchAgent(rollout_depth=2, bingo_quiescence_extension=True)


def test_predictive_bingo_threat_extension_requires_preregistered_ex261_court():
    kwargs = dict(
        rollout_depth=2,
        candidates=12,
        trials=48,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        opponent_rack_model="draw_conditioned_observed_play",
        search_depth2_allocator="uniform_total",
    )
    control = SearchAgent(**kwargs)
    assert not control.bingo_threat_extension
    treatment = SearchAgent(**kwargs, bingo_threat_extension=True)
    assert treatment.bingo_threat_extension
    with pytest.raises(ValueError, match="EX-261"):
        SearchAgent(**{**kwargs, "rollout_depth_ms_cap": 5000.0}, bingo_threat_extension=True)


def test_predictive_bingo_threat_extension_accepts_opening_prior_without_posterior(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = Game.new(WORDS, seed=261)
    agent = SearchAgent(
        seed=261,
        candidates=12,
        trials=48,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        opponent_rack_model="draw_conditioned_observed_play",
        search_depth2_allocator="uniform_total",
        bingo_threat_extension=True,
    )
    assert agent.choose(game.public_view()).kind == "play"
    assert agent.last_stats is not None


def test_lead_flip_extension_requires_frozen_ex265_court():
    kwargs = dict(
        rollout_depth=2,
        candidates=12,
        trials=48,
        rollout_depth_ms_cap=6000.0,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity_score_union",
    )
    control = SearchAgent(**kwargs)
    assert not control.lead_flip_extension
    treatment = SearchAgent(**kwargs, lead_flip_extension=True)
    assert treatment.lead_flip_extension
    with pytest.raises(ValueError, match="EX-265"):
        SearchAgent(**{**kwargs, "trials": 64}, lead_flip_extension=True)


def test_lead_flip_extension_exposes_activation_diagnostic(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = Game.new(WORDS, seed=2)
    game.scores = [0, 8]
    agent = SearchAgent(
        seed=2,
        candidates=12,
        trials=48,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        lead_flip_extension=True,
    )
    assert agent.choose(game.public_view()).kind == "play"
    assert agent.last_stats is not None
    assert agent.last_stats.lead_flip_extension_trials > 0


def test_branch_complexity_clock_policy_reports_bounded_native_cap(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=227,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1000.0,
        exact_endgame=False,
        search_clock_policy="branch_complexity",
    )
    move = agent.choose(game.public_view())
    assert move.kind == "play"
    assert agent.last_stats is not None
    assert 500.0 <= agent.last_stats.depth2_effective_cap_ms <= 1500.0
    assert agent.cumulative_effective_caps_ms == [agent.last_stats.depth2_effective_cap_ms]


def test_puct_root_allocator_tracks_bounded_visits(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=228, candidates=12, trials=8, rollout_depth=2,
        rollout_depth_ms_cap=60000.0, exact_endgame=False,
        candidate_pool="equity_score_union", search_depth2_allocator="puct_root",
    )
    assert agent.choose(game.public_view()).kind == "play"
    visits = agent.last_stats.depth2_candidate_visits
    assert visits
    assert len(visits) <= 12
    assert all(count >= 1 for count in visits)
    assert sum(visits) <= 96


def test_puct_root_rejects_non_preregistered_court():
    with pytest.raises(ValueError, match="EX-228"):
        SearchAgent(rollout_depth=2, candidates=4, trials=2, search_depth2_allocator="puct_root")


@pytest.mark.parametrize("allocator", ["ucbv_root", "uniform_total"])
def test_ex260_allocator_respects_fixed_root_and_total_trial_budgets(monkeypatch, allocator):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=260,
        candidates=12,
        trials=48,
        rollout_depth=2,
        rollout_depth_ms_cap=5000.0,
        exact_endgame_tile_threshold=6,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        opponent_rack_model="draw_conditioned_observed_play",
        search_depth2_allocator=allocator,
    )
    assert agent.choose(game.public_view()).kind == "play"
    visits = agent.last_stats.depth2_candidate_visits
    assert visits
    assert len(visits) <= 12
    assert sum(visits) <= 48
    if sum(visits) == 48:
        assert all(count >= 2 for count in visits)


def test_ex260_allocator_rejects_unregistered_compute_court():
    with pytest.raises(ValueError, match="EX-260"):
        SearchAgent(
            rollout_depth=2,
            candidates=12,
            trials=64,
            rollout_depth_ms_cap=6000.0,
            opponent_rack_model="draw_conditioned_observed_play",
            search_depth2_allocator="ucbv_root",
        )


def test_progressive_widening_runs_within_root_budget_and_reports_exposed_roots(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=233, candidates=12, trials=8, rollout_depth=2,
        rollout_depth_ms_cap=60000.0, exact_endgame=False,
        candidate_pool="equity_score_union", search_depth2_allocator="progressive_widening",
    )
    assert agent.choose(game.public_view()).kind == "play"
    stats = agent.last_stats
    assert stats is not None
    visits = stats.depth2_candidate_visits
    assert visits and len(visits) <= 12
    assert all(count >= 1 for count in visits)
    assert sum(visits) <= 96
    assert agent.max_depth2_active_roots == sum(count > 0 for count in visits)
    assert agent.cumulative_depth2_candidate_visits == visits


def test_m378_paired_sequential_halving_uses_exact_96_evaluation_budget(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=378,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=60000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        search_depth2_allocator="paired_sequential_halving",
    )
    assert agent.choose(game.public_view()).kind == "play"
    visits = agent.last_stats.depth2_candidate_visits
    assert len(visits) == 12
    assert sum(visits) == 96
    assert sorted(visits) == [2] * 6 + [6] * 3 + [14] + [26] * 2


def test_m378_paired_sequential_halving_rejects_other_budgets():
    with pytest.raises(ValueError, match="M-378"):
        SearchAgent(
            rollout_depth=2,
            candidates=12,
            trials=16,
            search_depth2_allocator="paired_sequential_halving",
        )


def test_m381_paired_sequential_halving_uses_exact_144_evaluation_budget(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=381, candidates=12, trials=12, rollout_depth=2,
        rollout_depth_ms_cap=60000.0, exact_endgame=False,
        candidate_pool="equity_score_union",
        search_depth2_allocator="paired_sequential_halving",
    )
    assert agent.choose(game.public_view()).kind == "play"
    stats = agent.last_stats
    assert stats is not None
    assert len(stats.depth2_candidate_root_ids) == 12
    assert len(set(stats.depth2_candidate_root_ids)) == 12
    assert sorted(stats.depth2_candidate_visits) == [3] * 6 + [9] * 3 + [21] + [39] * 2
    assert sum(stats.depth2_candidate_visits) == 144
    record = agent.depth2_decision_budget_records[-1]
    assert record["requested_calls"] == record["completed_full_calls"] == 144
    assert record["fallback_calls"] == 0
    assert not record["cap_hit"]


def test_m381_control_and_treatment_keep_same_roots_at_12_trial_treatment(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    roots = {}
    for allocator, trials in (("uniform_fixed12", 8), ("paired_sequential_halving", 12)):
        agent = SearchAgent(
            seed=381, candidates=12, trials=trials, rollout_depth=2,
            rollout_depth_ms_cap=60000.0, exact_endgame=False,
            candidate_pool="equity_score_union", search_depth2_allocator=allocator,
        )
        assert agent.choose(game.public_view()).kind == "play"
        roots[allocator] = list(agent.last_stats.depth2_candidate_root_ids)
    assert len(roots["uniform_fixed12"]) == 12
    assert roots["uniform_fixed12"] == roots["paired_sequential_halving"]


@pytest.mark.parametrize(
    ("allocator", "expected_visits"),
    [
        ("uniform_fixed12", [8] * 12),
        ("paired_sequential_halving", [2] * 6 + [6] * 3 + [14] + [26] * 2),
    ],
)
def test_m379_allocators_share_fixed_root_ids_and_exact_budget(monkeypatch, allocator, expected_visits):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=379, candidates=12, trials=8, rollout_depth=2,
        rollout_depth_ms_cap=60000.0, exact_endgame=False,
        candidate_pool="equity_score_union", search_depth2_allocator=allocator,
    )
    assert agent.choose(game.public_view()).kind == "play"
    stats = agent.last_stats
    assert stats is not None
    assert len(stats.depth2_candidate_root_ids) == 12
    assert len(set(stats.depth2_candidate_root_ids)) == 12
    assert sorted(stats.depth2_candidate_visits) == sorted(expected_visits)
    assert sum(stats.depth2_candidate_visits) == 96
    record = agent.depth2_decision_budget_records[-1]
    assert record["root_count"] == 12
    assert record["eligible"] is True
    assert record["root_ids"] == stats.depth2_candidate_root_ids
    assert record["requested_calls"] == 96
    assert record["completed_full_calls"] == 96
    assert record["fallback_calls"] == 0
    assert not record["cap_hit"]


def test_m379_control_and_treatment_freeze_the_same_stable_root_list(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    roots = {}
    for allocator in ("uniform_fixed12", "paired_sequential_halving"):
        agent = SearchAgent(
            seed=379, candidates=12, trials=8, rollout_depth=2,
            rollout_depth_ms_cap=60000.0, exact_endgame=False,
            candidate_pool="equity_score_union", search_depth2_allocator=allocator,
        )
        assert agent.choose(game.public_view()).kind == "play"
        roots[allocator] = list(agent.last_stats.depth2_candidate_root_ids)
    assert len(roots["uniform_fixed12"]) == 12
    assert roots["uniform_fixed12"] == roots["paired_sequential_halving"]


def test_m379_uniform_fixed12_rejects_other_budgets():
    with pytest.raises(ValueError, match="M-379"):
        SearchAgent(
            rollout_depth=2,
            candidates=12,
            trials=16,
            search_depth2_allocator="uniform_fixed12",
        )


def test_board_bingo_stratified_uses_frozen_court_and_reports_support(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=234, candidates=12, trials=8, rollout_depth=2,
        rollout_depth_ms_cap=60000.0, exact_endgame=False,
        candidate_pool="equity_score_union", depth2_rack_sampling="board_bingo_stratified",
    )
    assert agent.choose(game.public_view()).kind == "play"
    stats = agent.last_stats
    assert stats is not None
    assert len(stats.board_bingo_probabilities) > 0
    assert all(0.0 <= probability <= 1.0 for probability in stats.board_bingo_probabilities)
    assert stats.board_bingo_support_fallbacks >= 0
    assert stats.board_bingo_stratum_trials >= 0


def test_board_bingo_stratified_rejects_non_ex182_court():
    with pytest.raises(ValueError, match="EX-182"):
        SearchAgent(
            rollout_depth=2, candidates=12, trials=4,
            candidate_pool="equity_score_union", depth2_rack_sampling="board_bingo_stratified",
        )


def test_board_bingo_strata_combine_with_parallel_64_trial_court(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=270, candidates=12, trials=64, rollout_depth=2,
        rollout_depth_ms_cap=60000.0, exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_rack_sampling="board_bingo_stratified",
        search_parallel_rollouts=True,
    )
    assert agent.choose(game.public_view()).kind == "play"
    stats = agent.last_stats
    assert stats is not None
    assert len(stats.parallel_worker_jobs) == 4
    assert sum(stats.parallel_worker_jobs) == stats.depth2_trials_full
    assert stats.board_bingo_probabilities
    assert stats.board_bingo_stratum_trials >= 0
    with pytest.raises(ValueError, match="even trial count"):
        SearchAgent(
            rollout_depth=2, candidates=12, trials=9,
            candidate_pool="equity_score_union",
            depth2_rack_sampling="board_bingo_stratified",
            search_parallel_rollouts=True,
        )


def test_rack_point_control_variate_parallel_rollouts_report_variance(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    game = _playable_game()
    agent = SearchAgent(
        seed=271, candidates=12, trials=64, rollout_depth=2,
        rollout_depth_ms_cap=60000.0, exact_endgame=False,
        candidate_pool="equity_score_union", search_parallel_rollouts=True,
        search_rack_point_control_variate=True,
    )
    assert agent.choose(game.public_view()).kind == "play"
    stats = agent.last_stats
    assert stats is not None
    assert stats.rack_point_cv_samples > 0
    assert stats.rack_point_cv_raw_variance >= 0.0
    assert stats.rack_point_cv_adjusted_variance >= 0.0
    assert math.isfinite(stats.rack_point_cv_covariance)
    with pytest.raises(ValueError, match="requires search_parallel_rollouts"):
        SearchAgent(search_rack_point_control_variate=True)
    with pytest.raises(ValueError, match="uniform rack sampling"):
        SearchAgent(
            rollout_depth=2, candidates=12, trials=64,
            candidate_pool="equity_score_union", search_parallel_rollouts=True,
            search_rack_point_control_variate=True,
            depth2_rack_sampling="board_bingo_stratified",
        )


def test_depth1_matches_explicit_depth1_and_skips_counter_generation():
    game = _playable_game()
    view = game.public_view()
    kwargs = dict(seed=5, candidates=2, trials=2, exact_endgame=False)
    first = SearchAgent(**kwargs)
    second = SearchAgent(**kwargs, rollout_depth=1)
    assert first.choose(view) == second.choose(view)
    stats = first.last_stats
    assert stats is not None
    assert stats.root_generations == 1
    assert stats.simulations >= 2
    assert stats.opponent_reply_max_score_calls == stats.simulations
    assert stats.opponent_reply_generations == stats.simulations
    assert stats.opponent_reply_play_generations == 0
    assert stats.our_counter_generations == 0
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == 0
    assert stats.depth2_cap_hit is False


def test_depth2_trial_value_is_score_minus_reply_plus_counter_plus_leave(monkeypatch):
    board = Board()
    board.place(7, 7, Tile("A"))
    lexicon = Lexicon(["AT"])
    unseen = Counter({"S": 1})
    view = _view(
        board,
        [Tile("T"), Tile("E")],
        lexicon,
        unseen,
        bag_count=0,
        opponent_rack_size=1,
    )
    move = Move(
        kind="play",
        placements=(Placement(7, 8, "T", False),),
        score=10,
        main_word="AT",
        direction="H",
        row=7,
        col=7,
    )
    opponent = Move(
        kind="play",
        placements=(Placement(7, 6, "S", False),),
        score=4,
        main_word="SA",
        direction="H",
        row=7,
        col=6,
    )
    weaker = Move(
        kind="play",
        placements=(Placement(8, 7, "S", False),),
        score=3,
        main_word="AS",
        direction="V",
        row=7,
        col=7,
    )
    counter = Move(
        kind="play",
        placements=(Placement(7, 9, "E", False),),
        score=5,
        main_word="ATE",
        direction="H",
        row=7,
        col=7,
    )

    def fake_plays(_board, rack, _lexicon):
        keys = tuple(_tile_key(tile) for tile in rack)
        if keys == ("S",):
            return [weaker, opponent]
        if keys == ("E",):
            return [counter]
        return []

    monkeypatch.setattr("scrabble_engine.agents.generate_plays", fake_plays)
    after = board.copy()
    after.place(7, 8, Tile("T"))
    stats = SearchStats(candidates=1, trials=1)
    before = unseen.copy()
    value, completed = _depth2_trial_value(
        view,
        move,
        after,
        [Tile("S")],
        random.Random(0),
        stats,
        started=time.perf_counter(),
        cap_ms=1e9,
    )
    assert completed is True
    assert value == 10 - 4 + 5 + 0
    assert unseen == before
    assert stats.opponent_reply_play_generations == 1
    assert stats.our_counter_generations == 1
    assert stats.opponent_reply_max_score_calls == 0


@pytest.mark.parametrize("reply_eval", ["max_score", "equity_softmax_all"])
def test_no_legal_reply_scores_zero_and_keeps_board(monkeypatch, reply_eval):
    board = Board()
    lexicon = Lexicon(["AT"])
    view = _view(board, [Tile("A")], lexicon, Counter({"Z": 1}), bag_count=0, opponent_rack_size=1)
    move = Move(
        kind="play",
        placements=(Placement(7, 7, "A", False),),
        score=8,
        main_word="A",
        direction="H",
        row=7,
        col=7,
    )
    monkeypatch.setattr("scrabble_engine.agents.generate_plays", lambda *_args: [])
    value, completed = _depth2_trial_value(
        view,
        move,
        board.copy(),
        [Tile("Z")],
        random.Random(0),
        SearchStats(),
        started=time.perf_counter(),
        cap_ms=1e9,
        reply_eval=reply_eval,
    )
    assert completed is True
    assert value == 8


def test_full_support_equity_softmax_reply_samples_all_legal_plays(monkeypatch):
    from scrabble_engine import agents

    lexicon = Lexicon(["AT"])
    plays = [
        Move(kind="play", score=score, main_word=word, direction="H", row=i, col=0)
        for i, (word, score) in enumerate((("AT", 10), ("TA", 8), ("AA", 6), ("ATE", 4)))
    ]
    values = {play.main_word: float(12 - 4 * i) for i, play in enumerate(plays)}
    monkeypatch.setattr(agents, "generate_plays", lambda *_args: list(plays))
    monkeypatch.setattr(
        agents, "equity", lambda _board, _rack, play, **_kwargs: values[play.main_word]
    )
    selected = []
    for seed in range(256):
        reply, score = _opponent_reply_after_our_move(
            None, [Tile("A")], lexicon, reply_eval="equity_softmax_all",
            rng=random.Random(seed), stats=SearchStats(),
        )
        assert reply in plays
        assert score == reply.score
        selected.append(reply.main_word)
    assert set(selected) == {play.main_word for play in plays}
    first, _ = _opponent_reply_after_our_move(
        None, [Tile("A")], lexicon, reply_eval="equity_softmax_all",
        rng=random.Random(17), stats=SearchStats(),
    )
    repeated, _ = _opponent_reply_after_our_move(
        None, [Tile("A")], lexicon, reply_eval="equity_softmax_all",
        rng=random.Random(17), stats=SearchStats(),
    )
    assert first == repeated


def test_simulated_reply_prefers_higher_score_then_tie_key():
    low = Move(kind="play", score=4, main_word="AS", direction="H", row=1, col=1)
    high = Move(kind="play", score=4, main_word="SA", direction="H", row=1, col=1)
    weaker = Move(kind="play", score=3, main_word="ZZ", direction="H", row=0, col=0)
    assert _max_score_play([low, weaker, high]).main_word == "SA"


def test_draw_conserves_multiset_including_blanks():
    bag = Counter({"A": 2, "?": 1, "B": 1})
    original = bag.copy()
    drawn = _draw_tiles(bag, 3, random.Random(1))
    got = Counter(_tile_key(tile) for tile in drawn)
    assert sum(got.values()) == 3
    assert bag + got == original


def test_full_depth2_counts_and_does_not_mutate_unseen():
    game = _playable_game()
    view = game.public_view()
    before = view.unseen.copy()
    agent = SearchAgent(
        seed=1,
        candidates=2,
        trials=1,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=1e9,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert view.unseen == before
    assert stats.root_generations == 1
    assert stats.simulations >= 1
    assert stats.depth2_trials_full == stats.simulations
    assert stats.depth2_trials_fallback_depth1 == 0
    assert stats.opponent_reply_play_generations == stats.simulations
    assert stats.our_counter_generations == stats.simulations
    assert stats.opponent_reply_max_score_calls == 0
    assert stats.depth2_cap_hit is False
    assert agent.cumulative_depth2_trials_full == stats.simulations


def test_illegal_sample_falls_back_without_depth2_generation(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    monkeypatch.setattr("scrabble_engine.agents._sample_tiles", lambda *_args: [Tile("Z")])
    agent = SearchAgent(
        seed=0,
        candidates=2,
        trials=2,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=1e9,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert stats.simulations >= 2
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == stats.simulations
    assert stats.opponent_reply_play_generations == 0
    assert stats.our_counter_generations == 0
    assert stats.opponent_reply_max_score_calls == stats.simulations
    assert stats.depth2_cap_hit is False


def test_cap_before_rollout_matches_depth1_for_one_candidate(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    clock = {"t": 0.0}

    def perf():
        clock["t"] += 0.01
        return clock["t"]

    monkeypatch.setattr("scrabble_engine.agents.time.perf_counter", perf)
    kwargs = dict(seed=9, candidates=1, trials=2, exact_endgame=False)
    depth2 = SearchAgent(**kwargs, rollout_depth=2, rollout_depth_ms_cap=0)
    depth1 = SearchAgent(**kwargs, rollout_depth=1)
    assert depth2.choose(view) == depth1.choose(view)
    stats = depth2.last_stats
    assert stats is not None
    assert stats.depth2_cap_hit is True
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == 2
    assert stats.opponent_reply_play_generations == 0
    assert stats.our_counter_generations == 0
    assert stats.opponent_reply_max_score_calls == 2


def test_cap_during_depth2_discards_partial_and_stops_later_trials(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    clock = {"t": 0.0}
    calls = {"n": 0}
    real = generate_plays_best

    def perf():
        return clock["t"]

    def wrapped(board, rack, lexicon):
        calls["n"] += 1
        if calls["n"] > 1:
            clock["t"] = 10.0
        return real(board, rack, lexicon)

    monkeypatch.setattr("scrabble_engine.agents.time.perf_counter", perf)
    monkeypatch.setattr("scrabble_engine.agents.generate_plays_best", wrapped)
    agent = SearchAgent(
        seed=3,
        candidates=1,
        trials=2,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=2500,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert calls["n"] == 2
    assert stats.depth2_cap_hit is True
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == 2
    assert stats.opponent_reply_play_generations == 1
    assert stats.our_counter_generations == 1
    assert stats.opponent_reply_max_score_calls == 2


def test_depth2_exception_falls_back_and_does_not_retry(monkeypatch):
    game = _playable_game()
    view = game.public_view()
    calls = {"n": 0}
    real = generate_plays_best

    def wrapped(board, rack, lexicon):
        calls["n"] += 1
        if calls["n"] > 1:
            raise RuntimeError("boom")
        return real(board, rack, lexicon)

    monkeypatch.setattr("scrabble_engine.agents.generate_plays_best", wrapped)
    agent = SearchAgent(
        seed=4,
        candidates=1,
        trials=2,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=1e9,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert calls["n"] == 2
    assert stats.depth2_cap_hit is True
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == 2
    assert stats.opponent_reply_play_generations == 1
    assert stats.our_counter_generations == 0
    assert stats.opponent_reply_max_score_calls == 2


def test_incremental_cross_masks_is_opt_in_for_ex182_court():
    agent = SearchAgent(
        rollout_depth=2,
        candidates=12,
        trials=8,
        candidate_pool="equity_score_union",
        incremental_cross_masks=True,
    )
    assert agent.incremental_cross_masks
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, incremental_cross_masks=True)


def test_progressive_widening_allocator_requires_ex182_court():
    agent = SearchAgent(
        rollout_depth=2,
        candidates=12,
        trials=8,
        candidate_pool="equity_score_union",
        search_depth2_allocator="progressive_widening",
    )
    assert agent.search_depth2_allocator == "progressive_widening"
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, search_depth2_allocator="progressive_widening")
