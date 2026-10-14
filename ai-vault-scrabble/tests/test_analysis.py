"""One-position engine: your rack only, or both racks known."""

from __future__ import annotations

from pathlib import Path

import pytest

from scrabble_engine.analysis import analyze_position, board_from_cells, parse_rack
from scrabble_engine.lexicon import load_wordlist

ROOT = Path(__file__).resolve().parents[1]
TINY = str(ROOT / "tests" / "data" / "tiny.txt")


@pytest.fixture
def lexicon():
    return load_wordlist(TINY)


def test_empty_board_bingo(lexicon):
    result = analyze_position(lexicon, mode="mine", board_cells=[], rack_text="RETAINS")
    move = result["suggestion"]
    assert move["main_word"] == "RETAINS"
    assert move["score"] >= 50
    assert result["eval"]["points"] == pytest.approx(move["equity"], abs=0.05)
    assert result["eval"]["you_share"] > 0.5
    assert result["reply"] is None


def test_neutral_uses_known_reply(lexicon):
    result = analyze_position(
        lexicon,
        mode="neutral",
        board_cells=[],
        rack_text="RETAINS",
        opponent_rack_text="CAT",
        turn=0,
        your_score=10,
        opponent_score=40,
    )
    assert result["suggestion"]["main_word"] == "RETAINS"
    assert result["engine"] == "known-reply"
    assert result["eval"]["top"] == "Rack A"
    assert "known reply" in result["eval"]["detail"]
    assert result["eval"]["points"] < result["suggestion"]["equity"]


def test_neutral_other_side_to_move(lexicon):
    result = analyze_position(
        lexicon,
        mode="neutral",
        board_cells=[],
        rack_text="CAT",
        opponent_rack_text="RETAINS",
        turn=1,
    )
    assert result["suggestion"]["main_word"] == "RETAINS"
    assert result["eval"]["top"] == "Rack B"


def test_rejects_extra_blanks():
    cells = [{"row": i, "col": 0, "letter": "A", "is_blank": True} for i in range(3)]
    with pytest.raises(ValueError, match="blanks"):
        board_from_cells(cells)
        analyze_position(
            load_wordlist(TINY),
            mode="mine",
            board_cells=cells,
            rack_text="",
        )


def test_parse_rack_blank_and_limit():
    tiles = parse_rack("a?e")
    assert [tile.token() for tile in tiles] == ["A", "?", "E"]
    with pytest.raises(ValueError, match="maximum"):
        parse_rack("ABCDEFGH")
