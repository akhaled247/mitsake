"""Placement legality and scoring, independent of move generation."""

from __future__ import annotations

from dataclasses import dataclass

from .board import BOARD_SIZE, ORTHOGONAL, PREMIUMS, Board, in_bounds
from .lexicon import Lexicon
from .tiles import BINGO_BONUS, CENTER, LETTERS, face_value


class IllegalMove(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True, slots=True)
class Placement:
    row: int
    col: int
    letter: str
    is_blank: bool = False

    def token(self) -> str:
        return self.letter.lower() if self.is_blank else self.letter


@dataclass(frozen=True, slots=True)
class ScoredPlay:
    score: int
    words: tuple[str, ...]
    main_word: str
    direction: str
    row: int
    col: int


def _infer_direction(placements: list[Placement]) -> str:
    rows = {p.row for p in placements}
    cols = {p.col for p in placements}
    if len(rows) > 1 and len(cols) > 1:
        raise IllegalMove("tiles are not in one row or one column")
    if len(rows) == 1:
        return "H"
    return "V"


def score_placements(
    board: Board,
    placements: tuple[Placement, ...] | list[Placement],
    lexicon: Lexicon,
    *,
    direction: str | None = None,
    enforce_connection: bool = True,
) -> ScoredPlay:
    """Score a placement, or raise IllegalMove with a diagnostic reason.

    Premiums apply only to squares covered on this turn. A blank scores 0,
    including on a letter premium, but a word premium under a blank still
    multiplies the word. The 50-point bingo is added after multipliers.
    """
    played = list(placements)
    if not played:
        raise IllegalMove("no tiles placed")
    squares = [(p.row, p.col) for p in played]
    if len(set(squares)) != len(squares):
        raise IllegalMove("two tiles placed on the same square")
    for placement in played:
        if not in_bounds(placement.row, placement.col):
            raise IllegalMove("placement is off the board")
        if placement.letter not in LETTERS:
            raise IllegalMove(f"invalid letter {placement.letter}")
        if board.grid[placement.row][placement.col] is not None:
            raise IllegalMove(
                f"square {placement.row + 1}{chr(ord('A') + placement.col)} is already occupied"
            )

    axis = direction or _infer_direction(played)
    if axis not in ("H", "V"):
        raise IllegalMove(f"unknown direction {axis}")
    rows = {p.row for p in played}
    cols = {p.col for p in played}
    if axis == "H" and len(rows) != 1:
        raise IllegalMove("horizontal play is not on one row")
    if axis == "V" and len(cols) != 1:
        raise IllegalMove("vertical play is not on one column")

    placed = {(p.row, p.col): p for p in played}

    def occupant(row: int, col: int) -> tuple[str, bool] | None:
        fresh = placed.get((row, col))
        if fresh is not None:
            return fresh.letter, fresh.is_blank
        existing = board.grid[row][col]
        if existing is None:
            return None
        return existing.letter, existing.is_blank

    if axis == "H":
        row = played[0].row
        start = min(p.col for p in played)
        end = max(p.col for p in played)
        while start > 0 and board.grid[row][start - 1] is not None:
            start -= 1
        while end < BOARD_SIZE - 1 and board.grid[row][end + 1] is not None:
            end += 1
        span = [(row, col) for col in range(start, end + 1)]
    else:
        col = played[0].col
        start = min(p.row for p in played)
        end = max(p.row for p in played)
        while start > 0 and board.grid[start - 1][col] is not None:
            start -= 1
        while end < BOARD_SIZE - 1 and board.grid[end + 1][col] is not None:
            end += 1
        span = [(row, col) for row in range(start, end + 1)]

    faces: list[str] = []
    for row, col in span:
        found = occupant(row, col)
        if found is None:
            raise IllegalMove("gap in the main word")
        faces.append(found[0])
    main_word = "".join(faces)
    if len(main_word) < 2:
        raise IllegalMove(f"{main_word} is shorter than 2 letters")
    if main_word not in lexicon.words:
        raise IllegalMove(f"{main_word} is not in the lexicon")

    if enforce_connection:
        _require_connection(board, played, span)

    words: list[str] = [main_word]
    total = _score_word(span, occupant, placed)
    for placement in played:
        cross_span, cross_word = _cross_span(placement.row, placement.col, axis, occupant)
        if cross_word is None:
            continue
        if cross_word not in lexicon.words:
            raise IllegalMove(f"cross-word {cross_word} is not in the lexicon")
        words.append(cross_word)
        total += _score_word(cross_span, occupant, placed)

    if len(played) == 7:
        total += BINGO_BONUS

    origin_row, origin_col = span[0]
    return ScoredPlay(
        score=total,
        words=tuple(words),
        main_word=main_word,
        direction=axis,
        row=origin_row,
        col=origin_col,
    )


def _require_connection(board: Board, played: list[Placement], span: list[tuple[int, int]]) -> None:
    if board.is_empty():
        if not any(p.row == CENTER and p.col == CENTER for p in played):
            raise IllegalMove("opening move must cover the center square")
        return
    for row, col in span:
        if board.grid[row][col] is not None:
            return
    for placement in played:
        for d_row, d_col in ORTHOGONAL:
            neighbor_row = placement.row + d_row
            neighbor_col = placement.col + d_col
            if in_bounds(neighbor_row, neighbor_col) and board.grid[neighbor_row][neighbor_col] is not None:
                return
    raise IllegalMove("play does not touch an existing tile")


def _cross_span(
    row: int,
    col: int,
    axis: str,
    occupant,
) -> tuple[list[tuple[int, int]], str | None]:
    if axis == "H":
        d_row, d_col = 1, 0
    else:
        d_row, d_col = 0, 1
    start_row, start_col = row, col
    while in_bounds(start_row - d_row, start_col - d_col) and occupant(start_row - d_row, start_col - d_col):
        start_row -= d_row
        start_col -= d_col
    end_row, end_col = row, col
    while in_bounds(end_row + d_row, end_col + d_col) and occupant(end_row + d_row, end_col + d_col):
        end_row += d_row
        end_col += d_col
    if start_row == end_row and start_col == end_col:
        return [(row, col)], None
    span: list[tuple[int, int]] = []
    cursor_row, cursor_col = start_row, start_col
    while True:
        span.append((cursor_row, cursor_col))
        if cursor_row == end_row and cursor_col == end_col:
            break
        cursor_row += d_row
        cursor_col += d_col
    word = "".join(occupant(r, c)[0] for r, c in span)
    return span, word


def _score_word(span: list[tuple[int, int]], occupant, new_squares: dict) -> int:
    letter_sum = 0
    word_mult = 1
    for row, col in span:
        letter, is_blank = occupant(row, col)
        value = face_value(letter, is_blank)
        if (row, col) in new_squares:
            premium = PREMIUMS[row][col]
            if premium == "DL":
                value *= 2
            elif premium == "TL":
                value *= 3
            elif premium == "DW":
                word_mult *= 2
            elif premium == "TW":
                word_mult *= 3
        letter_sum += value
    return letter_sum * word_mult
