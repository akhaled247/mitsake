"""Export ``Game`` state to Macondo CGP (external move oracle only)."""

from __future__ import annotations

from .game import Game
from .tiles import Tile


def _encode_row(cells: list[Tile | None]) -> str:
    parts: list[str] = []
    index = 0
    while index < len(cells):
        if cells[index] is None:
            run = 0
            while index < len(cells) and cells[index] is None:
                run += 1
                index += 1
            parts.append(str(run))
        else:
            tile = cells[index]
            letter = tile.letter.lower() if tile.is_blank else tile.letter
            parts.append(letter)
            index += 1
    return "".join(parts)


def _rack_string(rack: list[Tile]) -> str:
    return "".join(tile.letter.lower() if tile.is_blank else tile.letter for tile in rack)


def game_to_cgp(game: Game, *, on_turn: int, lexicon: str = "ENABLE1", hide_opponent_rack: bool = True) -> str:
    """Build a CGP line for Macondo ``load cgp``.

    Macondo ``NewFromSnapshot`` assumes the player to move is index 0 (first rack
    and first score). This matches ``Game.ToCGP(formatForBot=true)``, which
    clears the opponent rack so unseen tiles stay in the bag.
    """
    rows = [_encode_row(game.board.grid[row]) for row in range(15)]
    board = "/".join(rows)
    racks = game.racks
    rack_on_turn = _rack_string(racks[on_turn])
    rack_opponent = "" if hide_opponent_rack else _rack_string(racks[1 - on_turn])
    scores = f"{game.scores[on_turn]}/{game.scores[1 - on_turn]}"
    zeroes = game.consecutive_zeros
    ops = f"lex {lexicon}; ld english;"
    return f"{board} {rack_on_turn}/{rack_opponent} {scores} {zeroes} {ops}"
