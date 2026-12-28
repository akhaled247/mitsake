"""Focused tests for opt-in A103 conditional quantile forecast."""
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
from scrabble_engine.terminal_rollout import static_equity_continuation

pytest.importorskip("scrabble_native")


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    return lex


def _kwargs(seed=1, **overrides):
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


def _prefix_view(seed, plies):
    lex = _lexicon()
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        if game.over:
            break
        game.apply(static_equity_continuation(game))
    return game.public_view()


def test_a103_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert (
        inspect.signature(SearchAgent.__init__)
        .parameters["a103_quantile_forecast"]
        .default
        is False
    )
    kwargs = _kwargs()
    assert SearchAgent(**kwargs).a103_quantile_forecast is False
    assert (
        SearchAgent(
            **kwargs, a103_quantile_forecast=True
        ).a103_quantile_forecast
        is True
    )
    with pytest.raises(ValueError):
        SearchAgent(
            **{**kwargs, "reply_eval": "max_equity"},
            a103_quantile_forecast=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            a103_quantile_forecast=True,
            g01_same_score_geometry=True,
        )


def test_a103_active_guard_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 9195000001
    view = _prefix_view(seed, 5)
    floor = int(
        native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity"
        )[0].score
    )
    base = SearchAgent(**_kwargs(seed=seed))
    base_move = base.choose(view)
    agent = SearchAgent(**_kwargs(seed=seed), a103_quantile_forecast=True)
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    assert stats is not None
    assert stats.a103_eligible is True
    assert stats.a103_active is True
    assert stats.a103_fallback is False
    assert elapsed_ms < 5000.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert move.kind == "play"
    assert int(move.score) >= floor
    assert agent.rng.getstate() == base.rng.getstate()
    repeat = SearchAgent(**_kwargs(seed=seed), a103_quantile_forecast=True)
    repeat_move = repeat.choose(view)
    assert repeat_move.placement_key() == move.placement_key()
    assert repeat.rng.getstate() == agent.rng.getstate()
    assert base_move.kind == "play"


def test_a103_default_off_and_below_bag_scope(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 9195000002
    view = _prefix_view(seed, 5)
    base = SearchAgent(**_kwargs(seed=seed))
    base.choose(view)
    assert base.last_stats is not None
    assert base.last_stats.a103_eligible is False
    assert base.last_stats.a103_active is False
    lex = _lexicon()
    game = Game.new(lex, seed=seed)
    while len(game.bag) >= 20 and not game.over:
        game.apply(static_equity_continuation(game))
    low_view = game.public_view()
    b2 = SearchAgent(**_kwargs(seed=seed))
    c2 = SearchAgent(**_kwargs(seed=seed), a103_quantile_forecast=True)
    mb = b2.choose(low_view)
    mc = c2.choose(low_view)
    assert mb.placement_key() == mc.placement_key()
    assert b2.rng.getstate() == c2.rng.getstate()
    assert c2.last_stats is not None
    assert c2.last_stats.a103_eligible is False


def test_a103_exception_deadline_fallback(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    import scrabble_engine.a103_quantile_model as qm

    def boom(*args, **kwargs):
        raise RuntimeError("forced forecast failure")

    monkeypatch.setattr(qm, "load_model", boom)
    seed = 9195000003
    view = _prefix_view(seed, 5)
    base = SearchAgent(**_kwargs(seed=seed))
    native_move = base.choose(view)
    agent = SearchAgent(**_kwargs(seed=seed), a103_quantile_forecast=True)
    move = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert move.placement_key() == native_move.placement_key()
    assert stats.a103_eligible is True
    assert stats.a103_active is False
    assert stats.a103_fallback is True
    assert stats.a103_changed_vs_native is False
    assert agent.rng.getstate() == base.rng.getstate()
