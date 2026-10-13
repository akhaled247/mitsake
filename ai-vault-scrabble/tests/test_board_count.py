from scrabble_engine.board import Board
from scrabble_engine.tiles import Tile


def test_placed_count_tracks_place_and_copy():
    board = Board()
    assert board.is_empty()
    board.place(7, 7, Tile("A"))
    assert board.tile_count() == 1
    assert not board.is_empty()
    clone = board.copy()
    assert clone.tile_count() == 1
    clone.place(7, 8, Tile("T"))
    assert board.tile_count() == 1
    assert clone.tile_count() == 2


def test_sync_placed_count_after_bulk_load():
    board = Board()
    board.grid[0][0] = Tile("A")
    board.grid[14][14] = Tile("Z")
    board.sync_placed_count()
    assert board.tile_count() == 2


def test_fingerprint_changes_when_board_changes():
    board = Board()
    empty_fp = board.fingerprint()
    board.place(7, 7, Tile("A"))
    assert board.fingerprint() != empty_fp
    clone = board.copy()
    assert clone.fingerprint() == board.fingerprint()
