"""R1-10: SCRABBLE_ENGINE=rust delegates champion rollout to native code."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent, rust_engine_enabled
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile
from collections import Counter

pytest.importorskip("scrabble_native")

WORDS = Lexicon(["AT", "TA"])


def test_rust_engine_flag(monkeypatch):
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    assert rust_engine_enabled()
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    assert not rust_engine_enabled()
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    assert rust_engine_enabled()


def test_rust_search_uses_native_path(monkeypatch):
    view = PublicView(
        board=Board(),
        rack=(Tile("A"), Tile("T")),
        unseen=Counter({"E": 7}),
        opponent_rack_size=7,
        bag_count=50,
        scores=(0, 0),
        player=0,
        lexicon=WORDS,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    move = SearchAgent(seed=3, candidates=2, trials=2, exact_endgame=False).choose(view)
    assert move.kind == "play"
