"""Tests for opt-in A101 paired-continuation action-advantage reranker."""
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


def test_a101_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert (
        inspect.signature(SearchAgent.__init__)
        .parameters["a101_paired_advantage"]
        .default
        is False
    )
    kwargs = _kwargs()
    assert SearchAgent(**kwargs).a101_paired_advantage is False
    assert (
        SearchAgent(
            **kwargs, a101_paired_advantage=True
        ).a101_paired_advantage
        is True
    )
    with pytest.raises(ValueError):
        SearchAgent(
            **{**kwargs, "reply_eval": "max_equity"},
            a101_paired_advantage=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            a101_paired_advantage=True,
            mlmc_turn_pair=True,
        )


def test_a101_active_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 8820000001
    view = _opening_view(seed)
    base = SearchAgent(**_kwargs(seed=seed))
    base.choose(view)
    assert base.last_stats is not None
    assert base.last_stats.a101_eligible is False
    assert base.last_stats.a101_active is False

    first = SearchAgent(
        **_kwargs(seed=seed), a101_paired_advantage=True
    )
    started = time.perf_counter()
    move_first = first.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    stats = first.last_stats
    assert stats is not None
    assert stats.a101_eligible is True
    assert stats.a101_active is True
    assert stats.a101_fallback is False
    assert stats.a101_candidates == 6
    assert elapsed_ms < 1000.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert first.cumulative_a101_active == 1
    second = SearchAgent(
        **_kwargs(seed=seed), a101_paired_advantage=True
    )
    move_second = second.choose(view)
    assert move_first.placement_key() == move_second.placement_key()
    assert first.rng.getstate() == second.rng.getstate()
    stats_second = second.last_stats
    assert stats_second is not None
    assert (
        stats_second.a101_selected_model_score
        == stats.a101_selected_model_score
    )
    assert (
        stats_second.a101_changed_vs_native
        == stats.a101_changed_vs_native
    )


def test_a101_preserves_score_guard(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 8820000002
    view = _opening_view(seed)
    moves = list(
        native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity"
        )
    )
    top = moves[0]
    assert any(move.score < top.score for move in moves)
    top_feature_score = top.score / 50.0

    monkeypatch.setattr(
        "scrabble_engine.a101_paired_advantage_model.score_features",
        lambda features: (
            1000.0 if features[0] < top_feature_score - 1e-12 else 0.0
        ),
    )
    agent = SearchAgent(
        **_kwargs(seed=seed), a101_paired_advantage=True
    )
    move = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert move.placement_key() == top.placement_key()
    assert stats.a101_score_guard_overrides == 1
    assert stats.a101_selected_not_equity_top is False


def test_a101_inactive_below_bag_scope_parity(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = _lexicon()
    seed = 8820000003
    game = Game.new(lex, seed=seed)
    while len(game.bag) >= 20 and game.end_reason is None:
        view = game.public_view()
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        if not ranked:
            break
        game.apply(ranked[0])
    view = game.public_view()
    assert view.bag_count < 20
    base = SearchAgent(**_kwargs(seed=seed))
    candidate = SearchAgent(
        **_kwargs(seed=seed), a101_paired_advantage=True
    )
    move_base = base.choose(view)
    move_candidate = candidate.choose(view)
    assert move_base.placement_key() == move_candidate.placement_key()
    assert base.rng.getstate() == candidate.rng.getstate()
    assert base.last_stats is not None and candidate.last_stats is not None
    assert base.last_stats.a101_eligible is False
    assert candidate.last_stats.a101_eligible is False
    assert candidate.last_stats.a101_active is False


def test_a101_rank_failure_falls_back_to_native(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 8820000004
    view = _opening_view(seed)
    import scrabble_engine.native_bridge as nb

    monkeypatch.setattr(nb, "native_rank_search_candidates", lambda *a, **k: [])
    agent = SearchAgent(
        **_kwargs(seed=seed), a101_paired_advantage=True
    )
    move = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert move is not None and move.kind == "play"
    assert stats.a101_eligible is True
    assert stats.a101_active is False
    assert stats.a101_fallback is True


def test_a101_feature_contract():
    from scrabble_engine.a101_paired_advantage_model import (
        FEATURE_NAMES,
        WEIGHTS,
        move_features,
        score_move,
    )

    assert len(FEATURE_NAMES) == 12
    assert len(WEIGHTS) == 12
    assert all(isinstance(w, float) for w in WEIGHTS)
    view = _opening_view(8820000005)
    moves = native_rank_search_candidates(
        view, candidates=2, candidate_pool="equity"
    )
    features = move_features(view, moves[0])
    assert len(features) == 12
    assert all(value == value for value in features)
    assert score_move(view, moves[0]) == pytest.approx(
        sum(w * f for w, f in zip(WEIGHTS, features))
    )
