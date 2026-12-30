"""Tests for opt-in RECOVERY-111 recovery-pricing reranker."""
from __future__ import annotations

import inspect
import time

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_max_play_score,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import static_equity_continuation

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


def _trigger_view(start_seed: int = 9030000001):
    lex = _lexicon()
    for seed in range(start_seed, start_seed + 500):
        plies = (1, 3, 5)[(seed - start_seed) % 3]
        game = Game.new(lex, seed=seed)
        for _ in range(plies):
            if game.over:
                break
            game.apply(static_equity_continuation(game))
        if game.over:
            continue
        view = game.public_view()
        if int(view.bag_count) < 20 or int(view.opponent_rack_size) <= 0:
            continue
        support = [
            m
            for m in native_rank_search_candidates(
                view, candidates=6, candidate_pool="equity"
            )
            if m.kind == "play"
        ]
        if len(support) < 2:
            continue
        floor = int(support[0].score)
        if len([m for m in support if int(m.score) >= floor]) < 2:
            continue
        max_score = int(
            native_max_play_score(view.board, view.rack, view.lexicon).max_score
        )
        if max_score > 20:
            continue
        return seed, view
    raise AssertionError("no trigger view found")


def test_recovery111_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert (
        inspect.signature(SearchAgent.__init__)
        .parameters["recovery111_price"]
        .default
        is False
    )
    kwargs = _kwargs()
    assert SearchAgent(**kwargs).recovery111_price is False
    assert (
        SearchAgent(
            **kwargs, recovery111_price=True
        ).recovery111_price
        is True
    )
    with pytest.raises(ValueError):
        SearchAgent(
            **{**kwargs, "reply_eval": "max_equity"},
            recovery111_price=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            recovery111_price=True,
            value104_option_value=True,
        )


def test_recovery111_active_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed, view = _trigger_view()
    base = SearchAgent(**_kwargs(seed=seed))
    base.choose(view)
    assert base.last_stats is not None
    assert base.last_stats.recovery111_eligible is False
    assert base.last_stats.recovery111_active is False

    first = SearchAgent(
        **_kwargs(seed=seed), recovery111_price=True
    )
    started = time.perf_counter()
    move_first = first.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    stats = first.last_stats
    assert stats is not None
    assert stats.recovery111_eligible is True
    assert stats.recovery111_active is True
    assert stats.recovery111_fallback is False
    assert stats.recovery111_candidates >= 2
    assert elapsed_ms < 5000.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert first.cumulative_recovery111_active == 1
    # Guard-feasible restriction: chosen raw score never below equity top.
    top = native_rank_search_candidates(
        view, candidates=6, candidate_pool="equity"
    )[0]
    assert move_first.score >= top.score
    second = SearchAgent(
        **_kwargs(seed=seed), recovery111_price=True
    )
    move_second = second.choose(view)
    assert move_first.placement_key() == move_second.placement_key()
    assert first.rng.getstate() == second.rng.getstate()
    stats_second = second.last_stats
    assert stats_second is not None
    assert (
        stats_second.recovery111_selected_model_score
        == stats.recovery111_selected_model_score
    )
    assert (
        stats_second.recovery111_changed_vs_native
        == stats.recovery111_changed_vs_native
    )
    # Cumulative diagnostics summary carries the recovery111 keys.
    from scrabble_engine.search_diagnostics import search_agent_game_diagnostics

    summary = search_agent_game_diagnostics(first)
    assert summary["recovery111_active"] == 1
    assert summary["recovery111_eligible"] == 1
