"""Tests for opt-in early/midgame same-rack board-change correction."""
from __future__ import annotations

import time
from functools import lru_cache

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates
from scrabble_engine.search_stats import SearchStats

pytest.importorskip("scrabble_native")


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    return lex


def _champion_kwargs(seed: int = 123):
    return dict(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


@lru_cache(maxsize=1)
def _early_midgame_view():
    lex = _lexicon()
    game = Game.new(lex, seed=992510002)
    for _ in range(3):
        view = game.public_view()
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        assert ranked
        game.apply(ranked[0])
    view = game.public_view()
    assert int(view.bag_count) >= 20
    return view


def test_early_same_rack_correction_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    kwargs = _champion_kwargs()
    agent = SearchAgent(
        **kwargs,
        early_rack_board_same_rack_correction=True,
        early_rack_board_correction_shrink=0.25,
        early_rack_board_min_bag=20,
        early_rack_board_worlds=4,
    )
    assert agent.early_rack_board_same_rack_correction is True
    assert agent.early_rack_board_correction_shrink == 0.25
    assert SearchAgent(**kwargs).early_rack_board_same_rack_correction is False
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            early_rack_board_same_rack_correction=True,
            early_rack_board_correction_shrink=1.5,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            early_rack_board_same_rack_correction=True,
            early_rack_board_trajectory_residual=True,
        )
    bad = _champion_kwargs()
    bad["reply_eval"] = "max_equity"
    with pytest.raises(ValueError):
        SearchAgent(**bad, early_rack_board_same_rack_correction=True)


def test_early_same_rack_correction_zero_shrink_parity(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _early_midgame_view()
    kwargs = _champion_kwargs(seed=51)
    base = SearchAgent(**kwargs)
    zero = SearchAgent(
        **kwargs,
        early_rack_board_same_rack_correction=True,
        early_rack_board_correction_shrink=0.0,
        early_rack_board_min_bag=20,
        early_rack_board_worlds=4,
    )
    base_move = base.choose(view)
    zero_move = zero.choose(view)
    assert zero_move.placement_key() == base_move.placement_key()
    assert zero.last_stats is not None
    assert zero.last_stats.early_same_rack_correction_eligible is False


def test_early_same_rack_correction_activation_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _early_midgame_view()
    kwargs = dict(
        **_champion_kwargs(seed=52),
        early_rack_board_same_rack_correction=True,
        early_rack_board_correction_shrink=0.25,
        early_rack_board_min_bag=20,
        early_rack_board_worlds=4,
    )
    a = SearchAgent(**kwargs)
    started = time.perf_counter()
    move = a.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    b = SearchAgent(**kwargs)
    move_b = b.choose(view)
    assert move.placement_key() == move_b.placement_key()
    stats = a.last_stats
    assert stats is not None
    assert stats.early_same_rack_correction_eligible is True
    assert stats.early_same_rack_correction_active is True
    assert stats.early_same_rack_correction_aborted is False
    assert stats.early_same_rack_correction_worlds == 4
    assert stats.early_same_rack_correction_candidates >= 1
    assert stats.decision_deadline_overrun_ms == 0.0
    assert elapsed_ms < 5000.0
    assert a.cumulative_early_same_rack_correction_eligible == 1
    assert a.cumulative_early_same_rack_correction_active == 1
    assert b.last_stats is not None
    assert b.last_stats.early_same_rack_correction_worlds == 4


def test_early_same_rack_correction_deadline_abort(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _early_midgame_view()
    base = SearchAgent(**_champion_kwargs(seed=53))
    native_move = base.choose(view)
    agent = SearchAgent(
        **_champion_kwargs(seed=53),
        early_rack_board_same_rack_correction=True,
        early_rack_board_correction_shrink=0.25,
        early_rack_board_min_bag=20,
        early_rack_board_worlds=4,
    )
    agent.last_native_rollout_candidate_estimates = (
        base.last_native_rollout_candidate_estimates
    )
    stats = SearchStats()
    result = agent._apply_early_rack_board_same_rack_correction(
        view, native_move, stats, time.perf_counter() - 6.0
    )
    assert result is native_move
    assert stats.early_same_rack_correction_eligible is True
    assert stats.early_same_rack_correction_aborted is True
    assert stats.early_same_rack_correction_active is False
