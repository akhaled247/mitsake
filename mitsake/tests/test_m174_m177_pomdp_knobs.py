"""M-175/M-177: belief sampling + PV reorder knobs."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import pytest

from scrabble_engine.agents import SearchAgent, _reorder_pv_candidate_first
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.moves import generate_plays
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from pathlib import Path

OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def test_reorder_pv_candidate_first_moves_match_to_front():
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    from scrabble_engine.agents import _rank_search_candidates

    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(plays, view, candidates=6, candidate_pool="equity_score_union")
    key = ranked[2].placement_key()
    reordered = _reorder_pv_candidate_first(ranked, key)
    assert reordered[0].placement_key() == key


def test_leave_weighted_depth2_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=11,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        leave_weighted_rack_sample=0.25,
    )
    move = agent.choose(view)
    assert move is not None


def test_pv_first_depth2_smoke(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = Game.load(str(OPENING), lex)
    agent = SearchAgent(
        seed=12,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_pv_candidate_first=True,
    )
    first = agent.choose(game.public_view(0))
    assert first is not None
    second = agent.choose(game.public_view(0))
    assert second is not None
