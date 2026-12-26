"""R1-7: Rust search_choose matches Python SearchAgent (champion kwargs, no exact)."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, Game, PublicView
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


@pytest.mark.parametrize("engine", ["rust", "python"])
@pytest.mark.parametrize(
    ("opponent_score", "expected_override", "expected_spread"),
    [(150, True, 12), (162, False, 0)],
)
def test_immediate_winning_rackout_override_matches_terminal_game_score(
    monkeypatch, engine, opponent_score, expected_override, expected_spread
):
    lexicon = Lexicon(["RETINAS"])
    board = Board()
    rack = [Tile(letter) for letter in "RETINAS"]
    opponent_rack = [Tile(letter) for letter in "QJXVVWZ"]
    view = PublicView(
        board=board,
        rack=tuple(rack),
        unseen=Counter(tile.letter for tile in opponent_rack),
        opponent_rack_size=len(opponent_rack),
        bag_count=0,
        scores=(0, opponent_score),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    monkeypatch.setenv("SCRABBLE_ENGINE", engine)
    agent = SearchAgent(
        seed=21,
        candidates=1,
        trials=1,
        exact_endgame=False,
        immediate_rackout_override=True,
    )
    rng_before = agent.rng.getstate()
    move = agent.choose(view)
    assert move is not None and move.kind == "play"
    assert len(move.placements) == len(rack)
    assert agent.last_stats is not None
    assert agent.last_stats.immediate_rackout_override is expected_override
    if expected_override:
        assert agent.rng.getstate() == rng_before

    game = Game(lexicon, seed=21, endgame_mode=ENDGAME_DOUBLE)
    game.board = board
    game.racks = [list(rack), list(opponent_rack)]
    game.bag = []
    game.scores = [0, opponent_score]
    game.turn = 0
    game._play(move)
    assert game.over is True
    assert game.end_reason == "playout"
    assert game.scores[0] - game.scores[1] == expected_spread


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

