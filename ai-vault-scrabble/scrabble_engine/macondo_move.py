"""Parse Macondo shell play tokens into ``Move`` objects."""

from __future__ import annotations

import re

from .board import Board
from .lexicon import Lexicon
from .moves import Move, pass_move, parse_at, placements_from_word, score_placements
from .rules import IllegalMove

_COORD_WORD = re.compile(
    r"^(?P<coord>[0-9]+[A-Za-z]|[A-Za-z][0-9]+)\s+(?P<word>[A-Za-z.()?]+)(?:\s+(?P<score>\d+))?$"
)


def expand_dot_word(board: Board, coord: str, dotted: str) -> str:
    direction, row, col = parse_at(coord)
    letters: list[str] = []
    for character in dotted:
        if character == ".":
            tile = board.grid[row][col]
            if tile is None:
                raise IllegalMove("dot play missing board tile")
            letters.append(tile.letter.lower() if tile.is_blank else tile.letter)
        else:
            letters.append(character)
        if direction == "H":
            col += 1
        else:
            row += 1
    return "".join(letters)


def macondo_paren_word_to_dots(word: str) -> str:
    """Convert Macondo ``HOOK(E)`` tokens to dot-through notation."""
    out: list[str] = []
    index = 0
    while index < len(word):
        if word[index] == "(":
            end = word.index(")", index + 1)
            out.append(".")
            index = end + 1
        else:
            out.append(word[index])
            index += 1
    return "".join(out)


def parse_macondo_play_line(board: Board, line: str, lexicon: Lexicon) -> Move:
    text = line.strip()
    if not text:
        raise IllegalMove("empty macondo play")
    upper = text.upper()
    if upper == "PASS" or upper.startswith("PASS "):
        return pass_move()
    if upper.startswith("EXCH"):
        letters = "".join(ch for ch in text.split(maxsplit=1)[1] if ch.isalpha())
        return Move(kind="exchange", exchange=tuple(letters))
    match = _COORD_WORD.match(text)
    if not match:
        raise IllegalMove(f"unrecognized macondo play: {line!r}")
    coord = match.group("coord")
    dotted = macondo_paren_word_to_dots(match.group("word"))
    word = expand_dot_word(board, coord, dotted) if "." in dotted else dotted
    direction, placements = placements_from_word(board, coord, word)
    from .rules import placement_score_total

    score = placement_score_total(board, placements, lexicon, direction=direction)
    row, col = placements[0].row, placements[0].col
    main_word = match.group("word").replace(".", "").upper()
    return Move(
        kind="play",
        placements=tuple(placements),
        score=score,
        main_word=main_word,
        direction=direction,
        row=row,
        col=col,
    )
