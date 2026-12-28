"""Tests for opt-in bag-empty close-margin exact WDL certification."""
from __future__ import annotations

import time
from functools import lru_cache

import pytest

from scrabble_engine import native_bridge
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
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


@lru_cache(maxsize=1)
def _bag0_qualifying_view():
    lex = _lexicon()
    for seed in range(926999100, 926999500):
        game = Game.new(lex, seed=seed)
        for _ in range(90):
            if game.over:
                break
            view = game.public_view()
            if int(view.bag_count) == 0:
                total = len(view.rack) + int(view.opponent_rack_size)
                margin = abs(
                    int(view.scores[view.player] - view.scores[1 - view.player])
                )
                if 7 <= total <= 10 and margin <= 30:
                    return view
                break
            ranked = native_rank_search_candidates(
                view, candidates=1, candidate_pool="equity"
            )
            if not ranked:
                break
            game.apply(ranked[0])
    raise AssertionError("failed to find a close-margin bag-empty total 7-10 view")


def _top_move(view):
    return list(
        native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
    )[0]


def test_bagless_wdl_certification_default_off():
    agent = SearchAgent(**_champion_kwargs())
    assert agent.bagless_wdl_certification is False
    assert agent.bagless_wdl_certification_min_tiles == 7
    assert agent.bagless_wdl_certification_max_tiles == 10
    assert agent.bagless_wdl_certification_margin_limit == 30
    assert agent.bagless_wdl_certification_candidate_budget_ms == 3000.0


def test_bagless_wdl_certification_validation():
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            bagless_wdl_certification=True,
            bagless_wdl_certification_min_tiles=11,
            bagless_wdl_certification_max_tiles=10,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            bagless_wdl_certification=True,
            bagless_wdl_certification_margin_limit=-1,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            bagless_wdl_certification=True,
            bagless_wdl_certification_candidate_budget_ms=0.0,
        )
    bad_pool = _champion_kwargs()
    bad_pool["candidate_pool"] = "equity_score_union"
    with pytest.raises(ValueError):
        SearchAgent(**bad_pool, bagless_wdl_certification=True)


def test_bagless_wdl_certification_inactive_outside_window():
    view = _bag0_qualifying_view()
    margin = abs(int(view.scores[view.player] - view.scores[1 - view.player]))
    kwargs = _champion_kwargs()
    base = SearchAgent(**kwargs)
    candidate = SearchAgent(
        **kwargs,
        bagless_wdl_certification=True,
        bagless_wdl_certification_margin_limit=max(0, margin - 1),
        bagless_wdl_certification_candidate_budget_ms=50.0,
    )
    assert base.choose(view) == candidate.choose(view)
    stats = candidate.last_stats
    assert stats is not None
    assert stats.bagless_wdl_certification_active is False
    assert stats.bagless_wdl_certification_attempts == 0
    assert candidate.cumulative_bagless_wdl_certification_decisions == 0


def test_bagless_wdl_certification_activation_and_clock():
    view = _bag0_qualifying_view()
    agent = SearchAgent(
        **_champion_kwargs(),
        bagless_wdl_certification=True,
        bagless_wdl_certification_candidate_budget_ms=200.0,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    assert move.kind == "play"
    assert move.placements
    stats = agent.last_stats
    assert stats is not None
    assert stats.bagless_wdl_certification_active is True
    assert stats.bagless_wdl_certification_attempts >= 1
    assert stats.bagless_wdl_certification_elapsed_ms > 0.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert elapsed_ms < 2000.0
    assert agent.cumulative_bagless_wdl_certification_decisions == 1
    assert (
        agent.cumulative_bagless_wdl_certification_attempts
        == stats.bagless_wdl_certification_attempts
    )
    assert (
        agent.cumulative_bagless_wdl_certification_elapsed_ms
        >= stats.bagless_wdl_certification_elapsed_ms
    )


def test_bagless_wdl_certification_proof_budget_clamps_to_deadline(monkeypatch):
    view = _bag0_qualifying_view()
    agent = SearchAgent(
        **_champion_kwargs(),
        bagless_wdl_certification=True,
        bagless_wdl_certification_candidate_budget_ms=3000.0,
    )
    agent.total_decision_deadline_ms = 500.0
    captured: list[int] = []

    def fake_prove(game, *, root_player, time_budget_ms, max_rack_tiles):
        captured.append(int(time_budget_ms))
        return 1, 0, True, 0.0

    monkeypatch.setattr(
        native_bridge, "native_prove_endgame_outcome_bounded", fake_prove
    )
    stats = SearchStats()
    move = _top_move(view)
    started = time.perf_counter()
    selected = agent._apply_bagless_wdl_certification(view, move, stats, started)
    assert selected is move
    assert captured
    # 500 ms deadline - 20 ms reserve - 5 ms guard.
    assert 0 < captured[0] <= 475
    assert stats.bagless_wdl_certification_attempts == 1
    assert stats.bagless_wdl_certification_completions == 1
    assert stats.bagless_wdl_certification_control_category == 1
    assert stats.bagless_wdl_certification_selected_category == 1


def test_bagless_wdl_certification_skips_proof_when_clock_exhausted(monkeypatch):
    view = _bag0_qualifying_view()
    agent = SearchAgent(
        **_champion_kwargs(),
        bagless_wdl_certification=True,
        bagless_wdl_certification_candidate_budget_ms=3000.0,
    )
    agent.total_decision_deadline_ms = 100.0
    called: list[int] = []

    def fake_prove(game, *, root_player, time_budget_ms, max_rack_tiles):
        called.append(int(time_budget_ms))
        return 1, 0, True, 0.0

    monkeypatch.setattr(
        native_bridge, "native_prove_endgame_outcome_bounded", fake_prove
    )
    stats = SearchStats()
    move = _top_move(view)
    selected = agent._apply_bagless_wdl_certification(
        view, move, stats, time.perf_counter() - 0.2
    )
    assert selected is move
    assert called == []
    assert stats.bagless_wdl_certification_attempts == 1
    assert stats.bagless_wdl_certification_completions == 0
    assert stats.bagless_wdl_certification_selected_changed is False


def _fake_proof_sequence(monkeypatch, categories):
    iterator = iter(categories)

    def fake_prove(game, *, root_player, time_budget_ms, max_rack_tiles):
        category = next(iterator)
        return category, 0, category is not None, 0.0

    monkeypatch.setattr(
        native_bridge, "native_prove_endgame_outcome_bounded", fake_prove
    )


def test_bagless_wdl_certification_selection_prefers_proven_win(monkeypatch):
    view = _bag0_qualifying_view()
    _fake_proof_sequence(monkeypatch, [-1, 0, 1, 0, 0, 0])
    agent = SearchAgent(
        **_champion_kwargs(),
        bagless_wdl_certification=True,
        bagless_wdl_certification_candidate_budget_ms=2000.0,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert stats.bagless_wdl_certification_attempts == 3
    assert stats.bagless_wdl_certification_completions == 3
    assert stats.bagless_wdl_certification_control_category == -1
    assert stats.bagless_wdl_certification_selected_category == 1
    assert stats.bagless_wdl_certification_selected_changed is True


def test_bagless_wdl_certification_selection_uses_draw_only_for_proven_loss(
    monkeypatch,
):
    view = _bag0_qualifying_view()
    _fake_proof_sequence(monkeypatch, [-1, 0, None, None, None, None])
    agent = SearchAgent(
        **_champion_kwargs(),
        bagless_wdl_certification=True,
        bagless_wdl_certification_candidate_budget_ms=2000.0,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert stats.bagless_wdl_certification_attempts == 6
    assert stats.bagless_wdl_certification_completions == 2
    assert stats.bagless_wdl_certification_control_category == -1
    assert stats.bagless_wdl_certification_selected_category == 0
    assert stats.bagless_wdl_certification_selected_changed is True


def test_bagless_wdl_certification_keeps_proven_winning_control(monkeypatch):
    view = _bag0_qualifying_view()
    _fake_proof_sequence(monkeypatch, [1])
    agent = SearchAgent(
        **_champion_kwargs(),
        bagless_wdl_certification=True,
        bagless_wdl_certification_candidate_budget_ms=2000.0,
    )
    agent.choose(view)
    stats = agent.last_stats
    assert stats is not None
    assert stats.bagless_wdl_certification_attempts == 1
    assert stats.bagless_wdl_certification_completions == 1
    assert stats.bagless_wdl_certification_control_category == 1
    assert stats.bagless_wdl_certification_selected_category == 1
    assert stats.bagless_wdl_certification_selected_changed is False


def test_bagless_wdl_certification_deterministic_same_seed(monkeypatch):
    view = _bag0_qualifying_view()
    common = dict(
        **_champion_kwargs(seed=321),
        bagless_wdl_certification=True,
        bagless_wdl_certification_candidate_budget_ms=2000.0,
    )
    a = SearchAgent(**common)
    b = SearchAgent(**common)
    _fake_proof_sequence(monkeypatch, [-1, 0, 1, 0, 0, 0])
    move_a = a.choose(view)
    _fake_proof_sequence(monkeypatch, [-1, 0, 1, 0, 0, 0])
    move_b = b.choose(view)
    assert move_a == move_b
    assert a.last_stats is not None and b.last_stats is not None
    assert (
        a.last_stats.bagless_wdl_certification_attempts
        == b.last_stats.bagless_wdl_certification_attempts
    )
    assert (
        a.last_stats.bagless_wdl_certification_completions
        == b.last_stats.bagless_wdl_certification_completions
    )
    assert (
        a.last_stats.bagless_wdl_certification_selected_category
        == b.last_stats.bagless_wdl_certification_selected_category
    )
