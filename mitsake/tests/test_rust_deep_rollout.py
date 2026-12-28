"""Tests for first-class Rust depth-4/6 legacy rollouts in SearchAgent."""
from __future__ import annotations

import time
from functools import lru_cache

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates

pytest.importorskip("scrabble_native")


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    return lex


@lru_cache(maxsize=1)
def _early_midgame_view():
    lex = _lexicon()
    game = Game.new(lex, seed=971510001)
    for _ in range(3):
        view = game.public_view()
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        assert ranked
        game.apply(ranked[0])
    return game.public_view()


def _base_kwargs(seed: int = 77):
    return dict(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth_ms_cap=1800.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def test_depth6_static_equity_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        **_base_kwargs(), rollout_depth=6, depth2_inner_eval="static_equity"
    )
    assert agent.rollout_depth == 6
    assert agent.depth2_inner_eval == "static_equity"

    with pytest.raises(ValueError):
        SearchAgent(
            **_base_kwargs(), rollout_depth=6, depth2_inner_eval="equity_charge"
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **_base_kwargs(),
            rollout_depth=6,
            depth2_inner_eval="static_equity",
            pair_trial_samples=True,
        )
    bad_utility = _base_kwargs()
    bad_utility["rollout_utility"] = "root_playout_spread"
    with pytest.raises(ValueError):
        SearchAgent(**bad_utility, rollout_depth=6)
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    with pytest.raises(ValueError):
        SearchAgent(
            **_base_kwargs(), rollout_depth=6, depth2_inner_eval="static_equity"
        )


def test_depth6_routes_to_native_depth2_court_and_respects_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _early_midgame_view()
    agent = SearchAgent(
        **_base_kwargs(), rollout_depth=6, depth2_inner_eval="static_equity"
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    assert move is not None
    assert move.kind == "play"
    stats = agent.last_stats
    assert stats is not None
    assert stats.rollout_depth_used == 6
    assert stats.depth2_trials_full + stats.depth2_trials_fallback_depth1 >= 1
    assert stats.native_search_call_ms > 0.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert elapsed_ms < 2300.0
    assert agent.cumulative_rollout_depths[-1] == 6


def test_depth4_routes_to_native_depth2_court(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _early_midgame_view()
    agent = SearchAgent(
        **_base_kwargs(), rollout_depth=4, depth2_inner_eval="static_equity"
    )
    move = agent.choose(view)
    assert move is not None
    stats = agent.last_stats
    assert stats is not None
    assert stats.rollout_depth_used == 4
    assert stats.depth2_trials_full + stats.depth2_trials_fallback_depth1 >= 1
    assert stats.decision_deadline_overrun_ms == 0.0
