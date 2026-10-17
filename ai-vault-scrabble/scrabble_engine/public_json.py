"""JSON views of public game state (human player 0); used by tests and tooling."""

from __future__ import annotations

from collections import Counter

from .board import BOARD_SIZE, PREMIUMS
from .game import Game

HUMAN_PLAYER = 0
AI_PLAYER = 1


def premium_map_json() -> list[list[str]]:
    return [list(row) for row in PREMIUMS]


def _tile_json(tile) -> dict:
    return {
        "letter": tile.letter,
        "is_blank": tile.is_blank,
        "token": tile.token(),
        "value": tile.value,
    }


def _board_json(game: Game) -> list[list[dict | None]]:
    rows: list[list[dict | None]] = []
    for row in range(BOARD_SIZE):
        line: list[dict | None] = []
        for col in range(BOARD_SIZE):
            tile = game.board.grid[row][col]
            line.append(_tile_json(tile) if tile is not None else None)
        rows.append(line)
    return rows


def public_state(game: Game, *, last_ai_move: dict | None = None) -> dict:
    """State safe for a human client: own rack only, no opponent tiles."""
    view = game.public_view(HUMAN_PLAYER)
    rack = [_tile_json(tile) for tile in view.rack]
    return {
        "human_player": HUMAN_PLAYER,
        "ai_player": AI_PLAYER,
        "turn": game.turn,
        "your_turn": game.turn == HUMAN_PLAYER and not game.over,
        "ai_turn": game.turn == AI_PLAYER and not game.over,
        "scores": list(game.scores),
        "your_score": game.scores[HUMAN_PLAYER],
        "ai_score": game.scores[AI_PLAYER],
        "bag_count": view.bag_count,
        "opponent_rack_size": view.opponent_rack_size,
        "rack": rack,
        "board": _board_json(game),
        "premiums": premium_map_json(),
        "over": game.over,
        "end_reason": game.end_reason,
        "consecutive_zeros": game.consecutive_zeros,
        "endgame_mode": game.endgame_mode,
        "history": list(game.history),
        "can_exchange": view.bag_count >= 7 and not game.over,
        "last_ai_move": last_ai_move,
    }


def counter_to_json(counter: Counter) -> dict[str, int]:
    return {key: int(value) for key, value in sorted(counter.items())}
