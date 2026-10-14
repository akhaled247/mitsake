"""Python ↔ Rust bridge for EX-008 max-score move generation."""

from __future__ import annotations

from .board import BOARD_SIZE
from .lexicon import Lexicon, serialize_trie_for_native
from .move_gen_context import get_board_gen_context
from .moves import BestPlayResult, Move, PlaySearchSummary, _rack_counts
from .rules import Placement
from .tiles import Tile

_TRIE_KEY: int | None = None


def _ensure_trie(lexicon: Lexicon) -> None:
    """Reload the native trie when the Lexicon object changes.

    Name and path are not enough: in-memory lists share `memory` / None.
    ``id(lexicon)`` is not enough either: a collected object can give its id
    to the next lexicon, and the trie from the dead list would stay installed.
    """
    global _TRIE_KEY
    key = lexicon.cache_token()
    if _TRIE_KEY == key:
        return
    import scrabble_native

    scrabble_native.init_trie(serialize_trie_for_native(lexicon.root))
    _TRIE_KEY = key


def pack_board_cells(board) -> bytes:
    cells = bytearray(BOARD_SIZE * BOARD_SIZE)
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            tile = board.grid[row][col]
            if tile is None:
                continue
            if tile.is_blank and tile.letter == "?":
                raise ValueError("rack blank cannot appear on board")
            letter_idx = ord(tile.letter) - 64
            val = letter_idx | (0x80 if tile.is_blank else 0)
            cells[row * BOARD_SIZE + col] = val
    return bytes(cells)


def pack_cross_masks(board, lexicon: Lexicon) -> list[int]:
    ctx = get_board_gen_context(board, lexicon)
    masks: list[int] = []
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            for horizontal in (True, False):
                if board.grid[row][col] is not None:
                    masks.append(0)
                else:
                    masks.append(ctx.cross_mask(board, lexicon, row, col, horizontal))
    return masks


def native_max_play_score(board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon) -> PlaySearchSummary:
    import scrabble_native

    _ensure_trie(lexicon)
    counts = _rack_counts(rack)
    max_score, count = scrabble_native.max_play_score(
        pack_board_cells(board),
        counts,
        pack_cross_masks(board, lexicon),
    )
    return PlaySearchSummary(max_score=max_score, count=count)


def native_best_play(board, rack: tuple[Tile, ...] | list[Tile], lexicon: Lexicon) -> BestPlayResult:
    import scrabble_native

    _ensure_trie(lexicon)
    counts = _rack_counts(rack)
    packed = scrabble_native.best_play(
        pack_board_cells(board),
        counts,
        pack_cross_masks(board, lexicon),
    )
    if packed is None:
        return BestPlayResult(best=None, count=0)
    score, main_word, row, col, direction, placements_raw, count = packed
    placements = tuple(
        Placement(row_i, col_i, chr(ord("A") + letter_idx), is_blank)
        for row_i, col_i, letter_idx, is_blank in placements_raw
    )
    move = Move(
        kind="play",
        placements=placements,
        score=score,
        main_word=main_word,
        direction=direction,
        row=row,
        col=col,
    )
    return BestPlayResult(best=move, count=count)
