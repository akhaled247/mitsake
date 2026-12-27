"""Tests for opt-in paired terminal-rollout evaluation."""
from __future__ import annotations

import time

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates
from scrabble_engine.terminal_rollout import (
    evaluate_candidates,
    make_public_world,
)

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


def _late_view():
    lex = _lexicon()
    seed = 926999009
    game = Game.new(lex, seed=seed)
    for _ in range(90):
        if game.over:
            break
        view = game.public_view()
        if 1 <= int(view.bag_count) <= 6:
            return view
        ranked = native_rank_search_candidates(
            view, candidates=1, candidate_pool="equity"
        )
        if not ranked:
            break
        game.apply(ranked[0])
    raise AssertionError("failed to find a bag 1-6 view")


def _bag0_view():
    lex = _lexicon()
    for seed in range(926999100, 926999200):
        game = Game.new(lex, seed=seed)
        for _ in range(90):
            if game.over:
                break
            view = game.public_view()
            if int(view.bag_count) == 0:
                total = len(view.rack) + int(view.opponent_rack_size)
                if 7 <= total <= 14:
                    return view
                break
            ranked = native_rank_search_candidates(
                view, candidates=1, candidate_pool="equity"
            )
            if not ranked:
                break
            game.apply(ranked[0])
    raise AssertionError("failed to find a bag-empty total 7-14 view")


def test_terminal_rollout_validation():
    with pytest.raises(ValueError):
        SearchAgent(**_champion_kwargs(), terminal_rollout_max_bag=15)
    with pytest.raises(ValueError):
        SearchAgent(**_champion_kwargs(), terminal_rollout_worlds=0)
    with pytest.raises(ValueError):
        SearchAgent(**_champion_kwargs(), terminal_rollout_deadline_ms=0.0)
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            terminal_rollout_bagless_min_tiles=15,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            terminal_rollout_bagless_min_tiles=10,
            terminal_rollout_bagless_max_tiles=8,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            terminal_rollout_bagless_candidates=0,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            terminal_rollout_bagless_candidates=65,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            terminal_rollout_bagless_opponent_replies=0,
        )
    with pytest.raises(ValueError):
        SearchAgent(
            **_champion_kwargs(),
            terminal_rollout_bagless_opponent_reply_aggregate="median",
        )
    bad_pool = _champion_kwargs()
    bad_pool["candidate_pool"] = "equity_score_union"
    with pytest.raises(ValueError):
        SearchAgent(**bad_pool, terminal_rollout_eval=True)


def test_terminal_rollout_inactive_outside_bag_window():
    view = Game.new(_lexicon(), seed=926999009).public_view()
    base = SearchAgent(**_champion_kwargs())
    candidate = SearchAgent(**_champion_kwargs(), terminal_rollout_eval=True)
    assert base.choose(view) == candidate.choose(view)
    assert candidate.last_stats is not None
    assert candidate.last_stats.terminal_rollout_active is False
    assert candidate.last_stats.terminal_rollout_worlds_completed == 0


def test_terminal_rollout_activation_and_support():
    view = _late_view()
    agent = SearchAgent(
        **_champion_kwargs(),
        terminal_rollout_eval=True,
        terminal_rollout_worlds=2,
        terminal_rollout_deadline_ms=500.0,
    )
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    support = native_rank_search_candidates(
        view, candidates=6, candidate_pool="equity"
    )
    assert any(move == candidate for candidate in support)
    stats = agent.last_stats
    assert stats is not None
    assert stats.terminal_rollout_active is True
    assert stats.terminal_rollout_worlds_completed >= 1
    assert stats.terminal_rollout_fallback is False
    assert stats.decision_deadline_overrun_ms == 0.0
    assert elapsed_ms < 2000.0
    assert agent.cumulative_terminal_rollout_decisions == 1


def test_terminal_rollout_bagless_window_activates_with_one_world():
    view = _bag0_view()
    agent = SearchAgent(
        **_champion_kwargs(),
        terminal_rollout_eval=True,
        terminal_rollout_worlds=8,
        terminal_rollout_deadline_ms=1000.0,
    )
    move = agent.choose(view)
    support = native_rank_search_candidates(
        view, candidates=24, candidate_pool="equity"
    )
    assert any(move == candidate for candidate in support)
    stats = agent.last_stats
    assert stats is not None
    assert stats.terminal_rollout_active is True
    assert stats.terminal_rollout_candidates == min(24, len(support))
    assert stats.terminal_rollout_worlds_completed == 1
    assert stats.terminal_rollout_fallback is False
    assert stats.decision_deadline_overrun_ms == 0.0
    assert agent.cumulative_terminal_rollout_decisions == 1


def test_terminal_rollout_bagless_opponent_response_planning():
    view = _bag0_view()
    agent = SearchAgent(
        **_champion_kwargs(),
        terminal_rollout_eval=True,
        terminal_rollout_bagless_candidates=6,
        terminal_rollout_bagless_opponent_replies=3,
        terminal_rollout_bagless_opponent_reply_aggregate="min",
        terminal_rollout_deadline_ms=1000.0,
    )
    move = agent.choose(view)
    support = native_rank_search_candidates(
        view, candidates=6, candidate_pool="equity"
    )
    assert any(move == candidate for candidate in support)
    stats = agent.last_stats
    assert stats is not None
    assert stats.terminal_rollout_active is True
    assert stats.terminal_rollout_candidates == min(6, len(support))
    assert stats.terminal_rollout_worlds_completed == 1
    assert stats.terminal_rollout_fallback is False
    assert stats.decision_deadline_overrun_ms == 0.0


def test_terminal_rollout_deadline_fallback():
    view = _late_view()
    moves = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    result = evaluate_candidates(
        view,
        list(moves),
        worlds=4,
        world_seed_base=1234567,
        deadline=time.perf_counter() - 1.0,
    )
    assert result["fallback"] is True
    assert result["worlds_completed"] == 0
    assert result["selected_index"] == 0


def test_public_world_is_deterministic_and_valid():
    view = _late_view()
    first = make_public_world(view, 987654321)
    second = make_public_world(view, 987654321)
    assert first.scores == second.scores
    assert [t.token() for t in first.racks[0]] == [t.token() for t in second.racks[0]]
    assert [t.token() for t in first.racks[1]] == [t.token() for t in second.racks[1]]
    assert [t.token() for t in first.bag] == [t.token() for t in second.bag]
    first.assert_tile_invariant()
