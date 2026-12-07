"""S3-D2: Rust depth-2 rollout matches Python SearchAgent on fixed fixtures."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent, generate_plays
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile
from collections import Counter

pytest.importorskip("scrabble_native")

WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE"])


def _view(board, rack, *, bag_count=40):
    return PublicView(
        board=board,
        rack=tuple(rack),
        unseen=Counter({"E": 7, "S": 3, "R": 2, "A": 5, "T": 4}),
        opponent_rack_size=7,
        bag_count=bag_count,
        scores=(0, 0),
        player=0,
        lexicon=WORDS,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )


def _depth2_agent(seed: int = 11):
    return SearchAgent(
        seed=seed,
        candidates=4,
        trials=3,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=2,
        rollout_depth_ms_cap=2500.0,
        reject_score_sacrifice_override=True,
    )


def test_depth2_search_matches_python_opening(monkeypatch):
    rack = [Tile("A"), Tile("T"), Tile("E"), Tile("S"), Tile("R"), Tile("I"), Tile("N")]
    view = _view(Board(), rack)
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py_move = _depth2_agent().choose(view)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_move = _depth2_agent().choose(view)
    assert py_move.placement_key() == rust_move.placement_key()


def test_legacy_depth2_opening_candidate_means_match_python(monkeypatch):
    """Refill order is part of the shared RNG stream; means must match, not just the argmax."""
    rack = [Tile("A"), Tile("T"), Tile("E"), Tile("S"), Tile("R"), Tile("I"), Tile("N")]
    view = _view(Board(), rack)
    kwargs = dict(
        seed=11,
        candidates=4,
        trials=3,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=2,
        rollout_depth_ms_cap=2500.0,
        reject_score_sacrifice_override=True,
        decision_trace=True,
    )
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py_agent = SearchAgent(**kwargs)
    py_move = py_agent.choose(view)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_agent = SearchAgent(**kwargs)
    rust_move = rust_agent.choose(view)
    py_means = [row["mean_utility"] for row in py_agent.last_decision_diagnostics["candidates"]]
    rust_means = [row["mean_utility"] for row in rust_agent.last_decision_diagnostics["candidates"]]
    assert py_move.placement_key() == rust_move.placement_key()
    assert rust_means == pytest.approx(py_means)


def test_depth2_pair_trial_samples_rust_is_deterministic_and_legal(monkeypatch):
    """Paired complete worlds intentionally change the Rust pair-sampling policy."""
    rack = [Tile("A"), Tile("T"), Tile("E"), Tile("S"), Tile("R"), Tile("I"), Tile("N")]
    view = _view(Board(), rack)
    kwargs = dict(
        seed=11,
        candidates=4,
        trials=3,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=2,
        rollout_depth_ms_cap=2500.0,
        reject_score_sacrifice_override=True,
        pair_trial_samples=True,
        candidate_pool="equity_score_union",
    )
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_agent = SearchAgent(**kwargs)
    assert rust_agent._rust_rollout_eligible()
    rust_move = rust_agent.choose(view)
    repeated_move = SearchAgent(**kwargs).choose(view)
    legal_keys = {move.placement_key() for move in generate_plays(view.board, view.rack, view.lexicon)}
    assert rust_move.placement_key() in legal_keys
    assert rust_move.placement_key() == repeated_move.placement_key()
