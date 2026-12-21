from __future__ import annotations

from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon, default_lexicon_path
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile
from scripts.m1186_macondo_v1_custom_bot import _response, reconstruct_view


def _lexicon() -> Lexicon:
    path = default_lexicon_path()
    return Lexicon(path.read_text(encoding="utf-8").splitlines(), name="NWL23", path=str(path))


def test_reconstruct_view_from_macondo_gcg_play(tmp_path):
    gcg = tmp_path / "position.gcg"
    gcg.write_text(
        "#player1 p1 HastyBot\n"
        "#player2 p2 CustomBot\n"
        ">p1: EILUVYZ 8F IVY +18 18\n",
        encoding="utf-8",
    )

    view = reconstruct_view(gcg, "EGKLNOT", _lexicon())

    assert view.player == 1
    assert view.board.tile_count() == 3
    assert view.scores == (18, 0)
    assert view.bag_count == 83
    assert view.opponent_rack_size == 7
    assert len(view.rack) == 7
    assert sum(view.unseen.values()) == 90


def test_reconstruct_view_handles_exchange_and_blank_rack_token(tmp_path):
    gcg = tmp_path / "position.gcg"
    gcg.write_text(
        "#player1 p1 HastyBot\n"
        "#player2 p2 CustomBot\n"
        ">p1: ABCDEFG -ABC +0 0\n",
        encoding="utf-8",
    )

    view = reconstruct_view(gcg, "?HINORS", _lexicon())

    assert view.player == 1
    assert view.board.tile_count() == 0
    assert view.bag_count == 86
    assert view.scores == (0, 0)
    assert sum(view.unseen.values()) == 93


def test_reconstruct_view_uses_custom_seat_when_game_has_no_moves(tmp_path):
    gcg = tmp_path / "opening.gcg"
    gcg.write_text(
        "#player1 p1 HastyBot\n"
        "#player2 p2 CustomBot\n",
        encoding="utf-8",
    )

    view = reconstruct_view(gcg, "AEINRST", _lexicon())

    assert view.player == 1
    assert view.board.tile_count() == 0
    assert view.bag_count == 86


def test_reconstruct_view_accepts_player_two_as_opening_actor(tmp_path):
    gcg = tmp_path / "paired_second_game.gcg"
    gcg.write_text(
        "#player1 p1 SimmingBot\n"
        "#player2 p2 CustomBot\n"
        ">p2: EILUVYZ 8F IVY +18 18\n",
        encoding="utf-8",
    )

    view = reconstruct_view(gcg, "EGKLNOT", _lexicon())

    assert view.player == 0
    assert view.board.tile_count() == 3
    assert view.scores == (0, 18)
    assert view.bag_count == 83


def test_response_encodes_horizontal_play_and_blank_as_lowercase():
    move = Move(
        kind="play",
        placements=(
            Placement(row=7, col=7, letter="A", is_blank=False),
            Placement(row=7, col=8, letter="S", is_blank=True),
        ),
        score=20,
        direction="H",
    )

    assert _response(move) == {"action": "place", "position": "8H", "tiles": "As"}


def test_response_encodes_vertical_play_position():
    move = Move(
        kind="play",
        placements=(
            Placement(row=8, col=7, letter="A", is_blank=False),
            Placement(row=9, col=7, letter="S", is_blank=False),
        ),
        score=20,
        direction="V",
    )

    assert _response(move) == {"action": "place", "position": "H9", "tiles": "AS"}


def test_response_marks_board_through_tiles_and_starts_at_full_word_origin():
    board = Board()
    board.place(7, 7, Tile("N"))
    move = Move(
        kind="play",
        placements=(
            Placement(row=7, col=6, letter="A", is_blank=False),
            Placement(row=7, col=8, letter="E", is_blank=False),
        ),
        score=10,
        main_word="ANE",
        direction="H",
        row=7,
        col=6,
    )

    assert _response(move, board) == {"action": "place", "position": "8G", "tiles": "A.E"}
