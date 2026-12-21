"""M-967 frozen opt-in depth-2 + 2500 ms total-decision deadline package.

Constructor-only. No games, Macondo helper, official seeds, or benchmarks.
"""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent


def m967_search_kwargs() -> dict:
    return {
        "rollout_depth": 2,
        "rollout_depth_ms_cap": 2500.0,
        "total_decision_deadline_ms": 2500.0,
        "candidates": 12,
        "trials": 8,
        "candidate_pool": "equity_score_union",
        "reply_eval": "max_score",
        "rollout_utility": "legacy",
        "search_depth2_allocator": "uniform",
        "opponent_rack_model": "uniform",
        "exact_endgame": True,
        "exact_endgame_tile_threshold": 6,
        "reject_score_sacrifice_override": True,
        "search_parallel_rollouts": False,
    }


def test_m967_package_constructs_on_existing_depth2_deadline_contract():
    agent = SearchAgent(**m967_search_kwargs())
    assert agent.rollout_depth == 2
    assert agent.total_decision_deadline_ms == 2500.0
    assert agent.rollout_depth_ms_cap == 2500.0
    assert agent.candidates == 12
    assert agent.trials == 8
    assert agent.candidate_pool == "equity_score_union"
    assert agent.search_cooperative_movegen_deadline is True


def test_depth1_champion_can_use_cooperative_deadline():
    agent = SearchAgent(rollout_depth=1, total_decision_deadline_ms=2500.0,
                        candidates=6, trials=4)
    assert agent.total_decision_deadline_ms == 2500.0
    assert agent.search_cooperative_movegen_deadline is True
