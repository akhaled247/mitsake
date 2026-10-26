from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.move_gen_context import clear_board_gen_context_cache, get_board_gen_context
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile


def test_board_gen_context_matches_uncached_cross_masks():
    lexicon = Lexicon(["CAT", "AT", "TA", "ACT", "CA"], name="tiny")
    board = Board()
    board.place(7, 7, Tile("C", False))
    board.place(7, 8, Tile("A", False))
    board.place(7, 9, Tile("T", False))
    clear_board_gen_context_cache()
    baseline = generate_plays(board, [Tile("S", False), Tile("E", False)], lexicon)
    clear_board_gen_context_cache()
    ctx = get_board_gen_context(board, lexicon)
    assert ctx.anchors
    cached = generate_plays(board, [Tile("S", False), Tile("E", False)], lexicon)
    assert [move.placement_key() for move in baseline] == [move.placement_key() for move in cached]


def test_context_cache_hits_across_racks():
    lexicon = Lexicon(["CAT", "AT", "TA", "ACT", "CA", "ACE"], name="tiny")
    board = Board()
    board.place(7, 7, Tile("C", False))
    board.place(7, 8, Tile("A", False))
    board.place(7, 9, Tile("T", False))
    clear_board_gen_context_cache()
    generate_plays(board, [Tile("S", False)], lexicon)
    generate_plays(board, [Tile("E", False)], lexicon)
    from scrabble_engine.move_gen_context import context_hits, context_lookups

    assert context_lookups == 2
    assert context_hits == 1
