"""Audit and freeze the M655 public root cohort."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.board import Board
from scrabble_engine.tiles import Tile


VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = VAULT / "M-655_retry1_local_root_cohort.json"
IMPLEMENTATION_FREEZE = VAULT / "M-655_retry1_implementation_freeze_v2.json"
OUTPUT = VAULT / "M-655_retry1_root_freeze_v2.json"
EXPECTED_SEEDS = list(range(65520101, 65520111))
EXPECTED_PLIES = [0, 2, 4, 6]


def tile_count(root: dict) -> int:
    board_tiles = sum(token is not None for row in root["board"] for token in row)
    return board_tiles + len(root["rack"]) + sum(root["unseen"].values())


def hash_record(path: Path) -> dict:
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main() -> None:
    if not IMPLEMENTATION_FREEZE.is_file():
        raise FileNotFoundError("M655 implementation freeze missing")
    freeze = json.loads(IMPLEMENTATION_FREEZE.read_text(encoding="utf-8"))
    for item in freeze["files"]:
        path = Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"]
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise RuntimeError(f"M655 implementation freeze mismatch: {path}")
    data = json.loads(COHORT.read_text(encoding="utf-8"))
    if data["seeds"] != EXPECTED_SEEDS or len(data["groups"]) != 10:
        raise RuntimeError("unexpected M655 seed/group inventory")
    lexicon_path = Path(default_lexicon_path()).resolve()
    if str(lexicon_path) != data["lexicon_path"]:
        raise RuntimeError("NWL23 lexicon path changed")
    if hashlib.sha256(lexicon_path.read_bytes()).hexdigest() != data["lexicon_sha256"]:
        raise RuntimeError("NWL23 lexicon hash changed")
    lexicon = get_cached_lexicon(str(lexicon_path))
    details = []
    for group in data["groups"]:
        seed = int(group["seed"])
        expected_split = "development" if seed <= 65520105 else "heldout"
        roots = group["roots"]
        if group["split"] != expected_split or len(roots) != 4:
            raise RuntimeError(f"split/count mismatch for seed {seed}")
        for index, root in enumerate(roots):
            if root["seed"] != seed or root["player"] != 0 or root["source_ply"] != EXPECTED_PLIES[index]:
                raise RuntimeError(f"root identity mismatch for seed {seed}, root {index}")
            if root["split"] != expected_split or len(root["board"]) != 15 or any(len(row) != 15 for row in root["board"]):
                raise RuntimeError(f"root shape/split mismatch for seed {seed}, root {index}")
            if tile_count(root) != 100:
                raise RuntimeError(f"tile-count invariant failed for seed {seed}, root {index}")
            rack = tuple(Tile("?", True) if token == "?" else Tile(token.upper(), token.islower()) for token in root["rack"])
            if len(rack) != 7 or not root["unseen"]:
                raise RuntimeError(f"rack/unseen invalid for seed {seed}, root {index}")
            board = Board()
            for row_index, row in enumerate(root["board"]):
                for col_index, token in enumerate(row):
                    if token is not None:
                        tile = Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
                        board.grid[row_index][col_index] = tile
            board.sync_placed_count()
            legal_plays = generate_plays(board, rack, lexicon)
            if not legal_plays:
                raise RuntimeError(f"no legal play for seed {seed}, root {index}")
            details.append({"seed": seed, "root_index": index, "source_ply": root["source_ply"], "legal_rack_size": len(rack), "legal_move_count": len(legal_plays)})
    if len(details) != 40 or len({(d["seed"], d["source_ply"]) for d in details}) != 40:
        raise RuntimeError("root uniqueness/count gate failed")
    payload = {
        "experiment_id": "M-655",
        "implementation_freeze_sha256": hashlib.sha256(IMPLEMENTATION_FREEZE.read_bytes()).hexdigest(),
        "inputs": [hash_record(COHORT), hash_record(lexicon_path)],
        "development_games": 5,
        "heldout_games": 5,
        "root_count": len(details),
        "audited_roots": details,
    }
    OUTPUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"root_freeze": str(OUTPUT.relative_to(ROOT)), "roots": len(details), "integrity": "PASS"}, indent=2))


if __name__ == "__main__":
    main()
