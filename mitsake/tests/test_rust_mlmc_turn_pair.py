"""Tests for opt-in S02 multilevel turn-pair Monte Carlo rollout values."""
from __future__ import annotations

import inspect
import time

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_mlmc_turn_pair_values,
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
        search_decision_deadline_reserve_ms=100.0,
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


def test_mlmc_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert (
        inspect.signature(SearchAgent.__init__)
        .parameters["mlmc_turn_pair"]
        .default
        is False
    )
    kwargs = _kwargs()
    assert SearchAgent(**kwargs).mlmc_turn_pair is False
    assert (
        SearchAgent(**kwargs, mlmc_turn_pair=True).mlmc_turn_pair is True
    )
    with pytest.raises(ValueError):
        SearchAgent(
            **{**kwargs, "reply_eval": "max_equity"},
            mlmc_turn_pair=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            mlmc_turn_pair=True,
            bingo_access_residual=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            mlmc_turn_pair=True,
            learned_score_sacrifice_guard=True,
        )


def test_mlmc_active_telemetry_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _opening_view(1005000301)
    first = SearchAgent(**_kwargs(seed=1005000301), mlmc_turn_pair=True)
    started = time.perf_counter()
    move_first = first.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    stats = first.last_stats
    assert stats is not None
    assert stats.mlmc_eligible is True
    assert stats.mlmc_active is True
    assert stats.mlmc_fallback is False
    assert stats.mlmc_candidates == 6
    assert stats.mlmc_level1_worlds == 8
    assert stats.mlmc_level2_worlds == 2
    assert stats.mlmc_level1_ms > 0.0
    assert stats.mlmc_level2_ms > 0.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert elapsed_ms < 1500.0
    assert first.cumulative_mlmc_active == 1
    assert first.cumulative_mlmc_level1_worlds == 8
    assert first.cumulative_mlmc_level2_worlds == 2
    second = SearchAgent(**_kwargs(seed=1005000301), mlmc_turn_pair=True)
    move_second = second.choose(view)
    assert move_first.placement_key() == move_second.placement_key()
    assert first.rng.getstate() == second.rng.getstate()
    stats_second = second.last_stats
    assert stats_second is not None
    assert stats_second.mlmc_selected_value == stats.mlmc_selected_value
    assert stats_second.mlmc_changed_vs_native == stats.mlmc_changed_vs_native


def test_mlmc_telescoping_identity(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 1005000302
    view = _opening_view(seed)
    moves = list(
        native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity"
        )
    )
    values, v1, pv1, pv2, completed, _l1, _l2, w1, w2 = (
        native_mlmc_turn_pair_values(
            view,
            moves,
            seed * 17 + 3,
            level1_worlds=2,
            level2_worlds=2,
        )
    )
    assert completed is True
    assert w1 == 2 and w2 == 2
    for index in range(len(moves)):
        assert values[index] == pytest.approx(
            v1[index] + pv2[index] - pv1[index], abs=1e-9
        )
        assert values[index] == pytest.approx(pv2[index], abs=1e-9)
    values2, v1_2, pv1_2, pv2_2, completed2, _, _, w1_2, w2_2 = (
        native_mlmc_turn_pair_values(
            view,
            moves,
            seed * 17 + 3,
            level1_worlds=4,
            level2_worlds=2,
        )
    )
    assert completed2 is True
    assert w1_2 == 4 and w2_2 == 2
    for index in range(len(moves)):
        assert values2[index] == pytest.approx(
            v1_2[index] + pv2_2[index] - pv1_2[index], abs=1e-9
        )


def test_mlmc_complete_batch_fallback(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 1005000303
    view = _opening_view(seed)
    moves = list(
        native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity"
        )
    )
    values, _v1, _pv1, _pv2, completed, _l1, _l2, w1, w2 = (
        native_mlmc_turn_pair_values(
            view,
            moves,
            seed * 17 + 5,
            time_budget_ms=0.0,
            level1_worlds=8,
            level2_worlds=2,
        )
    )
    assert completed is False
    assert len(values) == len(moves)
    assert all(value == 0.0 for value in values)
    assert w1 == 0 and w2 == 0

    agent = SearchAgent(
        **_kwargs(
            seed=seed,
            total_decision_deadline_ms=500.0,
            search_decision_deadline_reserve_ms=250.0,
        ),
        mlmc_turn_pair=True,
    )
    move = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert move is not None
    assert stats.mlmc_eligible is True
    assert stats.mlmc_active is False
    assert stats.mlmc_fallback is True


def test_mlmc_inactive_below_bag_scope_parity(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = _lexicon()
    seed = 1005000304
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
    candidate = SearchAgent(**_kwargs(seed=seed), mlmc_turn_pair=True)
    move_base = base.choose(view)
    move_candidate = candidate.choose(view)
    assert move_base.placement_key() == move_candidate.placement_key()
    assert base.rng.getstate() == candidate.rng.getstate()
    assert base.last_stats is not None and candidate.last_stats is not None
    assert base.last_stats.mlmc_eligible is False
    assert candidate.last_stats.mlmc_eligible is False
    assert candidate.last_stats.mlmc_active is False


def test_mlmc_preserves_score_guard(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    seed = 1005000305
    view = _opening_view(seed)
    moves = list(
        native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity"
        )
    )
    top = moves[0]
    lower_indices = [
        index for index, move in enumerate(moves) if move.score < top.score
    ]
    assert lower_indices
    target_index = lower_indices[-1]
    values = [0.0] * len(moves)
    values[target_index] = 10000.0
    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_mlmc_turn_pair_values",
        lambda *args, **kwargs: (
            list(values),
            [0.0] * len(moves),
            [0.0] * len(moves),
            [0.0] * len(moves),
            True,
            1.0,
            1.0,
            8,
            2,
        ),
    )
    agent = SearchAgent(**_kwargs(seed=seed), mlmc_turn_pair=True)
    move = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert move.placement_key() == top.placement_key()
    assert stats.mlmc_score_guard_overrides == 1
    assert stats.mlmc_selected_not_equity_top is False
