"""Create frozen legal board/rack pairs from fixed M602 control turns."""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.tiles import DISTRIBUTION, Tile

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-602_control_panel.jsonl"
OUTPUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-603_reply_fixtures.json"
SNAPSHOTS = ((0, 8), (1, 8), (2, 8), (3, 8), (4, 8), (0, 16))


def board_from_rows(rows: list[str]) -> Board:
    board = Board()
    for row, line in enumerate(rows):
        for col, char in enumerate(line):
            if char == ".":
                continue
            board.place(row, col, Tile(char.upper(), char.islower()))
    return board


def rack_for(board: Board, lexicon, seed: int) -> list[Tile]:
    remaining = Counter(DISTRIBUTION)
    for row in board.grid:
        for tile in row:
            if tile is not None:
                remaining[tile.token()] -= 1
    pool = [tile for token, count in remaining.items() for tile in [token] * max(0, count)]
    rng = random.Random(seed)
    for _ in range(500):
        tokens = rng.sample(pool, 7)
        rack = [Tile("?", True) if token == "?" else Tile(token) for token in tokens]
        if native_list_plays(board, rack, lexicon):
            return rack
    raise RuntimeError(f"could not find a playable rack for fixture seed {seed}")


def main() -> None:
    source_bytes = SOURCE.read_bytes()
    records = [json.loads(line) for line in source_bytes.decode("utf-8").splitlines() if line]
    selected = {}
    for record in records:
        key = (record.get("game_index"), record.get("turn_index"))
        if key in SNAPSHOTS:
            selected.setdefault(key, record)
    missing = set(SNAPSHOTS) - set(selected)
    if missing:
        raise RuntimeError(f"missing M602 board snapshots: {sorted(missing)}")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    fixtures = []
    for snapshot_index, key in enumerate(SNAPSHOTS):
        rows = selected[key]["board_before"]
        board = board_from_rows(rows)
        for rack_slot in range(2):
            seed = 603_000 + snapshot_index * 10 + rack_slot
            rack = rack_for(board, lexicon, seed)
            legal_count = len(native_list_plays(board, rack, lexicon))
            fixtures.append({
                "fixture_id": f"m602-g{key[0]}-t{key[1]}-r{rack_slot}",
                "source_game_index": key[0],
                "source_turn_index": key[1],
                "board_rows": rows,
                "rack": [tile.token() for tile in rack],
                "rack_seed": seed,
                "legal_moves": legal_count,
            })
    payload = {
        "experiment_id": "M-603",
        "source_path": "M-602_control_panel.jsonl",
        "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "fixture_policy": "fixed turn keys and seeded rack draws; first playable rack per seed sequence",
        "fixtures": fixtures,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"fixture_count": len(fixtures), "source_sha256": payload["source_sha256"], "output": str(OUTPUT)}))


if __name__ == "__main__":
    main()
