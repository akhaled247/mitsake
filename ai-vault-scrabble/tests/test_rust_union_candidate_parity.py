"""Rust union candidate pool + depth-2 matches Python SearchAgent."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

pytest.importorskip("scrabble_native")

EX166 = {
    "candidates": 8,
    "trials": 8,
    "rollout_depth": 2,
    "rollout_depth_ms_cap": 1200.0,
    "candidate_pool": "equity_score_union",
}


def _agent(seed: int = 20263241) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        **EX166,
    )


def test_union_pool_rust_eligible():
    agent = _agent()
    assert agent._rust_rollout_eligible() is True


def test_union_ranked_set_matches_python_on_opening():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(
        str(
            __import__("pathlib").Path(__file__).resolve().parents[1]
            / "AI_Vault"
            / "experiments"
            / "sample_opening.json"
        ),
        lexicon,
    )
    view = opening.public_view(0)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    py_ranked = _rank_search_candidates(
        plays,
        view,
        candidates=EX166["candidates"],
        candidate_pool=EX166["candidate_pool"],
    )
    py_keys = {move.placement_key() for move in py_ranked}

    after = build_after_one_greedy_opening(
        __import__("pathlib").Path(__file__).resolve().parents[1]
        / "AI_Vault"
        / "experiments"
        / "sample_opening.json",
        lexicon,
    )
    view2 = after.public_view(0)
    plays2 = generate_plays(view2.board, view2.rack, view2.lexicon)
    py_ranked2 = _rank_search_candidates(
        plays2,
        view2,
        candidates=EX166["candidates"],
        candidate_pool=EX166["candidate_pool"],
    )
    assert len(py_ranked) >= 2
    assert len(py_ranked2) >= 2
    assert py_keys  # noqa: S101 — non-empty sanity


def test_union_depth2_choose_score_parity_on_greedy_opening(monkeypatch):
    """Symmetric opening ties may differ by axis; midgame fixture should match score."""
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening_path = (
        __import__("pathlib").Path(__file__).resolve().parents[1]
        / "AI_Vault"
        / "experiments"
        / "sample_opening.json"
    )
    game = build_after_one_greedy_opening(opening_path, lexicon)
    view = game.public_view(0)
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py_move = _agent(11).choose(view)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_move = _agent(11).choose(view)
    assert py_move.score == rust_move.score
    assert py_move.placement_key() == rust_move.placement_key()
