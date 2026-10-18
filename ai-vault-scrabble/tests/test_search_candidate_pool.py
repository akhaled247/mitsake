"""SearchAgent candidate_pool modes."""

from __future__ import annotations

from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, Placement


def test_equity_score_union_includes_high_score_line(monkeypatch):
    lexicon = Lexicon(["AA"], name="enable1")
    game = Game.new(lexicon, seed=1)
    view = game.public_view(0)
    low = Move(kind="play", score=8, placements=(Placement(7, 7, "A", False),))
    high = Move(kind="play", score=20, placements=(Placement(7, 7, "Z", False),))

    def fake_equity(board, rack, move, **kwargs):
        return 100.0 if move.score == 8 else 50.0

    monkeypatch.setattr("scrabble_engine.agents.equity", fake_equity)
    monkeypatch.setattr("scrabble_engine.evaluate.equity", fake_equity)
    plays = [low, high]
    ranked_equity = _rank_search_candidates(plays, view, candidates=1, candidate_pool="equity")
    assert ranked_equity[0].score == 8
    ranked = _rank_search_candidates(plays, view, candidates=2, candidate_pool="equity_score_union")
    scores = {move.score for move in ranked}
    assert scores == {8, 20}


def test_search_agent_accepts_union_pool():
    agent = SearchAgent(candidate_pool="equity_score_union")
    assert agent.candidate_pool == "equity_score_union"
