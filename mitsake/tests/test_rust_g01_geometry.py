"""Tests for opt-in G01 same-score/same-tile board geometry selector."""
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


def _prefix_view(seed: int, plies: int):
    lex = _lexicon()
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        if game.over:
            break
        view = game.public_view()
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        if not ranked:
            break
        game.apply(ranked[0])
    return game.public_view()


def _spent_signature(move) -> tuple:
    return tuple(
        sorted(
            "?" if p.is_blank else str(p.letter).upper()
            for p in move.placements
        )
    )


def test_g01_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert (
        inspect.signature(SearchAgent.__init__)
        .parameters["g01_same_score_geometry"]
        .default
        is False
    )
    kwargs = _kwargs()
    assert SearchAgent(**kwargs).g01_same_score_geometry is False
    assert (
        SearchAgent(
            **kwargs, g01_same_score_geometry=True
        ).g01_same_score_geometry
        is True
    )
    with pytest.raises(ValueError):
        SearchAgent(
            **{**kwargs, "reply_eval": "max_equity"},
            g01_same_score_geometry=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            g01_same_score_geometry=True,
            a101_paired_advantage=True,
        )


def test_g01_active_equivalence_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    checked_seed = None
    checked_view = None
    for seed in range(8830000401, 8830000431):
        view = _prefix_view(seed, 5 + (seed % 4))
        agent = SearchAgent(
            **_kwargs(
                seed=seed,
                total_decision_deadline_ms=5000.0,
                search_decision_deadline_reserve_ms=250.0,
            ),
            g01_same_score_geometry=True,
        )
        base = SearchAgent(
            **_kwargs(
                seed=seed,
                total_decision_deadline_ms=5000.0,
                search_decision_deadline_reserve_ms=250.0,
            )
        )
        native_move = base.choose(view)
        started = time.perf_counter()
        move = agent.choose(view)
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        stats = agent.last_stats
        assert stats is not None
        assert stats.g01_eligible is True
        assert stats.g01_active is True
        assert stats.g01_fallback is False
        assert elapsed_ms < 5000.0
        assert stats.decision_deadline_overrun_ms == 0.0
        assert move.kind == "play"
        assert int(move.score) == int(native_move.score)
        assert _spent_signature(move) == _spent_signature(native_move)
        assert agent.cumulative_g01_opening_eligible + agent.cumulative_g01_subsequent_eligible == 1
        if stats.g01_other_available:
            checked_seed = seed
            checked_view = view
            repeat = SearchAgent(
                **_kwargs(
                    seed=seed,
                    total_decision_deadline_ms=5000.0,
                    search_decision_deadline_reserve_ms=250.0,
                ),
                g01_same_score_geometry=True,
            )
            repeat_move = repeat.choose(view)
            assert repeat_move.placement_key() == move.placement_key()
            assert agent.rng.getstate() == repeat.rng.getstate()
            if stats.g01_switched:
                assert stats.g01_improvement > 0.0
            break
    assert checked_seed is not None
    assert checked_view is not None


def test_g01_default_off_does_not_activate(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 8830000461
    view = _prefix_view(seed, 5)
    base = SearchAgent(**_kwargs(seed=seed))
    base.choose(view)
    assert base.last_stats is not None
    assert base.last_stats.g01_eligible is False
    assert base.last_stats.g01_active is False


def test_g01_inactive_below_bag_scope_parity(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = _lexicon()
    seed = 8830000462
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
        **_kwargs(seed=seed), g01_same_score_geometry=True
    )
    move_base = base.choose(view)
    move_candidate = candidate.choose(view)
    assert move_base.placement_key() == move_candidate.placement_key()
    assert base.rng.getstate() == candidate.rng.getstate()
    assert base.last_stats is not None and candidate.last_stats is not None
    assert base.last_stats.g01_eligible is False
    assert candidate.last_stats.g01_eligible is False
    assert candidate.last_stats.g01_active is False


def test_g01_deadline_fallback(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 8830000463
    view = _prefix_view(seed, 5)
    import scrabble_engine.native_bridge as nb

    def fake_native(*args, **kwargs):
        return (None, False, False, 0, 0.0, 0.0, 0.0, 0.0, 0, 0.0)

    monkeypatch.setattr(nb, "native_g01_geometry_alternative", fake_native)
    base = SearchAgent(**_kwargs(seed=seed))
    native_move = base.choose(view)
    agent = SearchAgent(**_kwargs(seed=seed), g01_same_score_geometry=True)
    move = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert move.placement_key() == native_move.placement_key()
    assert stats.g01_eligible is True
    assert stats.g01_active is False
    assert stats.g01_fallback is True
    assert stats.g01_switched is False
