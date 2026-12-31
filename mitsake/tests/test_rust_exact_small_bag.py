"""Tests for exact small-bag hidden-world enumeration in SearchAgent depth-1."""
from __future__ import annotations

import time
from functools import lru_cache

import pytest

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


def _view_at_bag(seed_start: int, predicate):
    lex = _lexicon()
    for seed in range(seed_start, seed_start + 200):
        game = Game.new(lex, seed=seed)
        for _ in range(200):
            if game.over:
                break
            view = game.public_view()
            if predicate(view):
                return view
            ranked = native_rank_search_candidates(
                view, candidates=1, candidate_pool="equity"
            )
            if not ranked:
                break
            game.apply(ranked[0])
    raise AssertionError("failed to find requested bag view")


@lru_cache(maxsize=1)
def _bag0_guard_view():
    return _view_at_bag(
        978100003,
        lambda view: int(view.bag_count) == 0
        and len(view.rack) + int(view.opponent_rack_size) > 6,
    )


@lru_cache(maxsize=1)
def _small_bag_view():
    return _view_at_bag(
        978000004,
        lambda view: 1 <= int(view.bag_count) <= 3,
    )


def test_exact_small_bag_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(**_champion_kwargs(), exact_small_bag_enumeration_max=3)
    assert agent.exact_small_bag_enumeration_max == 3
    assert SearchAgent(**_champion_kwargs()).exact_small_bag_enumeration_max == 0
    with pytest.raises(ValueError):
        SearchAgent(**_champion_kwargs(), exact_small_bag_enumeration_max=7)
    with pytest.raises(ValueError):
        SearchAgent(**_champion_kwargs(), exact_small_bag_enumeration_max=-1)
    with pytest.raises(ValueError):
        kwargs = _champion_kwargs()
        kwargs["candidate_pool"] = "equity_score_union"
        SearchAgent(**kwargs, exact_small_bag_enumeration_max=3)
    with pytest.raises(ValueError):
        kwargs = _champion_kwargs()
        kwargs["rollout_depth"] = 2
        SearchAgent(**kwargs, exact_small_bag_enumeration_max=3)
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    with pytest.raises(ValueError):
        SearchAgent(**_champion_kwargs(), exact_small_bag_enumeration_max=3)


def test_exact_small_bag_matches_champion_on_bag0_guard_case(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _bag0_guard_view()
    champion = SearchAgent(**_champion_kwargs(seed=401))
    native_move = champion.choose(view)
    exact_agent = SearchAgent(
        **_champion_kwargs(seed=401), exact_small_bag_enumeration_max=6
    )
    stats = SearchStats()
    exact_move = exact_agent._choose_exact_small_bag(
        view, stats, time.perf_counter()
    )
    assert exact_move == native_move
    assert stats.exact_small_bag_active is True
    assert stats.exact_small_bag_worlds == 1
    assert stats.exact_small_bag_candidates >= 1
    assert stats.exact_small_bag_elapsed_ms > 0.0


def test_exact_small_bag_activation_determinism_and_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _small_bag_view()
    assert 1 <= int(view.bag_count) <= 3
    common = dict(
        **_champion_kwargs(seed=402), exact_small_bag_enumeration_max=3
    )
    started = time.perf_counter()
    a = SearchAgent(**common)
    move_a = a.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    b = SearchAgent(**common)
    move_b = b.choose(view)
    assert move_a == move_b
    assert move_a is not None and move_a.kind == "play"
    stats = a.last_stats
    assert stats is not None
    assert stats.exact_small_bag_active is True
    assert stats.exact_small_bag_worlds > 1
    assert stats.exact_small_bag_candidates >= 1
    assert stats.exact_small_bag_elapsed_ms > 0.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert elapsed_ms < 2000.0
    assert a.cumulative_exact_small_bag_decisions == 1
    assert a.cumulative_exact_small_bag_worlds == stats.exact_small_bag_worlds
    assert a.cumulative_exact_small_bag_candidates == stats.exact_small_bag_candidates
    assert b.last_stats is not None
    assert b.last_stats.exact_small_bag_worlds == stats.exact_small_bag_worlds
    assert b.last_stats.exact_small_bag_candidates == stats.exact_small_bag_candidates
    assert b.last_stats.exact_small_bag_elapsed_ms >= 0.0
