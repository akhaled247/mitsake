"""Tests for opt-in E04 bingo-access residual policy."""
from __future__ import annotations

import inspect
import random
import time

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import (
    _ensure_trie,
    _rack_counts,
    native_board_has_legal_bingos,
    native_rank_search_candidates,
)
from scrabble_engine.tiles import Tile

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
        search_decision_deadline_reserve_ms=20.0,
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


def test_bingo_access_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert (
        inspect.signature(SearchAgent.__init__)
        .parameters["bingo_access_residual"]
        .default
        is False
    )
    kwargs = _kwargs()
    assert SearchAgent(**kwargs).bingo_access_residual is False
    assert (
        SearchAgent(**kwargs, bingo_access_residual=True).bingo_access_residual
        is True
    )
    with pytest.raises(ValueError):
        SearchAgent(
            **{**kwargs, "reply_eval": "max_equity"},
            bingo_access_residual=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            bingo_access_residual=True,
            learned_score_sacrifice_guard=True,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            bingo_access_residual=True,
            reply_counter_exposure=True,
        )


def test_bingo_access_active_telemetry_determinism_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _opening_view(1003000501)
    first = SearchAgent(
        **_kwargs(seed=1003000501), bingo_access_residual=True
    )
    started = time.perf_counter()
    move_first = first.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    stats = first.last_stats
    assert stats is not None
    assert stats.bingo_access_eligible is True
    assert stats.bingo_access_active is True
    assert stats.bingo_access_fallback is False
    assert stats.bingo_access_candidates == 6
    assert stats.bingo_access_worlds == 4
    assert stats.bingo_access_draws_per_world == 8
    assert stats.bingo_access_draw_samples == 6 * 4 * 8
    assert stats.decision_deadline_overrun_ms == 0.0
    assert elapsed_ms < 1500.0
    assert -1.0 <= stats.bingo_access_selected_residual <= 1.0
    assert first.cumulative_bingo_access_active == 1
    assert first.cumulative_bingo_access_draw_samples == 192
    second = SearchAgent(
        **_kwargs(seed=1003000501), bingo_access_residual=True
    )
    move_second = second.choose(view)
    assert move_first.placement_key() == move_second.placement_key()
    assert first.rng.getstate() == second.rng.getstate()
    stats_second = second.last_stats
    assert stats_second is not None
    assert (
        stats_second.bingo_access_selected_residual
        == stats.bingo_access_selected_residual
    )
    assert (
        stats_second.bingo_access_changed_vs_native
        == stats.bingo_access_changed_vs_native
    )


def test_bingo_access_default_off_does_not_activate(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _opening_view(1003000502)
    base = SearchAgent(**_kwargs(seed=1003000502))
    threshold = SearchAgent(**_kwargs(seed=1003000502))
    base.choose(view)
    threshold.choose(view)
    assert base.last_stats is not None and threshold.last_stats is not None
    assert base.last_stats.bingo_access_eligible is False
    assert threshold.last_stats.bingo_access_eligible is False
    assert base.last_stats.bingo_access_active is False
    assert threshold.last_stats.bingo_access_active is False


def test_bingo_access_preserves_score_guard(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _opening_view(1003000503)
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
    residuals = [0.0] * len(moves)
    residuals[target_index] = 100.0
    monkeypatch.setattr(
        "scrabble_engine.native_bridge.native_bingo_access_residuals",
        lambda *args, **kwargs: (list(residuals), True),
    )
    agent = SearchAgent(
        **_kwargs(seed=1003000503), bingo_access_residual=True
    )
    move = agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert move.placement_key() == top.placement_key()
    assert stats.bingo_access_score_guard_overrides == 1
    assert stats.bingo_access_selected_not_equity_top is False


def test_bingo_access_deadline_fallback(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _opening_view(1003000504)
    agent = SearchAgent(
        **_kwargs(
            seed=1003000504,
            total_decision_deadline_ms=250.0,
            search_decision_deadline_reserve_ms=150.0,
        ),
        bingo_access_residual=True,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    assert move is not None and move.kind in ("play", "exchange", "pass")
    stats = agent.last_stats
    assert stats is not None
    assert stats.bingo_access_eligible is True
    assert stats.bingo_access_active is False
    assert stats.bingo_access_fallback is True
    assert elapsed_ms < 1000.0


def test_bingo_access_inactive_below_bag_scope_parity(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = _lexicon()
    seed = 1003000505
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
        **_kwargs(seed=seed), bingo_access_residual=True
    )
    move_base = base.choose(view)
    move_candidate = candidate.choose(view)
    assert move_base.placement_key() == move_candidate.placement_key()
    assert base.rng.getstate() == candidate.rng.getstate()
    assert base.last_stats is not None and candidate.last_stats is not None
    assert base.last_stats.bingo_access_eligible is False
    assert candidate.last_stats.bingo_access_eligible is False
    assert candidate.last_stats.bingo_access_active is False


def test_fast_bingo_detector_matches_existing_batch(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    import scrabble_native

    lex = _lexicon()
    seed = 1003000506
    game = Game.new(lex, seed=seed)
    for _ in range(6):
        view = game.public_view()
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        game.apply(ranked[0])
    view = game.public_view()
    pool: list[Tile] = []
    for token, count in sorted(view.unseen.items()):
        tile = Tile("?", True) if token == "?" else Tile(token, False)
        pool.extend([tile] * int(count))
    rng = random.Random(seed)
    racks = [rng.sample(pool, 7) for _ in range(8)]
    slow = native_board_has_legal_bingos(view.board, racks, lex)
    from scrabble_engine.native_bridge import pack_board_cells

    board_bytes = pack_board_cells(view.board)
    fast = [
        bool(
            scrabble_native.diagnostic_rack_has_legal_bingo_fast(
                board_bytes, _rack_counts(rack)
            )
        )
        for rack in racks
    ]
    assert fast == slow
