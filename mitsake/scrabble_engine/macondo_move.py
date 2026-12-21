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
_SIU_COORD_SEPARATOR = re.compile(r"^([0-9]+[A-Za-z]|[A-Za-z][0-9]+)\.(?=[A-Za-z(])")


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
    """Convert parenthesized Macondo through runs to one dot per board tile."""
    out: list[str] = []
    index = 0
    while index < len(word):
        if word[index] == "(":
            end = word.find(")", index + 1)
            if end < 0:
                raise IllegalMove("unclosed parenthesized through run")
            run = word[index + 1 : end]
            if not run or not run.isalpha():
                raise IllegalMove("invalid parenthesized through run")
            out.extend("." for _ in run)
            index = end + 1
        else:
            if word[index] == ")":
                raise IllegalMove("unmatched parenthesized through run")
            out.append(word[index])
            index += 1
    return "".join(out)


def parse_macondo_play_line(board: Board, line: str, lexicon: Lexicon) -> Move:
    text = line.strip()
    if not text:
        raise IllegalMove("empty macondo play")
    text = _SIU_COORD_SEPARATOR.sub(r"\1 ", text, count=1)
    upper = text.upper()
    if upper in {"PASS", "(PASS)"} or upper.startswith("PASS "):
        return pass_move()
    siu_exchange = re.fullmatch(r"EX\.([A-Z?]+)", upper)
    if siu_exchange:
        return Move(kind="exchange", exchange=tuple(siu_exchange.group(1)))
    exchange = re.fullmatch(r"\(?EXCH\s+([A-Z?]+)\)?", upper)
    if exchange:
        return Move(kind="exchange", exchange=tuple(exchange.group(1)))
    match = _COORD_WORD.match(text)
    if not match:
        raise IllegalMove(f"unrecognized macondo play: {line!r}")
    coord = match.group("coord")
    _, word_row, word_col = parse_at(coord)
    dotted = macondo_paren_word_to_dots(match.group("word"))
    word = expand_dot_word(board, coord, dotted) if "." in dotted else dotted
    direction, placements = placements_from_word(board, coord, word)
    from .rules import placement_score_total

    score = placement_score_total(board, placements, lexicon, direction=direction)
    # Keep board-through letters in the main word. `placements_from_word`
    # omits occupied squares from placements, but notation round-tripping needs
    # the full word length so trailing plays after a through run are preserved.
    main_word = word.upper()
    return Move(
        kind="play",
        placements=tuple(placements),
        score=score,
        main_word=main_word,
        direction=direction,
        row=word_row,
        col=word_col,
    )
