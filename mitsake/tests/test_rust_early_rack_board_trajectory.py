"""Tests for opt-in early/midgame rack-board trajectory residual reranker."""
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
    game = Game.new(lex, seed=992510001)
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


def test_early_rack_board_trajectory_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    kwargs = _champion_kwargs()
    agent = SearchAgent(
        **kwargs,
        early_rack_board_trajectory_residual=True,
        early_rack_board_min_bag=20,
        early_rack_board_worlds=4,
    )
    assert agent.early_rack_board_trajectory_residual is True
    assert agent.early_rack_board_min_bag == 20
    assert agent.early_rack_board_worlds == 4
    default = SearchAgent(**kwargs)
    assert default.early_rack_board_trajectory_residual is False
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            early_rack_board_trajectory_residual=True,
            early_rack_board_min_bag=-1,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            early_rack_board_trajectory_residual=True,
            early_rack_board_worlds=0,
        )
    with pytest.raises(ValueError):
        bad = _champion_kwargs()
        bad["reply_eval"] = "max_equity"
        SearchAgent(**bad, early_rack_board_trajectory_residual=True)


def test_early_rack_board_trajectory_inactive_below_min_bag(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _early_midgame_view()
    kwargs = _champion_kwargs(seed=41)
    base = SearchAgent(**kwargs)
    high_min = SearchAgent(
        **kwargs,
        early_rack_board_trajectory_residual=True,
        early_rack_board_min_bag=int(view.bag_count) + 1,
    )
    assert base.choose(view).placement_key() == high_min.choose(view).placement_key()
    assert high_min.last_stats is not None
    assert high_min.last_stats.early_rack_board_trajectory_active is False


def test_early_rack_board_trajectory_activation_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _early_midgame_view()
    kwargs = dict(
        **_champion_kwargs(seed=42),
        early_rack_board_trajectory_residual=True,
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
    assert move.kind == "play"
    stats = a.last_stats
    assert stats is not None
    assert stats.early_rack_board_trajectory_active is True
    assert stats.early_rack_board_trajectory_aborted is False
    assert stats.early_rack_board_trajectory_worlds == 4
    assert stats.early_rack_board_trajectory_candidates >= 1
    assert stats.early_rack_board_trajectory_elapsed_ms > 0.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert elapsed_ms < 5000.0
    assert a.cumulative_early_rack_board_trajectory_decisions == 1
    assert b.last_stats is not None
    assert b.last_stats.early_rack_board_trajectory_worlds == 4


def test_early_rack_board_trajectory_deadline_abort(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _early_midgame_view()
    agent = SearchAgent(
        **_champion_kwargs(seed=43),
        early_rack_board_trajectory_residual=True,
        early_rack_board_min_bag=20,
        early_rack_board_worlds=4,
    )
    stats = SearchStats()
    result = agent._choose_early_rack_board_trajectory(
        view, stats, time.perf_counter() - 6.0
    )
    assert result is None
    assert stats.early_rack_board_trajectory_aborted is True
    assert stats.early_rack_board_trajectory_active is False
    assert stats.early_rack_board_trajectory_elapsed_ms > 0.0
