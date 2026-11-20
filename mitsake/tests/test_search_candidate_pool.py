"""SearchAgent candidate_pool modes."""

from __future__ import annotations

from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, Placement, tie_key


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


def test_search_agent_accepts_strategic_abstraction_pool(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        candidate_pool="strategic_action_abstraction",
        rollout_depth=2,
        candidates=12,
        trials=48,
        rollout_depth_ms_cap=6000.0,
    )
    assert agent.candidate_pool == "strategic_action_abstraction"
    assert agent._rust_rollout_eligible() is True


def test_search_agent_accepts_pareto_score_leave_exposure_pool(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = SearchAgent(
        candidate_pool="pareto_score_leave_exposure",
        rollout_depth=2,
        candidates=12,
        trials=8,
        rollout_depth_ms_cap=1200.0,
    )
    assert agent.candidate_pool == "pareto_score_leave_exposure"
    assert agent._rust_rollout_eligible() is True


def test_pareto_support_keeps_tradeoffs_and_drops_dominated_move(monkeypatch):
    lexicon = Lexicon(["AA"], name="enable1")
    game = Game.new(lexicon, seed=18)
    view = game.public_view(0)
    moves = [
        Move(kind="play", score=30, main_word="AA", direction="H", row=0, col=0,
             placements=(Placement(0, 0, "A", False),)),
        Move(kind="play", score=20, main_word="AA", direction="H", row=0, col=1,
             placements=(Placement(1, 1, "A", False),)),
        Move(kind="play", score=10, main_word="AA", direction="H", row=0, col=2,
             placements=(Placement(2, 2, "A", False),)),
        Move(kind="play", score=5, main_word="AA", direction="H", row=0, col=3,
             placements=(Placement(3, 3, "A", False),)),
    ]
    leave_by_row = {0: 0.0, 1: 10.0, 2: 20.0, 3: -10.0}
    equity_by_row = {0: 100.0, 1: 70.0, 2: 90.0, 3: 80.0}
    monkeypatch.setattr(
        "scrabble_engine.agents.remaining_letters",
        lambda _rack, placements: [str(placements[0].row)],
    )
    monkeypatch.setattr(
        "scrabble_engine.agents.leave_value",
        lambda letters, **_kwargs: leave_by_row[int(letters[0])],
    )
    monkeypatch.setattr(
        "scrabble_engine.agents.exposure_penalty",
        lambda _board, placements: 6.0 if placements[0].row == 3 else 0.0,
    )
    monkeypatch.setattr(
        "scrabble_engine.agents.equity",
        lambda _board, _rack, move, **_kwargs: equity_by_row[move.placements[0].row],
    )

    support = _rank_search_candidates(
        moves, view, candidates=2, candidate_pool="pareto_score_leave_exposure"
    )
    assert len(support) == 3  # Same unique width as the equity/score union.
    assert {move.placements[0].row for move in support} == {0, 1, 2}


def test_strategic_abstraction_is_deterministic_and_preserves_anchor_moves(monkeypatch):
    lexicon = Lexicon(["AA", "AB", "AC"], name="enable1")
    game = Game.new(lexicon, seed=8)
    view = game.public_view(0)
    move_specs = [(10, "AA"), (14, "AB"), (6, "AC"), (28, "AA"), (2, "AB")]
    moves = []
    for index, (score, word) in enumerate(move_specs):
        tile = view.rack[index % len(view.rack)]
        letter = "A" if tile.is_blank else tile.letter
        moves.append(
            Move(
                kind="play",
                score=score,
                main_word=word,
                direction="H" if index % 2 == 0 else "V",
                row=7 + index // 4,
                col=6 + index % 4,
                placements=(Placement(7 + index // 4, 6 + index % 4, letter, tile.is_blank),),
            )
        )

    def fake_equity(board, rack, move, **kwargs):
        return float(100 - move.score)

    monkeypatch.setattr("scrabble_engine.agents.equity", fake_equity)
    monkeypatch.setattr("scrabble_engine.evaluate.equity", fake_equity)
    first = _rank_search_candidates(
        moves, view, candidates=2, candidate_pool="strategic_action_abstraction"
    )
    second = _rank_search_candidates(
        moves, view, candidates=2, candidate_pool="strategic_action_abstraction"
    )
    assert [move.placement_key() for move in first] == [move.placement_key() for move in second]
    assert len({move.placement_key() for move in first}) == len(first)
    equity_anchor = max(
        moves,
        key=lambda move: (fake_equity(view.board, view.rack, move), move.score, tie_key(move)),
    )
    assert first[0].placement_key() == equity_anchor.placement_key()
    assert max(moves, key=lambda move: (move.score, tie_key(move))).placement_key() in {
        move.placement_key() for move in first
    }
