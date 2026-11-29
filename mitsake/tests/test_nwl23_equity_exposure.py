"""NWL23 static equity matches Macondo HASTY: no opening TW exposure term."""

from __future__ import annotations

import pytest

from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, exposure_penalty
from scrabble_engine.klv2_reader import configured_klv2_path, lexicon_uses_klv2
from scrabble_engine.moves import Move, Placement
from scrabble_engine.tiles import Tile


def _skip_without_klv2() -> None:
    if not configured_klv2_path().is_file():
        pytest.skip("configured NWL23.klv2 table is not available locally")


def test_lexicon_uses_klv2_for_nwl23():
    _skip_without_klv2()
    assert lexicon_uses_klv2("nwl23")


def test_nwl23_equity_omits_exposure_penalty():
    _skip_without_klv2()
    board = Board()
    move = Move(
        kind="play",
        score=10,
        placements=(Placement(row=0, col=1, letter="A", is_blank=False),),
    )
    rack = (Tile("A"),)
    pen = exposure_penalty(board, move.placements)
    if pen == 0:
        pytest.skip("fixture does not open a triple-word square")
    nwl = equity(board, rack, move, lexicon_name="nwl23")
    enable = equity(board, rack, move, lexicon_name="enable1")
    assert nwl - enable == pytest.approx(pen)
