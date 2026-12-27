"""Handcrafted leave and exposure values.

These numbers are original placeholders for the first heuristic baseline.
They are not copied from Quackle or Macondo strategy files, and they are not
a trained evaluation. HY-001 tests whether this fixed function beats
maximum immediate score. Do not retune it against the same benchmark and
then treat the match as confirmatory.
"""

from __future__ import annotations

from .board import ORTHOGONAL, PREMIUMS, Board, in_bounds
from .moves import Move, tie_key
from .rules import IllegalMove, Placement
from .tiles import Tile

# Placeholder equity of keeping a tile, in points. A blank is worth far more
# than its face value of zero; Q and the heavy consonants are liabilities.
TILE_LEAVE: dict[str, float] = {
    "A": 0.8, "B": -0.5, "C": 0.2, "D": 0.5, "E": 1.0, "F": -0.6, "G": -0.2,
    "H": -0.8, "I": 0.7, "J": -2.0, "K": -0.5, "L": 0.6, "M": 0.2, "N": 0.6,
    "O": 0.5, "P": -0.3, "Q": -3.0, "R": 0.9, "S": 2.5, "T": 0.8, "U": 0.3,
    "V": -1.0, "W": -0.8, "X": -1.2, "Y": -0.4, "Z": -2.5, "?": 18.0,
}

OPEN_TW_PENALTY = 3.0
VOWELS = set("AEIOU")


def tile_leave(tile: Tile) -> float:
    if tile.is_blank:
        return TILE_LEAVE["?"]
    return TILE_LEAVE[tile.letter]


def _heuristic_leave_value(letters: list[str]) -> float:
    value = 0.0
    counts: dict[str, int] = {}
    for letter in letters:
        counts[letter] = counts.get(letter, 0) + 1
        value += TILE_LEAVE[letter]
    for letter, count in counts.items():
        if letter not in ("S", "E", "A", "I", "O", "?") and count > 1:
            value -= 1.5 * (count - 1)
        if letter in ("S", "E") and count > 2:
            value -= 1.0 * (count - 2)
    vowels = sum(1 for letter in letters if letter in VOWELS)
    consonants = sum(1 for letter in letters if letter not in VOWELS and letter != "?")
    if vowels == 0 and consonants >= 2:
        value -= 2.5
    if consonants == 0 and vowels >= 2:
        value -= 2.0
    if counts.get("Q", 0) and not counts.get("U", 0):
        value -= 5.0
    if counts.get("Q", 0) and counts.get("U", 0):
        value += 1.5
    return value


def leave_value(letters: list[str], *, lexicon_name: str | None = None) -> float:
    """Value of the tiles left on the rack after a play. `letters` uses '?' for a blank."""
    if not letters:
        return 0.0
    from .klv2_reader import klv2_leave

    macondo_leave = klv2_leave(letters, lexicon_name=lexicon_name)
    if macondo_leave is not None:
        return macondo_leave
    return _heuristic_leave_value(letters)


def exposure_penalty(board: Board, placements: tuple[Placement, ...] | list[Placement]) -> float:
    """Penalise a newly placed tile that sits next to an empty triple-word square."""
    new_squares = {(item.row, item.col) for item in placements}
    opened: set[tuple[int, int]] = set()
    for item in placements:
        for d_row, d_col in ORTHOGONAL:
            row = item.row + d_row
            col = item.col + d_col
            if not in_bounds(row, col) or (row, col) in new_squares:
                continue
            if board.grid[row][col] is None and PREMIUMS[row][col] == "TW":
                opened.add((row, col))
    return OPEN_TW_PENALTY * len(opened)


def remaining_letters(rack: tuple[Tile, ...] | list[Tile], placements: tuple[Placement, ...] | list[Placement]) -> list[str]:
    pool = list(rack)
    for placement in placements:
        found = None
        for index, tile in enumerate(pool):
            if placement.is_blank and tile.is_blank:
                found = index
                break
            if not placement.is_blank and not tile.is_blank and tile.letter == placement.letter:
                found = index
                break
        if found is None:
            raise IllegalMove("rack cannot cover the placed tiles")
        pool.pop(found)
    return ["?" if tile.is_blank else tile.letter for tile in pool]


def equity(
    board: Board,
    rack: tuple[Tile, ...] | list[Tile],
    move: Move,
    *,
    lexicon_name: str | None = None,
) -> float:
    if move.kind != "play":
        return -1_000_000.0
    leave = remaining_letters(rack, move.placements)
    from .klv2_reader import klv2_leave

    macondo_leave = klv2_leave(leave, lexicon_name=lexicon_name)
    if macondo_leave is not None:
        return move.score + macondo_leave
    return (
        move.score
        + _heuristic_leave_value(leave)
        - exposure_penalty(board, move.placements)
    )


