"""M-969 opt-in depth-2 inner-eval score_exch (inner-ply exchanges).

Constructor and leave-selection regression only. No games, Macondo helper,
official seeds, or benchmarks.
"""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent


def m969_search_kwargs() -> dict:
    return {
        "rollout_depth": 2,
        "rollout_depth_ms_cap": 5000.0,
        "total_decision_deadline_ms": 5000.0,
        "candidates": 12,
        "trials": 8,
        "candidate_pool": "equity_score_union",
        "reply_eval": "max_score",
        "rollout_utility": "legacy",
        "search_depth2_allocator": "uniform",
        "opponent_rack_model": "uniform",
        "depth2_inner_eval": "score_exch",
        "exact_endgame": True,
        "exact_endgame_tile_threshold": 6,
        "reject_score_sacrifice_override": True,
        "search_parallel_rollouts": False,
    }


def test_m969_score_exch_package_constructs():
    agent = SearchAgent(**m969_search_kwargs())
    assert agent.rollout_depth == 2
    assert agent.depth2_inner_eval == "score_exch"
    assert agent.total_decision_deadline_ms == 5000.0
    assert agent.candidates == 12
    assert agent.trials == 8
    assert agent.candidate_pool == "equity_score_union"


def test_m969_score_exch_still_rejects_unknown_inner_eval():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=2, depth2_inner_eval="bogus")


def test_m969_score_exch_requires_depth2_or_4():
    with pytest.raises(ValueError, match="depth2_inner_eval"):
        SearchAgent(rollout_depth=1, depth2_inner_eval="score_exch")
