"""Frozen public-root and move serialization for M683 local experiments."""
from __future__ import annotations

from .moves import Move
from .rules import Placement


def action_record(move: Move) -> dict:
    return {
        "kind": move.kind,
        "placements": [[p.row, p.col, p.letter, p.is_blank] for p in move.placements],
        "score": move.score,
        "words": list(move.words),
        "main_word": move.main_word,
        "direction": move.direction,
        "row": move.row,
        "col": move.col,
        "exchange": list(move.exchange),
    }


def action_from_record(record: dict) -> Move:
    return Move(
        kind=record["kind"],
        placements=tuple(Placement(*item) for item in record.get("placements", [])),
        score=int(record.get("score", 0)),
        words=tuple(record.get("words", [])),
        main_word=record.get("main_word", ""),
        direction=record.get("direction", ""),
        row=int(record.get("row", -1)),
        col=int(record.get("col", -1)),
        exchange=tuple(record.get("exchange", [])),
    )
