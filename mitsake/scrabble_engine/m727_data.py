"""M727 public/sealed telemetry split and root reconstruction."""
from __future__ import annotations

from collections import defaultdict

from .m692_public_data import FORBIDDEN_FIELDS

KEY_FIELDS = ("seed", "game_index", "turn_index")
PUBLIC_EVENT_FIELDS = (
    "seed", "game_index", "turn_index", "player", "search_seat", "agent_id",
    "move_kind", "move_notation", "move_words", "move_score", "board_before",
    "board_after", "bag_count_before", "bag_count_after", "scores_before",
    "scores_after", "public_view_before", "move_before",
)


def _key(row: dict) -> tuple[int, int, int]:
    return tuple(int(row[name]) for name in KEY_FIELDS)


def split_public_and_sealed(events: list[dict]) -> tuple[list[dict], list[dict]]:
    """Remove rack labels from public events and key them to the prior root."""
    public_rows: list[dict] = []
    sealed_rows: list[dict] = []
    latest_search_root: tuple[int, int, int] | None = None
    for event in events:
        if "acting_rack_before" in event and "public_view_before" in event:
            raise ValueError("a telemetry event contains both private and public rack captures")
        if event.get("agent_id") == "search":
            if "public_view_before" not in event or "move_before" not in event:
                raise ValueError("search event lacks its public root snapshot or selected move")
            root_key = _key(event)
            latest_search_root = root_key
        else:
            root_key = latest_search_root
            if "acting_rack_before" in event and root_key is not None:
                sealed_rows.append({
                    "root_key": list(root_key),
                    "rack": str(event["acting_rack_before"]),
                })

        row = {name: event[name] for name in PUBLIC_EVENT_FIELDS if name in event}
        if "acting_rack_before" in row:
            raise AssertionError("private rack leaked into public event")
        if "public_view_before" in row and FORBIDDEN_FIELDS.intersection(row["public_view_before"]):
            raise ValueError("public view contains a hidden-state field")
        public_rows.append(row)
    return public_rows, sealed_rows


def reconstruct_roots(public_rows: list[dict]) -> list[dict]:
    """Pair consecutive same-game SearchAgent observations without rack labels."""
    grouped: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for row in public_rows:
        grouped[(int(row["seed"]), int(row["game_index"]))].append(row)
    roots: list[dict] = []
    for (seed, game_index), rows in sorted(grouped.items()):
        rows.sort(key=lambda row: int(row["turn_index"]))
        search_rows = [
            row for row in rows
            if row.get("agent_id") == "search" and "public_view_before" in row
        ]
        by_turn = {int(row["turn_index"]): row for row in rows}
        for previous, current in zip(search_rows, search_rows[1:]):
            if int(current["turn_index"]) - int(previous["turn_index"]) != 2:
                continue
            if previous["move_before"].get("kind") != "play":
                continue
            opponent_turn = by_turn.get(int(previous["turn_index"]) + 1)
            if opponent_turn is None or opponent_turn.get("agent_id") == "search":
                continue
            roots.append({
                "root_key": [seed, game_index, int(current["turn_index"])],
                "previous_turn_index": int(previous["turn_index"]),
                "profile": str(opponent_turn["agent_id"]),
                "previous_view": previous["public_view_before"],
                "previous_move": previous["move_before"],
                "current_view": current["public_view_before"],
            })
    return roots


def attach_sealed_rack(root: dict, sealed_by_key: dict[tuple[int, int, int], str]) -> dict:
    """Join one hidden label only in the post-selection scoring stage."""
    key = tuple(int(value) for value in root["root_key"])
    rack = sealed_by_key.get(key)
    if rack is None:
        raise KeyError(f"no sealed rack for root key {key}")
    result = dict(root)
    result["actual_opponent_rack"] = rack
    return result
