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

def test_pareto_front_peeling_matches_full_dominance_reference(monkeypatch):
    lexicon = Lexicon(["AA"], name="enable1")
    game = Game.new(lexicon, seed=23)
    view = game.public_view(0)
    count = 24
    moves = []
    for index in range(count):
        row, col = divmod(index, 15)
        moves.append(
            Move(
                kind="play",
                score=(index * 7) % 11,
                main_word="AA",
                direction="H" if index % 2 == 0 else "V",
                row=row,
                col=col,
                placements=(Placement(row, col, "A", False),),
            )
        )
    score_by_id = {(m.placements[0].row, m.placements[0].col): m.score for m in moves}
    leave_by_id = {
        (m.placements[0].row, m.placements[0].col): float((i * 5) % 13)
        for i, m in enumerate(moves)
    }
    exposure_by_id = {
        (m.placements[0].row, m.placements[0].col): float((i * 3) % 17)
        for i, m in enumerate(moves)
    }
    equity_by_id = {
        (m.placements[0].row, m.placements[0].col): float((i * 13) % 29)
        for i, m in enumerate(moves)
    }
    monkeypatch.setattr(
        "scrabble_engine.agents.remaining_letters",
        lambda _rack, placements: [str(placements[0].row * 15 + placements[0].col)],
    )
    monkeypatch.setattr(
        "scrabble_engine.agents.leave_value", lambda letters, **_kwargs: leave_by_id[
            divmod(int(letters[0]), 15)
        ]
    )
    monkeypatch.setattr(
        "scrabble_engine.agents.exposure_penalty",
        lambda _board, placements: exposure_by_id[
            (placements[0].row, placements[0].col)
        ],
    )
    monkeypatch.setattr(
        "scrabble_engine.agents.equity",
        lambda _board, _rack, move, **_kwargs: equity_by_id[
            (move.placements[0].row, move.placements[0].col)
        ],
    )

    def move_id(move):
        return (move.placements[0].row, move.placements[0].col)

    def equity_key(move):
        return (equity_by_id[move_id(move)], move.score, tie_key(move))

    def dominates(a, b):
        return (
            a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2]
            and (a[0] > b[0] or a[1] > b[1] or a[2] < b[2])
        )

    def reference(candidate_moves, candidates):
        by_equity = sorted(candidate_moves, key=equity_key, reverse=True)[:candidates]
        by_score = sorted(
            candidate_moves, key=lambda m: (m.score, tie_key(m)), reverse=True
        )[:candidates]
        control = []
        seen_control = set()
        for move in by_equity + by_score:
            if move_id(move) not in seen_control:
                seen_control.add(move_id(move))
                control.append(move)
        target = len(control)
        metrics = [
            (
                move.score,
                leave_by_id[move_id(move)],
                exposure_by_id[move_id(move)] / 3.0,
            )
            for move in candidate_moves
        ]
        dominated = [[] for _ in candidate_moves]
        domination_count = [0] * len(candidate_moves)
        for i in range(len(candidate_moves)):
            for j in range(i + 1, len(candidate_moves)):
                if dominates(metrics[i], metrics[j]):
                    dominated[i].append(j)
                    domination_count[j] += 1
                elif dominates(metrics[j], metrics[i]):
                    dominated[j].append(i)
                    domination_count[i] += 1
        front = [i for i, count in enumerate(domination_count) if count == 0]
        selected = []
        while front and len(selected) < target:
            front.sort(key=lambda i: equity_key(candidate_moves[i]), reverse=True)
            selected.extend(front[: target - len(selected)])
            following = []
            for index in front:
                for below in dominated[index]:
                    domination_count[below] -= 1
                    if domination_count[below] == 0:
                        following.append(below)
            front = following
        return [move_id(candidate_moves[index]) for index in selected]

    for candidates in (1, 2, 4, 6):
        for rotation in (0, 1, 5, 11):
            ordered = moves[rotation:] + moves[:rotation]
            expected = reference(ordered, candidates)
            actual = [
                move_id(move)
                for move in _rank_search_candidates(
                    ordered, view, candidates=candidates,
                    candidate_pool="pareto_score_leave_exposure",
                )
            ]
            assert actual == expected


def test_native_pareto_candidate_support_matches_python_order():
    import pytest
    pytest.importorskip("scrabble_native")
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_rank_search_candidates

    lexicon = Lexicon(
        ["AT", "TA", "CAT", "ACT", "AA", "TAR", "RAT", "ART", "STAR", "ARTS",
         "TARS", "RATS", "SATE", "EATS", "TEAS", "SEAT", "SET", "TEA", "EAT",
         "ATE", "SAT", "AST", "TEA", "ATE"],
        name="enable1",
    )
    game = Game.new(lexicon, seed=7)
    view = game.public_view(0)
    plays = generate_plays(view.board, view.rack, lexicon)
    expected = _rank_search_candidates(
        plays, view, candidates=6, candidate_pool="pareto_score_leave_exposure"
    )
    actual = native_rank_search_candidates(
        view, candidates=6, candidate_pool="pareto_score_leave_exposure"
    )
    assert [move.placement_key() for move in actual] == [
        move.placement_key() for move in expected
    ]
