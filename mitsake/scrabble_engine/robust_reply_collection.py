"""M673 label-free extraction of one legal public root per Macondo source game."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from typing import Any

from .board import Board
from .game import PublicView
from .lexicon import Lexicon
from .moves import generate_plays
from .tiles import DISTRIBUTION, Tile


def _root_state(event: dict[str, Any]) -> dict[str, Any]:
    board_rows = event.get("board_before")
    player = int(event["player"])
    rack_tokens = list(str(event["acting_rack_before"]))
    rack_sizes = list(map(int, event["rack_sizes_before"]))
    if len(rack_sizes) != 2 or len(rack_tokens) != 7 or rack_sizes[player] != 7:
        raise ValueError("acting rack state is not seven tiles")
    if not isinstance(board_rows, list) or len(board_rows) != 15 or any(len(row) != 15 for row in board_rows):
        raise ValueError("invalid board telemetry")

    unseen = Counter(DISTRIBUTION)
    board = Board()
    for row_idx, row in enumerate(board_rows):
        for col_idx, char in enumerate(row):
            if char == ".":
                continue
            if not char.isalpha() or len(char) != 1:
                raise ValueError("invalid board telemetry tile")
            blank = char.islower()
            board.place(row_idx, col_idx, Tile(char.upper(), blank))
            unseen["?" if blank else char.upper()] -= 1
    rack = tuple(
        Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
        for token in rack_tokens
    )
    for tile in rack:
        unseen["?" if tile.is_blank else tile.letter] -= 1
    if any(count < 0 for count in unseen.values()):
        raise ValueError("board and acting rack exceed the tile distribution")
    unseen += Counter()
    opponent_rack_size = rack_sizes[1 - player]
    bag_count = int(event["bag_count_before"])
    if sum(unseen.values()) != opponent_rack_size + bag_count:
        raise ValueError("public unseen tile count does not match bag plus opponent rack")

    return {
        "board_rows": board_rows,
        "rack": rack_tokens,
        "unseen": dict(sorted(unseen.items())),
        "opponent_rack_size": opponent_rack_size,
        "bag_count": bag_count,
        "scores": list(map(int, event["scores_before"])),
        "player": player,
        "consecutive_zeros": int(event.get("consecutive_zeros_before", 0)),
        "endgame_mode": "wespa_double",
    }


def _eligible(event: dict[str, Any], lexicon: Lexicon) -> tuple[dict[str, Any], int] | None:
    if event.get("agent_id") != "search" or "acting_rack_before" not in event:
        return None
    if event.get("game_over"):
        return None
    try:
        state = _root_state(event)
        board = Board()
        for r, row in enumerate(state["board_rows"]):
            for c, char in enumerate(row):
                if char != ".":
                    board.place(r, c, Tile(char.upper(), char.islower()))
        rack = tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower()) for t in state["rack"])
        view = PublicView(
            board=board,
            rack=rack,
            unseen=Counter(state["unseen"]),
            opponent_rack_size=state["opponent_rack_size"],
            bag_count=state["bag_count"],
            scores=tuple(state["scores"]),
            player=state["player"],
            lexicon=lexicon,
            endgame_mode=state["endgame_mode"],
            consecutive_zeros=state["consecutive_zeros"],
        )
        return state, len(generate_plays(view.board, view.rack, lexicon))
    except (KeyError, TypeError, ValueError):
        return None


def select_game_position(
    events: list[dict[str, Any]], *, profile: str, seed: int, lexicon: Lexicon
) -> dict[str, Any] | None:
    game_events = sorted(
        (event for event in events if int(event.get("seed", -1)) == seed),
        key=lambda event: int(event.get("turn_index", -1)),
    )
    candidates: list[dict[str, Any]] = []
    consecutive_zeros = 0
    for event in game_events:
        enriched = dict(event)
        enriched["consecutive_zeros_before"] = consecutive_zeros
        candidates.append(enriched)
        consecutive_zeros = consecutive_zeros + 1 if int(event.get("move_score", 0)) == 0 else 0
    candidates.sort(key=lambda event: hashlib.sha256(
        f"M673|candidate|{profile}|{seed}|{int(event.get('turn_index', -1))}".encode("utf-8")
    ).hexdigest())
    for event in candidates:
        eligible = _eligible(event, lexicon)
        if eligible is None:
            continue
        state, legal_count = eligible
        if legal_count < 12:
            continue
        identity = {
            "profile": profile,
            "seed": seed,
            "turn_index": int(event["turn_index"]),
            "state": state,
        }
        canonical = json.dumps(identity, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return {
            "position_id": f"M673-{profile}-{seed}-{int(event['turn_index']):03d}",
            "source_game_id": f"{profile}-{seed}",
            "profile": profile,
            "seed": seed,
            "turn_index": int(event["turn_index"]),
            "legal_plays": legal_count,
            "identity_sha256": hashlib.sha256(canonical).hexdigest(),
            "state": state,
        }
    return None


def assign_profile_splits(positions: list[dict[str, Any]]) -> None:
    by_profile: dict[str, list[dict[str, Any]]] = {}
    for position in positions:
        by_profile.setdefault(str(position["profile"]), []).append(position)
    for profile, rows in by_profile.items():
        ranked = sorted(rows, key=lambda row: hashlib.sha256(
            f"M673|split|{profile}|{int(row['seed'])}".encode("utf-8")
        ).hexdigest())
        split_at = len(ranked) // 2
        for index, row in enumerate(ranked):
            row["split"] = "development" if index < split_at else "heldout"
