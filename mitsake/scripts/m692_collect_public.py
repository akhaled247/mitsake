"""Collect one fresh label-blind M692 local public cohort."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-692_public_cohort.json"
SEEDS = tuple(range(6920201, 6920241))
MAX_PLIES = 120
sys.path.insert(0, str(ENGINE))

from scrabble_engine.agents import RandomAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m692_public_data import (  # noqa: E402
    assert_public_row, public_transition_hash, serialize_move, serialize_view,
)


def _board_after(view, move):
    board = view.board.copy()
    for placement in move.placements:
        from scrabble_engine.tiles import Tile
        board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return [[None if tile is None else tile.token() for tile in row] for row in board.grid]


class PublicProbe:
    def __init__(self, seat: int, source_seed: int, selected: set[int], rows: list[dict]):
        self.seat = seat
        self.source_seed = source_seed
        self.delegate = RandomAgent(seed=source_seed * 2 + seat)
        self.selected = selected
        self.rows = rows
        self.previous_view = None
        self.previous_move = None
        self.previous_post_move_board = None

    def choose(self, view):
        if (self.source_seed not in self.selected
                and self.previous_view is not None
                and self.previous_move is not None
                and self.previous_move.kind == "play"
                and self.previous_post_move_board is not None
                and self.previous_post_move_board != serialize_view(view)["board"]
                and view.bag_count in (1, 2, 3)
                and len(view.rack) == 7):
            # This probe receives no Game object. The runner supplies the turn
            # index through a seat-local counter.
            row = self.pending_row(view)
            assert_public_row(row)
            row["root_sha256"] = public_transition_hash(row)
            self.rows.append(row)
            self.selected.add(self.source_seed)
        move = self.delegate.choose(view)
        self.previous_view = view
        self.previous_move = move
        self.previous_post_move_board = _board_after(view, move) if move.kind == "play" else None
        return move

    def pending_row(self, view) -> dict:
        # The public turn index is the number of completed actions. It is passed
        # in via the seat-local counter advanced once per decision.
        turn_index = self.turn_index
        return {
            "source_seed": self.source_seed,
            "turn_index": int(turn_index),
            "observer_seat": self.seat,
            "previous_view": serialize_view(self.previous_view),
            "previous_move": serialize_move(self.previous_move),
            "current_view": serialize_view(view),
        }


def collect_one(seed: int, lexicon, rows: list[dict], selected: set[int]) -> dict:
    game = Game.new(lexicon, seed=seed)
    agents = [PublicProbe(seat, seed, selected, rows) for seat in (0, 1)]
    for agent in agents:
        agent.turn_index = 0
    plies = 0
    while not game.over and plies < MAX_PLIES:
        seat = game.turn
        agents[seat].turn_index = plies
        game.apply(agents[seat].choose(game.public_view(seat)))
        plies += 1
    return {"source_seed": seed, "plies": plies, "completed": bool(game.over),
            "eligible": seed in selected}


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite one-shot M692 cohort: {OUT}")
    lexicon_path = default_lexicon_path()
    lexicon = get_cached_lexicon(str(lexicon_path))
    rows: list[dict] = []
    selected: set[int] = set()
    started = time.monotonic()
    games = [collect_one(seed, lexicon, rows, selected) for seed in SEEDS]
    complete = all(game["completed"] for game in games)
    rows.sort(key=lambda row: (row["source_seed"], row["turn_index"], row["observer_seat"]))
    payload = {
        "experiment": "M692", "kind": "public-only local source cohort",
        "seed_frame": [SEEDS[0], SEEDS[-1]], "games_attempted": len(games),
        "games_complete": sum(game["completed"] for game in games),
        "eligible_game_groups": len(rows), "complete": complete,
        "hidden_rack_or_bag_order_serialized": False,
        "predictions_or_labels_computed": False,
        "lexicon_sha256": hashlib.sha256(lexicon_path.read_bytes()).hexdigest(),
        "elapsed_seconds": time.monotonic() - started,
        "game_rows": games, "rows": rows,
    }
    payload["collection_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items()
                      if key not in {"game_rows", "rows"}}, indent=2))
    if not complete or len(rows) < 20:
        raise SystemExit("M692 collection is infeasible; retire full block and keep labels sealed")


if __name__ == "__main__":
    main()
