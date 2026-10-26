"""Rust union candidate pool + depth-1/2 matches Python SearchAgent."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

from pathlib import Path

import pytest

from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays, native_rank_search_candidates
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

pytest.importorskip("scrabble_native")

ROOT = Path(__file__).resolve().parents[1]
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"

EX166 = {
    "candidates": 8,
    "trials": 8,
    "rollout_depth": 2,
    "rollout_depth_ms_cap": 1200.0,
    "candidate_pool": "equity_score_union",
}


def _agent(seed: int = 20263241, *, rollout_depth: int = 2) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        exact_endgame=False,
        reply_eval="max_score",
        rollout_utility="legacy",
        candidates=EX166["candidates"],
        trials=EX166["trials"],
        rollout_depth=rollout_depth,
        rollout_depth_ms_cap=EX166["rollout_depth_ms_cap"],
        candidate_pool=EX166["candidate_pool"],
    )


def _rank_keys(view, *, candidates: int, candidate_pool: str) -> list[tuple]:
    plays_py = native_list_plays(view.board, view.rack, view.lexicon)
    py_ranked = _rank_search_candidates(
        plays_py,
        view,
        candidates=candidates,
        candidate_pool=candidate_pool,
    )
    rust_ranked = native_rank_search_candidates(
        view,
        candidates=candidates,
        candidate_pool=candidate_pool,
    )
    py_keys = [move.placement_key() for move in py_ranked]
    rust_keys = [move.placement_key() for move in rust_ranked]
    assert py_keys == rust_keys
    return py_keys


def test_union_pool_rust_eligible():
    assert _agent()._rust_rollout_eligible() is True


def test_union_rank_parity_opening_and_midgame():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(OPENING), lexicon)
    _rank_keys(
        opening.public_view(0),
        candidates=EX166["candidates"],
        candidate_pool=EX166["candidate_pool"],
    )
    after = build_after_one_greedy_opening(OPENING, lexicon)
    keys = _rank_keys(
        after.public_view(0),
        candidates=EX166["candidates"],
        candidate_pool=EX166["candidate_pool"],
    )
    assert len(keys) >= 2


def test_equity_rank_parity_midgame():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    after = build_after_one_greedy_opening(OPENING, lexicon)
    _rank_keys(after.public_view(0), candidates=6, candidate_pool="equity")


def test_invalid_candidate_pool_raises():
    import scrabble_native

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    after = build_after_one_greedy_opening(OPENING, lexicon)
    view = after.public_view(0)
    from scrabble_engine.native_bridge import _ensure_trie, pack_board_cells, pack_cross_masks, _rack_counts

    _ensure_trie(view.lexicon)
    with pytest.raises(ValueError, match="not_a_pool"):
        scrabble_native.rank_search_candidates_py(
            pack_board_cells(view.board),
            _rack_counts(view.rack),
            pack_cross_masks(view.board, view.lexicon),
            8,
            "not_a_pool",
        )


def _choose_parity(monkeypatch, *, rollout_depth: int, seed: int = 11):
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view(0)
    agent = _agent(seed, rollout_depth=rollout_depth)
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py_move = agent.choose(view)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_move = agent.choose(view)
    assert py_move.score == rust_move.score
    assert py_move.placement_key() == rust_move.placement_key()


def test_union_depth2_choose_parity_on_greedy_opening(monkeypatch):
    _choose_parity(monkeypatch, rollout_depth=2)


def test_union_depth1_choose_parity_on_greedy_opening(monkeypatch):
    _choose_parity(monkeypatch, rollout_depth=1)
