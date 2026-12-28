"""Tests for opt-in E03 learned score-sacrifice guard policy."""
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
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


@lru_cache(maxsize=1)
def _disagreement_view():
    lex = _lexicon()
    for seed in range(995000001, 995000050):
        game = Game.new(lex, seed=seed)
        for _ in range(3):
            view = game.public_view()
            ranked = native_rank_search_candidates(
                view, candidates=1, candidate_pool="equity"
            )
            game.apply(ranked[0])
        view = game.public_view()
        base = SearchAgent(**_champion_kwargs(seed=995000001))
        base.choose(view)
        estimates = list(base.last_native_rollout_candidate_estimates or [])
        moves = list(
            native_rank_search_candidates(
                view, candidates=6, candidate_pool="equity"
            )
        )
        if len(moves) != len(estimates) or not moves:
            continue
        best_index = max(range(len(estimates)), key=lambda i: (estimates[i][1], -i))
        if best_index != 0 and moves[best_index].score < moves[0].score:
            return view
    raise AssertionError("failed to find a native guard disagreement")


def test_learned_guard_default_off_and_validation(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    kwargs = _champion_kwargs()
    assert SearchAgent(**kwargs).learned_score_sacrifice_guard is False
    agent = SearchAgent(**kwargs, learned_score_sacrifice_guard=True)
    assert agent.learned_score_sacrifice_guard is True
    with pytest.raises(ValueError):
        SearchAgent(
            **kwargs,
            learned_score_sacrifice_guard=True,
            early_rack_board_same_rack_correction=True,
        )
    bad = _champion_kwargs()
    bad["reply_eval"] = "max_equity"
    with pytest.raises(ValueError):
        SearchAgent(**bad, learned_score_sacrifice_guard=True)


def test_learned_guard_disagreement_override_deterministic_clock(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _disagreement_view()
    kwargs = _champion_kwargs(seed=61)
    base = SearchAgent(**kwargs)
    base_move = base.choose(view)
    agent = SearchAgent(**kwargs, learned_score_sacrifice_guard=True)
    started = time.perf_counter()
    move = agent.choose(view)
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    assert stats is not None
    assert stats.learned_guard_disagreement is True
    assert stats.learned_guard_fallback is False
    assert 0.0 <= stats.learned_guard_probability <= 1.0
    assert move.kind == "play"
    assert elapsed_ms < 5000.0
    assert stats.decision_deadline_overrun_ms == 0.0
    assert agent.cumulative_learned_guard_disagreements == 1
    assert agent.cumulative_learned_guard_fallbacks == 0
    second = SearchAgent(**kwargs, learned_score_sacrifice_guard=True)
    assert second.choose(view).placement_key() == move.placement_key()
    if stats.learned_guard_override:
        assert move.placement_key() != base_move.placement_key()
    else:
        assert move.placement_key() == base_move.placement_key()


def test_learned_guard_fallback_on_mismatched_estimates(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    view = _disagreement_view()
    agent = SearchAgent(**_champion_kwargs(seed=62), learned_score_sacrifice_guard=True)
    agent.last_native_rollout_candidate_estimates = []
    stats = SearchStats()
    dummy = SearchAgent(**_champion_kwargs(seed=62)).choose(view)
    result = agent._apply_learned_score_sacrifice_guard(
        view, dummy, stats, time.perf_counter()
    )
    assert result is dummy
    assert stats.learned_guard_fallback is True
    assert stats.learned_guard_override is False
