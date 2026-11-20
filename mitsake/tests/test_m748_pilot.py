from __future__ import annotations

from types import SimpleNamespace

from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile


def test_cheap_pilot_matrix_keeps_worldwise_reply_values(monkeypatch):
    from scripts import m748_run_tier2

    calls = []

    def fake_batch(board, racks, lexicon):
        calls.append((board, racks, lexicon))
        return [SimpleNamespace(max_score=4), SimpleNamespace(max_score=6)]

    monkeypatch.setattr(m748_run_tier2, "native_max_play_score_batch", fake_batch)
    view = SimpleNamespace(
        board=Board(), rack=(Tile("A"),), lexicon=Lexicon(["AT"], name="fixture")
    )
    move = Move(kind="play", placements=(Placement(7, 7, "A", False),), score=10)
    worlds = [[Tile("B")], [Tile("C")]]

    matrix = m748_run_tier2.cheap_pilot_matrix(view, [move], worlds)

    assert matrix.tolist() == [[6.0, 4.0]]
    assert len(calls) == 1
    assert calls[0][1] is worlds
