"""M-91: Rust depth-2 exports cap-hit and trial counters into SearchStats."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile
from collections import Counter

pytest.importorskip("scrabble_native")

WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE"])


def _view(board, rack):
    return PublicView(
        board=board,
        rack=tuple(rack),
        unseen=Counter({"E": 7, "S": 3, "R": 2, "A": 5, "T": 4}),
        opponent_rack_size=7,
        bag_count=40,
        scores=(0, 0),
        player=0,
        lexicon=WORDS,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def test_rust_depth2_cap_hit_zero_ms(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rack = [Tile("A"), Tile("T"), Tile("E"), Tile("S"), Tile("R"), Tile("I"), Tile("N")]
    agent = SearchAgent(
        seed=9,
        candidates=2,
        trials=2,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=0.0,
        candidate_pool="equity_score_union",
    )
    assert agent._rust_rollout_eligible()
    agent.choose(_view(Board(), rack))
    stats = agent.last_stats
    assert stats is not None
    assert stats.depth2_cap_hit is True
    assert stats.depth2_trials_full == 0
    assert stats.depth2_trials_fallback_depth1 == stats.simulations
    assert stats.completed_trials == stats.depth2_trials_full + stats.depth2_trials_fallback_depth1
    assert agent.cumulative_depth2_cap_hits == 1


def test_rust_depth2_full_trials_high_cap(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rack = [Tile("A"), Tile("T"), Tile("E"), Tile("S"), Tile("R"), Tile("I"), Tile("N")]
    agent = SearchAgent(
        seed=1,
        candidates=2,
        trials=1,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=1e9,
        candidate_pool="equity_score_union",
    )
    agent.choose(_view(Board(), rack))
    stats = agent.last_stats
    assert stats is not None
    assert stats.depth2_trials_full == stats.simulations
    assert stats.depth2_trials_fallback_depth1 == 0
    assert stats.completed_trials == stats.depth2_trials_full
    assert stats.depth2_cap_hit is False


@pytest.mark.parametrize(
    ("cap_ms", "expected_cap_hit", "expected_full", "expected_fallback", "expected_move"),
    [
        (
            0.0,
            True,
            0,
            4,
            "Move(kind='play', placements=(Placement(row=7, col=7, letter='T', is_blank=False), Placement(row=8, col=7, letter='E', is_blank=False), Placement(row=9, col=7, letter='A', is_blank=False)), score=6, words=('TEA',), main_word='TEA', direction='V', row=7, col=7, exchange=())",
        ),
        (
            1e9,
            False,
            4,
            0,
            "Move(kind='play', placements=(Placement(row=7, col=7, letter='T', is_blank=False), Placement(row=8, col=7, letter='E', is_blank=False), Placement(row=9, col=7, letter='A', is_blank=False)), score=6, words=('TEA',), main_word='TEA', direction='V', row=7, col=7, exchange=())",
        ),
    ],
)
def test_cap_meter_timing_telemetry_preserves_frozen_decision(
    monkeypatch, cap_ms, expected_cap_hit, expected_full, expected_fallback, expected_move
):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        seed=9,
        candidates=2,
        trials=2,
        exact_endgame=False,
        rollout_depth=2,
        rollout_depth_ms_cap=cap_ms,
        candidate_pool="equity_score_union",
    )
    move = agent.choose(
        _view(Board(), [Tile("A"), Tile("T"), Tile("E"), Tile("S"), Tile("R"), Tile("I"), Tile("N")])
    )
    stats = agent.last_stats
    assert stats is not None
    assert str(move) == expected_move
    assert stats.depth2_cap_hit is expected_cap_hit
    assert stats.depth2_trials_full == expected_full
    assert stats.depth2_trials_fallback_depth1 == expected_fallback
    assert stats.simulations == 4
    assert stats.completed_trials == expected_full + expected_fallback
    assert stats.depth2_cap_meter_elapsed_ms >= 0.0
    assert stats.native_search_call_ms + 0.05 >= stats.depth2_cap_meter_elapsed_ms
    assert stats.to_dict()["depth2_cap_meter_elapsed_ms"] == round(
        stats.depth2_cap_meter_elapsed_ms, 3
    )
