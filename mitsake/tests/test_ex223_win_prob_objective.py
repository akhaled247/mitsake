"""EX-223: depth-2 trials can be ranked by a fixed normal win probability."""

from __future__ import annotations

from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile


def test_win_prob_objective_rejects_incompatible_allocators():
    with pytest.raises(ValueError, match="incompatible"):
        SearchAgent(
            seed=1,
            rollout_depth=2,
            depth2_objective="win_prob",
            depth2_stop99=True,
        )


def test_rust_depth2_accepts_win_prob_objective():
    pytest.importorskip("scrabble_native")
    from scrabble_engine.native_bridge import native_search_choose_depth2

    lexicon = Lexicon(["AT", "CAT", "TA"])
    board = Board()
    board.place(7, 7, Tile("C"))
    view = PublicView(
        board=board,
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"E": 2, "R": 1, "S": 1}),
        opponent_rack_size=2,
        bag_count=2,
        scores=(40, 180),
        player=0,
        lexicon=lexicon,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )
    agent = SearchAgent(
        seed=4,
        candidates=2,
        trials=1,
        rollout_depth=2,
        exact_endgame=False,
        depth2_objective="win_prob",
    )
    assert native_search_choose_depth2(view, agent) is not None
