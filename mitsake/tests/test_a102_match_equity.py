"""Tests for opt-in A102 direct match-equity reranker."""
from __future__ import annotations

import inspect
import time

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_rank_search_candidates,
)

pytest.importorskip("scrabble_native")


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    return lex


def _kwargs(seed: int = 1, **overrides):
    base = dict(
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
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    )
    base.update(overrides)
    return base


def _opening_view(seed: int, plies: int = 3):
    lex = _lexicon()
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        view = game.public_view()
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        game.apply(ranked[0])
    return game.public_view()


def test_a102_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert (
        inspect.signature(SearchAgent.__init__)
        .parameters["a102_direct_match_equity"]
        .default
        is False
    )
    kwargs = _kwargs()
    assert SearchAgent(**kwargs).a102_direct_match_equity is False
    assert (
        SearchAgent(
            **kwargs, a102_direct_match_equity=True
        ).a102_direct_match_equity
        is True
    )
    with pytest.raises(ValueError):
        SearchAgent(
            **{**kwargs, "reply_eval": "max_equity"},
            a102_direct_match_equity=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            a102_direct_match_equity=True,
            a101_paired_advantage=True,
        )


def test_a102_active_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 8830000001
    view = _opening_view(seed)
    base = SearchAgent(**_kwargs(seed=seed))
    base.choose(view)
    assert base.last_stats is not None
    assert base.last_stats.a102_eligible is False
    assert base.last_stats.a102_active is False

    first = SearchAgent(
        **_kwargs(seed=seed), a102_direct_match_equity=True
    )
    started = time.perf_counter()
    move_first = first.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    stats = first.last_stats
    assert stats is not None
    assert stats.a102_eligible is True
    assert stats.a102_active is True
    assert stats.a102_fallback is False
    assert stats.a102_candidates == 6
    assert elapsed_ms < 5000.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert first.cumulative_a102_active == 1
    # Guard-feasible restriction: chosen raw score never below equity top.
    top = native_rank_search_candidates(
        view, candidates=6, candidate_pool="equity"
    )[0]
    assert move_first.score >= top.score
    second = SearchAgent(
        **_kwargs(seed=seed), a102_direct_match_equity=True
    )
    move_second = second.choose(view)
    assert move_first.placement_key() == move_second.placement_key()
    assert first.rng.getstate() == second.rng.getstate()
    stats_second = second.last_stats
    assert stats_second is not None
    assert (
        stats_second.a102_selected_model_score
        == stats.a102_selected_model_score
    )
    assert (
        stats_second.a102_changed_vs_native
        == stats.a102_changed_vs_native
    )
