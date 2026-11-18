"""M657 deterministic NWL23 self-play collection and feature extraction.

The collector writes separate raw split directories. ``build`` deliberately
accepts only training/validation; held-out test reconstruction has a separate
command requiring a model freeze manifest.
"""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = VAULT / "M-657_data"
MACONDO = REPO / ".tools" / "macondo-v0.13.8"
MACONDO_EXE = MACONDO / "macondo.exe"
LEXICON_PATH = ROOT / "lexicons" / "nwl23.txt"
SEED_START = 20271228
SPLITS = {
    "training": (SEED_START, 1400),
    "validation": (SEED_START + 1400, 300),
    "test": (SEED_START + 1700, 300),
}
COLLECTION_CAP_SECONDS = 3600.0

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import BOARD_SIZE, PREMIUMS, Board
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.move_gen_context import get_board_gen_context
from scrabble_engine.tiles import DISTRIBUTION, Tile


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def seed_bytes(seed_id: int) -> bytes:
    return hashlib.sha256(
        f"mitsake:M657:game-seed:{seed_id}".encode("utf-8")
    ).digest()


def game_uid(seed_id: int) -> str:
    return "seed:" + base64.urlsafe_b64encode(seed_bytes(seed_id)).decode("ascii").rstrip("=")


def prepare(out_dir: Path) -> dict[str, Any]:
    _refuse_reuse_after_collection_attempt(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    schema = feature_schema()
    schema_path = out_dir / "feature_schema.json"
    schema_path.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    files = {}
    for split, (start, count) in SPLITS.items():
        split_dir = out_dir / split
        split_dir.mkdir(parents=True, exist_ok=True)
        seed_path = split_dir / "seeds.txt"
        lines = ["# Deterministic game seeds (base64 URL-safe encoded, 32 bytes each)"]
        lines.extend(
            base64.urlsafe_b64encode(seed_bytes(seed_id)).decode("ascii").rstrip("=")
            for seed_id in range(start, start + count)
        )
        seed_path.write_text("\n".join(lines) + "\n", encoding="ascii")
        config = {
            "description": f"M657 {split} NWL23 HASTY_BOT self-play dataset",
            "experimentId": f"M657-{split}",
            "lexicon": "NWL23",
            "letterDistribution": "English",
            "numGames": count,
            "threads": 1,
            "outputDir": str(split_dir.resolve()),
            "block": True,
            "seedFile": str(seed_path.resolve()),
            "deterministic": True,
            "gamePairs": False,
            "player1": {"botCode": "HASTY_BOT"},
            "player2": {"botCode": "HASTY_BOT"},
        }
        config_path = split_dir / "autoplay.config.json"
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        files[split] = {
            "seed_start": start,
            "seed_count": count,
            "seed_file": str(seed_path),
            "seed_file_sha256": sha256(seed_path),
            "config_file": str(config_path),
            "config_sha256": sha256(config_path),
        }
    manifest = {
        "experiment_id": "M-657",
        "status": "PREPARED_NOT_COLLECTED",
        "seed_derivation": "SHA256(UTF8('mitsake:M657:game-seed:<decimal-id>'))",
        "lexicon": "NWL23",
        "opponents": ["HASTY_BOT", "HASTY_BOT"],
        "threads": 1,
        "collection_cap_seconds": COLLECTION_CAP_SECONDS,
        "splits": files,
        "feature_schema": {"path": str(schema_path), "sha256": sha256(schema_path)},
    }
    manifest_path = out_dir / "collection_inputs.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest["manifest_path"] = str(manifest_path)
    manifest["manifest_sha256"] = sha256(manifest_path)
    return manifest


def feature_schema() -> dict[str, Any]:
    squares = [f"occupied_letter_{letter}" for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
    squares.append("occupied_blank")
    squares.extend(("premium_DL", "premium_TL", "premium_DW", "premium_TW"))
    squares.extend(f"horizontal_crosscheck_{letter}" for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    squares.extend(f"vertical_crosscheck_{letter}" for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    squares.extend(("horizontal_anchor", "vertical_anchor"))
    tiles = [{"tile": letter, "features": ["own_rack_count", "public_unseen_count"]}
             for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"]
    scalars = [f"own_rack_{letter}_fraction_of_distribution" for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"]
    scalars += [f"unseen_{letter}_fraction_of_distribution" for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"]
    scalars += [
        "actor_score_over_500_clipped", "opponent_score_over_500_clipped",
        "score_margin_over_500_clipped", "absolute_margin_over_500_clipped",
        "bag_count_over_100", "hidden_opponent_rack_size_over_7",
        "own_rack_size_over_7", "board_tile_count_over_100", "ply_over_120_clipped",
        "consecutive_zero_turns_over_6",
        "board_mean_row_over_14", "board_mean_column_over_14",
        "board_bounding_height_over_15", "board_bounding_width_over_15",
        "board_blanks_over_2", "own_rack_blanks_over_2",
        "unseen_vowel_fraction", "unseen_blanks_over_2",
    ]
    if len(squares) != 85 or len(scalars) != 72:
        raise AssertionError("M657 feature schema shape drift")
    return {
        "schema_version": 1,
        "square_planes": squares,
        "tile_tokens": tiles,
        "scalar_features": scalars,
        "target_class_encoding": {"actor_win": 0, "actor_loss": 1, "draw": 2},
        "placement_heads": [
            "own_next_placement", "opponent_next_placement",
            "own_placement_actor_eventual_win", "opponent_placement_opponent_eventual_win",
        ],
    }


def collect(out_dir: Path, cap_seconds: float = COLLECTION_CAP_SECONDS) -> dict[str, Any]:
    _refuse_reuse_after_collection_attempt(out_dir)
    if not MACONDO_EXE.is_file():
        raise FileNotFoundError(MACONDO_EXE)
    input_manifest = out_dir / "collection_inputs.json"
    if not input_manifest.is_file():
        raise FileNotFoundError("run prepare first")
    prepared = json.loads(input_manifest.read_text(encoding="utf-8"))
    if prepared.get("status") != "PREPARED_NOT_COLLECTED":
        raise ValueError("unexpected M657 collection-input status")
    freeze_path = out_dir / "implementation_freeze.json"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_BEFORE_COLLECTION" or freeze.get("test_labels_read") is not False:
        raise ValueError("M657 collection blocked until the preregistered implementation freeze")
    for item in freeze["files"]:
        path = REPO / item["repo_path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"implementation source hash mismatch: {item['repo_path']}")
    for item in freeze["experiment_inputs"]:
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"seed/config input hash mismatch: {item['path']}")
    if sha256(MACONDO_EXE) != freeze["macondo"]["executable_sha256"]:
        raise ValueError("Macondo executable differs from implementation freeze")
    macondo_data = MACONDO / "data" / "lexica"
    if sha256(macondo_data / "gaddag" / "NWL23.kwg") != freeze["macondo"]["lexicon_sha256"]:
        raise ValueError("NWL23 Macondo lexicon differs from implementation freeze")
    if sha256(macondo_data / "gaddag" / "NWL23.klv2") != freeze["macondo"]["leave_table_sha256"]:
        raise ValueError("Macondo leave table differs from implementation freeze")
    source_commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    if source_commit != freeze["macondo"]["source_commit"]:
        raise ValueError("Macondo source reference changed from implementation freeze")
    started = time.monotonic()
    runs: list[dict[str, Any]] = []
    for split in ("training", "validation", "test"):
        remaining = cap_seconds - (time.monotonic() - started)
        if remaining <= 0:
            runs.append({"split": split, "status": "NOT_STARTED_TOTAL_CAP"})
            break
        split_dir = out_dir / split
        config_path = split_dir / "autoplay.config.json"
        seed_path = split_dir / "seeds.txt"
        log_path = split_dir / "macondo.stdout.log"
        # Macondo's readline shell ignores piped stdin. Its documented one-shot
        # CLI executes the command supplied as argv, so invoke autoplay there.
        command = f'autoplay "{config_path.resolve()}"'
        env = os.environ.copy()
        env["GOMAXPROCS"] = "1"
        run_started = time.monotonic()
        status = "complete"
        return_code = None
        with log_path.open("wb") as log_file:
            process = subprocess.Popen(
                [str(MACONDO_EXE), command], cwd=MACONDO,
                stdout=log_file, stderr=subprocess.STDOUT, env=env,
            )
            try:
                process.communicate(timeout=remaining)
                return_code = process.returncode
                if return_code != 0:
                    status = "macondo_nonzero_exit"
            except subprocess.TimeoutExpired:
                status = "total_wall_cap"
                process.kill()
                process.communicate()
                return_code = process.returncode
        turn_log = split_dir / f"M657-{split}.txt"
        game_log = split_dir / f"games-M657-{split}.txt"
        expected_ids = [game_uid(seed_id) for seed_id in range(*_seed_range(split))]
        output_check = _validate_autoplay_outputs(
            turn_log, game_log, expected_ids, SPLITS[split][1], log_path
        )
        if status == "complete" and output_check["status"] != "PASS":
            status = "invalid_or_incomplete_outputs"
        result = {
            "split": split,
            "status": status,
            "return_code": return_code,
            "elapsed_seconds": round(time.monotonic() - run_started, 3),
            "log_sha256": sha256(log_path),
            "turn_log": str(turn_log),
            "turn_log_exists": turn_log.is_file(),
            "game_log": str(game_log),
            "game_log_exists": game_log.is_file(),
            "output_validation": output_check,
        }
        if turn_log.is_file():
            result["turn_log_sha256"] = sha256(turn_log)
        if game_log.is_file():
            result["game_log_sha256"] = sha256(game_log)
        runs.append(result)
        if status != "complete":
            break
    output = {
        "experiment_id": "M-657",
        "status": "complete" if len(runs) == 3 and all(x["status"] == "complete" for x in runs) else "incomplete",
        "total_elapsed_seconds": round(time.monotonic() - started, 3),
        "cap_seconds": cap_seconds,
        "macondo_executable_sha256": sha256(MACONDO_EXE),
        "implementation_freeze_sha256": sha256(freeze_path),
        "runs": runs,
        "seed_block_retired": True,
    }
    result_path = out_dir / "collection_result.json"
    result_path.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return output


def _refuse_reuse_after_collection_attempt(out_dir: Path) -> None:
    if (out_dir / "collection_result.json").exists():
        raise ValueError(
            "M657 collection was already attempted; its full seed block is retired"
        )


def _seed_range(split: str) -> tuple[int, int]:
    start, count = SPLITS[split]
    return start, start + count


def _validate_autoplay_outputs(turn_log: Path, game_log: Path,
                               expected_ids: list[str], expected_games: int,
                               stdout_log: Path) -> dict[str, Any]:
    """Require Macondo's success marker and complete, seed-matched CSV logs."""
    import csv

    if not stdout_log.is_file():
        return {"status": "FAIL", "reason": "missing_stdout_log"}
    stdout = stdout_log.read_text(encoding="utf-8", errors="replace")
    if f"Starting {expected_games} games" not in stdout:
        return {"status": "FAIL", "reason": "autoplay_not_acknowledged"}
    if not turn_log.is_file() or not game_log.is_file():
        return {"status": "FAIL", "reason": "missing_game_or_turn_log"}
    try:
        with game_log.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        with turn_log.open(newline="", encoding="utf-8") as stream:
            turns = list(csv.DictReader(stream))
    except (OSError, UnicodeError, csv.Error) as exc:
        return {"status": "FAIL", "reason": f"unreadable_csv:{type(exc).__name__}"}
    actual_ids = [row.get("gameID", "") for row in rows]
    if len(rows) != expected_games or len(set(actual_ids)) != expected_games:
        return {"status": "FAIL", "reason": "game_count_or_uniqueness_mismatch",
                "actual_games": len(rows), "unique_game_ids": len(set(actual_ids))}
    if set(actual_ids) != set(expected_ids):
        return {"status": "FAIL", "reason": "seed_id_set_mismatch"}
    if not turns or not {"playerID", "gameID", "turn", "rack", "play"}.issubset(turns[0]):
        return {"status": "FAIL", "reason": "turn_log_empty_or_header_mismatch"}
    if any(row.get("gameID") not in set(expected_ids) for row in turns):
        return {"status": "FAIL", "reason": "unexpected_turn_log_game_id"}
    return {"status": "PASS", "games": len(rows), "turn_rows": len(turns)}


def _rack_tokens(text: str) -> list[Tile]:
    return [Tile("?" if ch == "?" else ch.upper(), ch == "?" or ch.islower()) for ch in text]


def _placement_map(move, board_after: Board | None = None) -> np.ndarray:
    result = np.zeros((225,), dtype=np.uint8)
    if move.kind == "play":
        for placement in move.placements:
            result[placement.row * BOARD_SIZE + placement.col] = 1
    return result


def _write_board(board: Board, move) -> None:
    if move.kind == "play":
        for placement in move.placements:
            board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))


def _features(board: Board, rack: list[Tile], unseen: Counter, scores: list[int],
              actor: int, bag_count: int, ply: int, zero_count: int, lexicon) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    planes = np.zeros((225, 85), dtype=np.uint8)
    ctx = get_board_gen_context(board, lexicon)
    occupied = []
    for row in range(15):
        for col in range(15):
            i = row * 15 + col
            tile = board.grid[row][col]
            if tile is not None:
                planes[i, 26 if tile.is_blank else ord(tile.letter) - 65] = 1
                occupied.append((row, col, tile))
            premium = PREMIUMS[row][col]
            if premium:
                premium_index = {"DL": 27, "TL": 28, "DW": 29, "TW": 30}[premium]
                planes[i, premium_index] = 1
            if tile is None:
                for horizontal, offset in ((True, 31), (False, 57)):
                    mask = ctx.cross_mask(board, lexicon, row, col, horizontal)
                    while mask:
                        bit = (mask & -mask).bit_length() - 1
                        planes[i, offset + bit] = 1
                        mask &= mask - 1
                if (row, col) in ctx.anchors:
                    planes[i, 83] = 1
                    planes[i, 84] = 1
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
    tiles = np.zeros((27, 2), dtype=np.uint8)
    own = Counter("?" if t.is_blank else t.letter for t in rack)
    for k, letter in enumerate(letters):
        tiles[k, 0] = own[letter]
        tiles[k, 1] = unseen[letter]
    scalars = np.zeros((72,), dtype=np.float32)
    for k, letter in enumerate(letters):
        scalars[k] = own[letter] / max(1, DISTRIBUTION[letter])
        scalars[27 + k] = unseen[letter] / max(1, DISTRIBUTION[letter])
    opp_rack = sum(unseen.values()) - bag_count
    board_count = len(occupied)
    mine, theirs = scores[actor], scores[1 - actor]
    scalars[54:64] = np.asarray([
        np.clip(mine / 500.0, -1.0, 1.0), np.clip(theirs / 500.0, -1.0, 1.0),
        np.clip((mine - theirs) / 500.0, -1.0, 1.0), min(1.0, abs(mine - theirs) / 500.0),
        bag_count / 100.0, opp_rack / 7.0, len(rack) / 7.0, board_count / 100.0,
        min(1.0, ply / 120.0), zero_count / 6.0,
    ], dtype=np.float32)
    if occupied:
        rows = [x[0] for x in occupied]
        cols = [x[1] for x in occupied]
        scalars[64:72] = np.asarray([
            np.mean(rows) / 14.0, np.mean(cols) / 14.0,
            (max(rows) - min(rows) + 1) / 15.0, (max(cols) - min(cols) + 1) / 15.0,
            sum(t.is_blank for _, _, t in occupied) / 2.0,
            sum(t.is_blank for t in rack) / 2.0,
            sum(unseen[x] for x in "AEIOU") / max(1, sum(unseen.values())),
            unseen["?"] / 2.0,
        ], dtype=np.float32)
    else:
        scalars[69] = sum(t.is_blank for t in rack) / 2.0
        scalars[70] = sum(unseen[x] for x in "AEIOU") / max(1, sum(unseen.values()))
        scalars[71] = unseen["?"] / 2.0
    return planes, tiles, scalars


def build_split(split: str, out_dir: Path) -> dict[str, Any]:
    if split not in ("training", "validation"):
        raise ValueError("test split is sealed; use unlock-test after model freeze")
    return _build_split(split, out_dir)


def _build_split(split: str, out_dir: Path) -> dict[str, Any]:
    split_dir = out_dir / split
    turn_path = split_dir / f"M657-{split}.txt"
    summary_path = split_dir / f"games-M657-{split}.txt"
    if not turn_path.is_file() or not summary_path.is_file():
        raise FileNotFoundError(f"missing complete Macondo logs for {split}")
    with summary_path.open(encoding="utf-8-sig", newline="") as f:
        summary_reader = csv.DictReader(f)
        score_columns = [name for name in (summary_reader.fieldnames or []) if name.endswith("_score")]
        if len(score_columns) != 2:
            raise ValueError("expected two player score columns in Macondo summary")
        summaries = list(summary_reader)
    summaries_by_id = {r["gameID"]: r for r in summaries}
    by_game: dict[str, list[dict[str, str]]] = {}
    with turn_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {"playerID", "gameID", "turn", "rack", "play", "score", "totalscore", "tilesremaining"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"missing turn-log fields: {sorted(required - set(reader.fieldnames or []))}")
        for row in reader:
            by_game.setdefault(row["gameID"], []).append(row)
    if set(by_game) != set(summaries_by_id):
        raise ValueError("turn-log/game-summary game ID mismatch")
    seed_start, seed_count = SPLITS[split]
    seed_by_uid = {game_uid(seed_id): seed_id for seed_id in range(seed_start, seed_start + seed_count)}
    unexpected_ids = set(by_game) - set(seed_by_uid)
    if unexpected_ids:
        raise ValueError(f"autoplay produced game IDs outside the frozen seed block: {sorted(unexpected_ids)[:3]}")
    lexicon = get_cached_lexicon(str(LEXICON_PATH))
    examples: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.uint8, np.ndarray, np.ndarray]] = []
    example_seeds: list[int] = []
    replay_counts: dict[str, int] = {}
    for game_id, rows in by_game.items():
        board = Board()
        scores = [0, 0]
        zero_count = 0
        parsed = []
        for ply, row in enumerate(rows):
            actor_id = row["playerID"]
            actor = 0 if actor_id in ("p1", "Player1", "player1") else 1 if actor_id in ("p2", "Player2", "player2") else -1
            if actor < 0:
                # Current autoplay nicknames are p1/p2; fail closed on a schema change.
                raise ValueError(f"unexpected player ID {actor_id!r}")
            rack = _rack_tokens(row["rack"])
            bag_count = int(row["tilesremaining"])
            unseen = Counter(DISTRIBUTION)
            for line in board.grid:
                for tile in line:
                    if tile is not None:
                        unseen["?" if tile.is_blank else tile.letter] -= 1
            for tile in rack:
                unseen["?" if tile.is_blank else tile.letter] -= 1
            if any(value < 0 for value in unseen.values()):
                raise ValueError(f"tile inventory underflow in {game_id}:{ply}")
            unseen += Counter()
            opp_rack = sum(unseen.values()) - bag_count
            if not 0 <= opp_rack <= 7:
                raise ValueError(f"invalid hidden rack size {opp_rack} in {game_id}:{ply}")
            before_board = board.copy()
            move = parse_macondo_play_line(board, row["play"], lexicon)
            if move.score != int(row["score"]):
                raise ValueError(f"replayed score mismatch in {game_id}:{ply}")
            required_blanks = sum(p.is_blank for p in move.placements)
            required_letters = Counter(p.letter for p in move.placements if not p.is_blank)
            available = Counter("?" if t.is_blank else t.letter for t in rack)
            if required_blanks > available["?"] or any(
                count > available[letter] for letter, count in required_letters.items()
            ):
                raise ValueError(f"move cannot be made from logged rack in {game_id}:{ply}")
            features = _features(before_board, rack, unseen, scores, actor, bag_count, ply, zero_count, lexicon)
            parsed.append({"actor": actor, "move": move, "features": features, "own_map": _placement_map(move), "ply": ply})
            _write_board(board, move)
            scores[actor] = int(row["totalscore"])
            zero_count = zero_count + 1 if move.score == 0 else 0
        summary = summaries_by_id[game_id]
        final_scores = [int(summary[score_columns[0]]), int(summary[score_columns[1]])]
        if scores != final_scores:
            raise ValueError(f"terminal score replay mismatch in {game_id}: {scores} != {final_scores}")
        first_index = len(examples)
        winner = 0 if final_scores[0] > final_scores[1] else 1 if final_scores[1] > final_scores[0] else -1
        for i, item in enumerate(parsed):
            actor = item["actor"]
            outcome = 2 if winner < 0 else 0 if winner == actor else 1
            opp_map = parsed[i + 1]["own_map"] if i + 1 < len(parsed) and parsed[i + 1]["actor"] != actor else np.zeros((225,), dtype=np.uint8)
            maps = np.stack((item["own_map"], opp_map, item["own_map"], opp_map))
            masks = np.asarray([1, 1, int(outcome == 0), int(outcome == 1)], dtype=np.uint8)
            examples.append((*item["features"], np.uint8(outcome), maps, masks))
        example_seeds.extend([seed_by_uid[game_id]] * (len(examples) - first_index))
        replay_counts[game_id] = len(parsed)
    planes = np.stack([e[0] for e in examples])
    tile_tokens = np.stack([e[1] for e in examples])
    scalars = np.stack([e[2] for e in examples])
    outcomes = np.asarray([e[3] for e in examples], dtype=np.uint8)
    placement = np.stack([e[4] for e in examples])
    masks = np.stack([e[5] for e in examples])
    game_ids = np.asarray([game_id for game_id, row in by_game.items() for _ in row])
    if len(game_ids) != len(examples) or len(example_seeds) != len(examples):
        raise ValueError("group/row/seed provenance alignment failure")
    output_path = out_dir / f"{split}.npz"
    np.savez_compressed(output_path, board_planes=planes, tile_tokens=tile_tokens,
                        scalars=scalars, outcome=outcomes, placement=placement,
                        placement_mask=masks, game_id=game_ids,
                        seed_id=np.asarray(example_seeds, dtype=np.int64))
    report = {
        "experiment_id": "M-657",
        "split": split,
        "games": len(by_game),
        "decision_positions": len(examples),
        "outcome_counts": {str(i): int(np.sum(outcomes == i)) for i in range(3)},
        "feature_shapes": {"board_planes": list(planes.shape), "tile_tokens": list(tile_tokens.shape), "scalars": list(scalars.shape)},
        "target_shapes": {"outcome": list(outcomes.shape), "placement": list(placement.shape), "placement_mask": list(masks.shape)},
        "game_groups_unique": int(len(np.unique(game_ids))),
        "seed_ids_unique": int(len(np.unique(example_seeds))),
        "turn_log_sha256": sha256(turn_path),
        "summary_log_sha256": sha256(summary_path),
        "dataset_sha256": sha256(output_path),
        "dataset_path": str(output_path),
        "replay_score_and_legal_target_check": "PASS",
    }
    report_path = out_dir / f"{split}_build_audit.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def unlock_test(out_dir: Path, freeze_path: Path) -> dict[str, Any]:
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_BEFORE_TEST_LABEL_ACCESS":
        raise ValueError("test unlock requires FROZEN_BEFORE_TEST_LABEL_ACCESS")
    for item in freeze.get("files", []):
        path = REPO / item["repo_path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"freeze hash mismatch: {item['repo_path']}")
    for item in freeze.get("data_hashes", []):
        path = REPO / item["repo_path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"frozen data hash mismatch: {item['repo_path']}")
    # Freeze can be a JSON sidecar listing this builder and all analysis/trainer code.
    report = _build_split("test", out_dir)
    report["test_unlock_freeze_sha256"] = sha256(freeze_path)
    audit_path = out_dir / "test_build_audit.json"
    audit_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--out", type=Path, default=OUT)
    p = sub.add_parser("collect")
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--cap-seconds", type=float, default=COLLECTION_CAP_SECONDS)
    p = sub.add_parser("build")
    p.add_argument("--split", choices=("training", "validation"), required=True)
    p.add_argument("--out", type=Path, default=OUT)
    p = sub.add_parser("unlock-test")
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--freeze", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(args.out.resolve())
    elif args.command == "collect":
        result = collect(args.out.resolve(), args.cap_seconds)
    elif args.command == "build":
        result = build_split(args.split, args.out.resolve())
    else:
        result = unlock_test(args.out.resolve(), args.freeze.resolve())
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
