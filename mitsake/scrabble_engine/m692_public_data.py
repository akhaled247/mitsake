"""Serialization helpers for M692 public-only predictor inputs."""
from __future__ import annotations

import hashlib
import json

from .board import Board
from .game import (
    ENDGAME_DOUBLE, ENDGAME_TRANSFER, MAX_GAME_SCORE, PublicView,
    _tile_from_token, public_unseen,
)
from .moves import Move
from .rules import Placement
from .tiles import DISTRIBUTION

FORBIDDEN_FIELDS = frozenset({
    "opponent_rack", "opponent_tiles", "hidden_rack", "actual_rack",
    "ordered_bag", "bag_order", "rack_label",
})
VIEW_FIELDS = frozenset({
    "board", "rack", "unseen", "opponent_rack_size", "bag_count", "scores",
    "player", "endgame_mode", "consecutive_zeros",
})
ROW_FIELDS = frozenset({
    "source_seed", "turn_index", "observer_seat", "previous_view",
    "previous_move", "current_view", "root_sha256",
})


def serialize_view(view) -> dict:
    return {
        "board": [[None if tile is None else tile.token() for tile in row]
                  for row in view.board.grid],
        "rack": sorted(tile.token() for tile in view.rack),
        "unseen": {token: int(count) for token, count in sorted(view.unseen.items()) if count},
        "opponent_rack_size": int(view.opponent_rack_size),
        "bag_count": int(view.bag_count),
        "scores": [int(score) for score in view.scores],
        "player": int(view.player),
        "endgame_mode": str(view.endgame_mode),
        "consecutive_zeros": int(view.consecutive_zeros),
    }


def deserialize_view(data: dict, lexicon) -> PublicView:
    if FORBIDDEN_FIELDS.intersection(data):
        raise ValueError("M692 public view contains a hidden-state field")
    if set(data) != VIEW_FIELDS:
        raise ValueError("M692 public view schema mismatch")
    for key, low, high in (
        ("player", 0, 1), ("opponent_rack_size", 1, 7), ("bag_count", 0, 86),
        ("consecutive_zeros", 0, 5),
    ):
        if type(data[key]) is not int or not low <= data[key] <= high:
            raise ValueError(f"invalid M692 {key}")
    if data["endgame_mode"] not in (ENDGAME_DOUBLE, ENDGAME_TRANSFER):
        raise ValueError("invalid M692 settlement mode")
    if len(data["scores"]) != 2 or any(
        type(x) is not int or abs(x) > MAX_GAME_SCORE for x in data["scores"]
    ):
        raise ValueError("invalid M692 scores")
    if not 1 <= len(data["rack"]) <= 7 or any(x not in DISTRIBUTION for x in data["rack"]):
        raise ValueError("invalid M692 rack")
    if not isinstance(data["unseen"], dict) or any(
        key not in DISTRIBUTION or type(n) is not int or n <= 0
        for key, n in data["unseen"].items()
    ):
        raise ValueError("invalid M692 unseen multiplicity")
    board = Board()
    if len(data["board"]) != 15 or any(len(row) != 15 for row in data["board"]):
        raise ValueError("M692 board must be 15 by 15")
    for r, row in enumerate(data["board"]):
        for c, token in enumerate(row):
            if token is not None:
                board.grid[r][c] = _tile_from_token(token)
    board.sync_placed_count()
    rack = tuple(_tile_from_token(token) for token in sorted(data["rack"]))
    try:
        unseen = public_unseen(board, rack)
    except RuntimeError as exc:
        raise ValueError("invalid public inventory") from exc
    if dict(unseen) != data["unseen"]:
        raise ValueError("M692 unseen differs from the public tile complement")
    view = PublicView(
        board=board, rack=rack, unseen=unseen,
        opponent_rack_size=data["opponent_rack_size"], bag_count=data["bag_count"],
        scores=tuple(data["scores"]), player=data["player"], lexicon=lexicon,
        endgame_mode=data["endgame_mode"], consecutive_zeros=data["consecutive_zeros"],
    )
    if sum(view.unseen.values()) != view.opponent_rack_size + view.bag_count:
        raise ValueError("M692 public unseen multiset does not conserve hidden tile count")
    return view


def serialize_move(move: Move) -> dict:
    if move.kind != "play":
        raise ValueError("M692 requires an observed play transition")
    return {
        "kind": "play",
        "placements": [{
            "row": int(p.row), "col": int(p.col), "letter": str(p.letter),
            "is_blank": bool(p.is_blank),
        } for p in move.placements],
    }


def deserialize_move(data: dict) -> Move:
    if set(data) != {"kind", "placements"}:
        raise ValueError("M692 public move schema mismatch")
    if any(set(p) != {"row", "col", "letter", "is_blank"} for p in data.get("placements", [])):
        raise ValueError("M692 public placement schema mismatch")
    if data.get("kind") != "play" or not data.get("placements"):
        raise ValueError("M692 transition must contain a public play")
    placements = tuple(Placement(
        int(p["row"]), int(p["col"]), str(p["letter"]), bool(p["is_blank"])
    ) for p in data["placements"])
    return Move(kind="play", placements=placements)


def public_transition_hash(row: dict) -> str:
    payload = {key: row[key] for key in (
        "source_seed", "turn_index", "observer_seat", "previous_view",
        "previous_move", "current_view",
    )}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def assert_public_row(row: dict) -> None:
    if FORBIDDEN_FIELDS.intersection(row):
        raise ValueError("M692 public cohort row contains a hidden-state field")
    if set(row) - ROW_FIELDS:
        raise ValueError("M692 public cohort row has an unknown field")
    for name in ("previous_view", "current_view"):
        if FORBIDDEN_FIELDS.intersection(row[name]):
            raise ValueError(f"M692 {name} contains a forbidden hidden-state field")
        view = row[name]
        if sum(int(count) for count in view["unseen"].values()) != (
                int(view["opponent_rack_size"]) + int(view["bag_count"])):
            raise ValueError(f"M692 {name} violates public unseen-tile conservation")
        if len(view["rack"]) != 7:
            raise ValueError(f"M692 {name} observer rack is not seven tiles")
    if row["previous_view"]["player"] != row["observer_seat"]:
        raise ValueError("M692 prior view player differs from observer seat")
    if row["current_view"]["player"] != row["observer_seat"]:
        raise ValueError("M692 current view player differs from observer seat")
    if int(row["current_view"]["bag_count"]) not in (1, 2, 3):
        raise ValueError("M692 selected row is outside the registered low-bag stratum")
    if int(row["turn_index"]) <= 0:
        raise ValueError("M692 turn index must be positive")
    if row["previous_move"].get("kind") != "play":
        raise ValueError("M692 previous transition is not a play")
