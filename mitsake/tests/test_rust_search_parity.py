"""R1-7: Rust search_choose matches Python SearchAgent (champion kwargs, no exact)."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile
from collections import Counter

pytest.importorskip("scrabble_native")

WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI"])


def _view(board, rack):
    return PublicView(
        board=board,
        rack=tuple(rack),
        unseen=Counter({"E": 7, "S": 3, "R": 2}),
        opponent_rack_size=7,
        bag_count=40,
        scores=(0, 0),
        player=0,
        lexicon=WORDS,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def _agent(seed: int = 5):
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
    )


def test_search_matches_python_opening(monkeypatch):
    game_rack = [Tile("A"), Tile("T"), Tile("E"), Tile("S"), Tile("R"), Tile("I"), Tile("N")]
    view = _view(Board(), game_rack)
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py_move = _agent().choose(view)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_move = _agent().choose(view)
    assert py_move.placement_key() == rust_move.placement_key()


def test_native_search_exposes_complete_per_root_means_without_changing_choice(monkeypatch):
    game_rack = [Tile("A"), Tile("T"), Tile("E"), Tile("S"), Tile("R"), Tile("I"), Tile("N")]
    view = _view(Board(), game_rack)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = _agent()
    chosen = agent.choose(view)
    estimates = agent.last_native_rollout_candidate_estimates
    assert chosen is not None
    assert 1 <= len(estimates) <= 6
    assert all(isinstance(score, int) and mean == mean for score, mean in estimates)
    assert agent.last_native_rollout_selected_index in range(len(estimates))
    scores = [score for score, _ in estimates]
    means = [mean for _, mean in estimates]
    native_index = __import__("scrabble_native").constrained_score_guard_index(scores, means)
    from scrabble_engine.agents import _constrained_rollout_choice_index

    assert native_index == _constrained_rollout_choice_index(scores, means)

