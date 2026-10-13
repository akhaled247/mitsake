"""Per-board move-generation context shared across racks (anchors + cross masks).

Legal move lists still depend on the rack; only board-static data is cached.
"""

from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, field

from .board import BOARD_SIZE, CENTER, ORTHOGONAL, Board, in_bounds
from .lexicon import Lexicon

_ALL_LETTERS = (1 << 26) - 1
_MAX_CONTEXTS = 128

# Instrumentation (reset in tests via clear_board_gen_context_cache).
context_lookups: int = 0
context_hits: int = 0

_context_lru: OrderedDict[tuple, BoardGenContext] = OrderedDict()


@dataclass
class BoardGenContext:
    """Anchors and lazy cross-check masks for one frozen board fingerprint."""

    fingerprint: tuple
    lexicon_key: int
    anchors: frozenset[tuple[int, int]]
    _cross_masks: dict[tuple[int, int, bool], int] = field(default_factory=dict)

    def cross_mask(self, board: Board, lexicon: Lexicon, row: int, col: int, horizontal: bool) -> int:
        key = (row, col, horizontal)
        cached = self._cross_masks.get(key)
        if cached is not None:
            return cached
        if horizontal:
            d_row, d_col = 1, 0
        else:
            d_row, d_col = 0, 1
        before: list[str] = []
        cursor_row = row - d_row
        cursor_col = col - d_col
        while in_bounds(cursor_row, cursor_col) and board.grid[cursor_row][cursor_col] is not None:
            before.append(board.grid[cursor_row][cursor_col].letter)
            cursor_row -= d_row
            cursor_col -= d_col
        before.reverse()
        after: list[str] = []
        cursor_row = row + d_row
        cursor_col = col + d_col
        while in_bounds(cursor_row, cursor_col) and board.grid[cursor_row][cursor_col] is not None:
            after.append(board.grid[cursor_row][cursor_col].letter)
            cursor_row += d_row
            cursor_col += d_col
        if not before and not after:
            mask = _ALL_LETTERS
        else:
            mask = lexicon.cross_letter_mask("".join(before), "".join(after))
        self._cross_masks[key] = mask
        return mask


def _lexicon_key(lexicon: Lexicon) -> int:
    return lexicon.cache_token()


def get_board_gen_context(board: Board, lexicon: Lexicon) -> BoardGenContext:
    global context_lookups, context_hits
    context_lookups += 1
    fp = board.fingerprint()
    cache_key = (fp, _lexicon_key(lexicon))
    ctx = _context_lru.get(cache_key)
    if ctx is not None:
        context_hits += 1
        _context_lru.move_to_end(cache_key)
        return ctx
    anchors = frozenset(_anchors(board))
    ctx = BoardGenContext(fingerprint=fp, lexicon_key=cache_key[1], anchors=anchors)
    _context_lru[cache_key] = ctx
    if len(_context_lru) > _MAX_CONTEXTS:
        _context_lru.popitem(last=False)
    return ctx


def clear_board_gen_context_cache() -> None:
    global context_lookups, context_hits
    _context_lru.clear()
    context_lookups = 0
    context_hits = 0


def _anchors(board: Board) -> set[tuple[int, int]]:
    if board.is_empty():
        return {(CENTER, CENTER)}
    anchors: set[tuple[int, int]] = set()
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if board.grid[row][col] is not None:
                continue
            for d_row, d_col in ORTHOGONAL:
                neighbor_row = row + d_row
                neighbor_col = col + d_col
                if in_bounds(neighbor_row, neighbor_col) and board.grid[neighbor_row][neighbor_col] is not None:
                    anchors.add((row, col))
                    break
    return anchors
