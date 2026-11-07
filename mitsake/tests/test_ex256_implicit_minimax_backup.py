"""EX-256 fixed implicit-minimax backup wiring and coverage gates."""

from __future__ import annotations

from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.search_stats import SearchStats
from scrabble_engine.search_diagnostics import (
    aggregate_search_diagnostics,
    search_agent_game_diagnostics,
)
from scrabble_engine.tiles import Tile


def _view() -> PublicView:
    board = Board()
    board.place(7, 7, Tile("C"))
    return PublicView(
        board=board,
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"A": 3, "T": 3, "E": 2, "R": 2, "S": 2}),
        opponent_rack_size=2,
        bag_count=10,
        scores=(20, 15),
        player=0,
        lexicon=Lexicon(["AT", "TA", "CAT", "ACT", "TAC", "CTA", "TACT"]),
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )


def test_imm_backup_rejects_a_non_preregistered_court():
    with pytest.raises(ValueError, match="preregistered Rust exploration court"):
        SearchAgent(
            candidates=8,
            trials=64,
            rollout_depth=2,
            rollout_depth_ms_cap=6000,
            candidate_pool="equity_score_union",
            depth2_objective="imm_backup",
        )


def test_imm_backup_rust_channel_coverage_mix_and_fallback_are_reported(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    from scrabble_engine.native_bridge import native_search_choose_depth2

    agent = SearchAgent(
        seed=256,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=6000,
        exact_endgame=False,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity_score_union",
        depth2_objective="imm_backup",
    )
    stats = SearchStats()
    assert native_search_choose_depth2(_view(), agent, stats=stats) is not None
    agent._accumulate_decision_stats(stats)
    assert len(stats.imm_backup_candidate_coverage) >= 2
    assert sum(value >= 16 for value in stats.imm_backup_candidate_coverage) >= 2
    assert stats.imm_backup_active
    assert not stats.imm_backup_fallback
    for coverage, legacy, heuristic, mixed in zip(
        stats.imm_backup_candidate_coverage,
        stats.imm_backup_legacy_means,
        stats.imm_backup_heuristic_means,
        stats.imm_backup_mixed_means,
    ):
        expected = 0.75 * legacy + 0.25 * heuristic if coverage >= 16 else legacy
        assert mixed == pytest.approx(expected)
    assert stats.ismcts_root_values == []
    assert agent.cumulative_imm_backup_active_decisions == 1
    diagnostics = aggregate_search_diagnostics([search_agent_game_diagnostics(agent)])
    assert diagnostics["imm_backup_active_fraction"] == 1.0
    assert diagnostics["imm_backup_candidate_coverage_total"][: len(stats.imm_backup_candidate_coverage)] == stats.imm_backup_candidate_coverage
