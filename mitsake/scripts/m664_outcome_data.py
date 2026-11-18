"""M664 fail-closed replay and selected-action terminal-outcome dataset builder."""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import random
import sqlite3
import tempfile
import time
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXPERIMENTS / "M-664_outcome_supervised_value_preregistration.md"
OUT = EXPERIMENTS / "M-664_retry1_data"
LEXICON_PATH = ROOT / "lexicons" / "nwl23.txt"
TRAINING_START, TRAINING_COUNT = 20283228, 10_000
VALIDATION_START, VALIDATION_COUNT = 20294728, 300
TEST_START, TEST_COUNT = 20294428, 300
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"

if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.tiles import DISTRIBUTION
from scripts.m657_dataset import _features, _rack_tokens, _write_board
from scripts.m659_cpu_feasibility import action_tensors


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def seed_bytes(seed_id: int) -> bytes:
    return hashlib.sha256(f"M664:game-seed:{seed_id}".encode("utf-8")).digest()


def game_uid(seed_id: int) -> str:
    return "seed:" + base64.urlsafe_b64encode(seed_bytes(seed_id)).decode("ascii").rstrip("=")


def outcome_class(actor: int, scores: tuple[int, int] | list[int]) -> int:
    if actor not in (0, 1) or len(scores) != 2:
        raise ValueError("invalid actor or final-score pair")
    if scores[0] == scores[1]:
        return 2
    return 0 if scores[actor] > scores[1 - actor] else 1


def baseline_features(scalars: np.ndarray) -> np.ndarray:
    """Frozen M657-scaled margin, bag, ply, and scoreless-turn features."""
    result = np.asarray(scalars[[56, 58, 62, 63]], dtype=np.float32)
    if result.shape != (4,) or not np.isfinite(result).all():
        raise ValueError("invalid baseline features")
    return result


def _actor_id(value: str) -> int:
    if value in ("p1", "Player1", "player1"):
        return 0
    if value in ("p2", "Player2", "player2"):
        return 1
    raise ValueError(f"unknown actor nickname {value!r}")


def _split_spec(split: str) -> tuple[int, int, str]:
    if split == "training":
        return TRAINING_START, TRAINING_COUNT, "mitsake:M658:game-seed"
    if split == "validation":
        return VALIDATION_START, VALIDATION_COUNT, "M664:game-seed"
    if split == "test":
        return TEST_START, TEST_COUNT, "M664:game-seed"
    raise ValueError(f"unknown split {split!r}")


def _expected_uid(seed_id: int, domain: str) -> str:
    digest = hashlib.sha256(f"{domain}:{seed_id}".encode("utf-8")).digest()
    return "seed:" + base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")


def _validate_headers(turn_reader: csv.DictReader, game_reader: csv.DictReader) -> tuple[list[str], list[str]]:
    required = {"playerID", "gameID", "turn", "rack", "play", "score", "totalscore", "tilesremaining", "oppscore"}
    names = set(turn_reader.fieldnames or [])
    if not required.issubset(names):
        raise ValueError(f"turn-log fields missing: {sorted(required - names)}")
    summary_fields = game_reader.fieldnames or []
    score_columns = [name for name in summary_fields if name.endswith("_score")]
    turn_columns = [name for name in summary_fields if name.endswith("_turns")]
    if (len(score_columns) != 2 or summary_fields[:3] != ["gameID", "HastyBot_score", "HastyBot1_score"]
            or turn_columns != ["HastyBot_turns", "HastyBot1_turns"]):
        raise ValueError(f"unexpected M658/M664 game-summary schema: {summary_fields}")
    return score_columns, turn_columns


def build_dataset(turn_path: Path, game_path: Path, split: str, output_path: Path,
                  freeze_path: Path, input_freeze_path: Path,
                  cap_seconds: float = 3600.0) -> dict[str, Any]:
    """Replay every game; emit one frozen sampled training row/game or all eval rows.

    The caller must verify the M664 implementation freeze before invoking this
    function. Test split access has a separate freeze gate in ``main``.
    """
    source_freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    expected_source_status = (
        "FROZEN_BEFORE_TEST_LABEL_ACCESS" if split == "test"
        else "FROZEN_BEFORE_COLLECTION_AND_LABEL_ACCESS"
    )
    if source_freeze.get("status") != expected_source_status:
        raise ValueError("M664 implementation freeze must precede target construction")
    for item in source_freeze.get("source_files", []):
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 frozen source changed: {item['path']}")
    if split == "test":
        for item in source_freeze.get("frozen_artifacts", []):
            path = REPO / item["path"]
            if not path.is_file() or sha256(path) != item["sha256"]:
                raise ValueError(f"M664 pre-test artifact changed: {item['path']}")
    input_freeze = json.loads(input_freeze_path.read_text(encoding="utf-8"))
    expected_input_status = (
        "FROZEN_BEFORE_TEST_LABEL_ACCESS" if split == "test"
        else "FROZEN_BEFORE_TRAINING_LABEL_ACCESS"
    )
    if input_freeze.get("status") != expected_input_status:
        raise ValueError("M664 raw-data input freeze must precede target construction")
    frozen_data = input_freeze.get("data_files", [])
    frozen_paths = {str((REPO / item["path"]).resolve()) for item in frozen_data}
    if not {str(turn_path.resolve()), str(game_path.resolve())}.issubset(frozen_paths):
        raise ValueError("M664 input freeze does not bind both requested raw logs")
    for item in frozen_data:
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 frozen data input changed: {item['path']}")

    start, count, domain = _split_spec(split)
    build_started = time.monotonic()
    expected = {_expected_uid(seed, domain): seed for seed in range(start, start + count)}
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite M664 dataset: {output_path}")

    # SQLite keeps the 10k-game turn-log index in compact, non-Python row storage.
    # The raw turn log is small enough for an in-memory SQLite database here.
    with tempfile.TemporaryDirectory(prefix="m664-index-"):
        connection = sqlite3.connect(":memory:")
        connection.execute("CREATE TABLE turns (game_id TEXT NOT NULL, ordinal INTEGER NOT NULL, row_json TEXT NOT NULL, PRIMARY KEY(game_id, ordinal))")
        with game_path.open(encoding="utf-8-sig", newline="") as game_stream:
            game_reader = csv.DictReader(game_stream)
            with turn_path.open(encoding="utf-8-sig", newline="") as turn_stream:
                turn_reader = csv.DictReader(turn_stream)
                score_columns, turn_columns = _validate_headers(turn_reader, game_reader)
                summaries = list(game_reader)
                summary_by_id = {row["gameID"]: row for row in summaries}
                if len(summary_by_id) != len(summaries) or set(summary_by_id) != set(expected):
                    raise ValueError("summary IDs are missing, duplicated, or outside the frozen seed block")
                ordinals: dict[str, int] = {}
                pending = []
                for row in turn_reader:
                    game_id = row.get("gameID", "")
                    if game_id not in expected:
                        raise ValueError(f"unexpected turn game ID {game_id!r}")
                    ordinal = ordinals.get(game_id, 0)
                    ordinals[game_id] = ordinal + 1
                    pending.append((game_id, ordinal, json.dumps(row, separators=(",", ":"))))
                    if len(pending) >= 10_000:
                        connection.executemany("INSERT INTO turns VALUES (?,?,?)", pending)
                        pending.clear()
                if pending:
                    connection.executemany("INSERT INTO turns VALUES (?,?,?)", pending)
                connection.commit()

        if len(ordinals) != count or any(ordinals.get(uid, 0) < 1 for uid in expected):
            raise ValueError("turn log does not cover every expected game")
        row_count = sum(ordinals.values()) if split != "training" else count
        # At most ~200 MB for 10k training examples; evaluation remains small.
        board_planes = np.empty((row_count, 225, 85), dtype=np.uint8)
        tile_tokens = np.empty((row_count, 27, 2), dtype=np.uint8)
        scalars = np.empty((row_count, 72), dtype=np.float32)
        square_indices = np.empty((row_count, 7), dtype=np.int64)
        letter_ids = np.empty((row_count, 7), dtype=np.int64)
        blank_flags = np.empty((row_count, 7), dtype=np.int64)
        action_features = np.empty((row_count, 32), dtype=np.float32)
        baseline = np.empty((row_count, 4), dtype=np.float32)
        targets = np.empty((row_count,), dtype=np.uint8)
        game_ids = np.empty((row_count,), dtype="S64")
        seed_ids = np.empty((row_count,), dtype=np.int64)
        lexicon = get_cached_lexicon(str(LEXICON_PATH))
        chooser = random.Random(66401)
        index = 0
        replayed_games = 0
        for game_id in sorted(expected):
            if time.monotonic() - build_started >= cap_seconds:
                raise TimeoutError(f"M664 {split} replay/build exceeded {cap_seconds}s; do not retry this label block")
            rows = [json.loads(row[0]) for row in connection.execute(
                "SELECT row_json FROM turns WHERE game_id=? ORDER BY ordinal", (game_id,)
            )]
            selected_ordinal = chooser.randrange(len(rows)) if split == "training" else None
            board = Board()
            scores = [0, 0]
            actor_turns = [0, 0]
            zero_count = 0
            selected_payload = None
            for ply, row in enumerate(rows):
                actor = _actor_id(row["playerID"])
                actor_turns[actor] += 1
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
                if not 0 <= sum(unseen.values()) - bag_count <= 7:
                    raise ValueError(f"invalid inferred opponent rack size in {game_id}:{ply}")
                before_board = board.copy()
                move = parse_macondo_play_line(board, row["play"], lexicon)
                if move.score != int(row["score"]):
                    raise ValueError(f"replayed score mismatch in {game_id}:{ply}")
                required_blanks = sum(p.is_blank for p in move.placements)
                required_letters = Counter(p.letter for p in move.placements if not p.is_blank)
                available = Counter("?" if tile.is_blank else tile.letter for tile in rack)
                if move.kind == "exchange":
                    exchanged = Counter(move.exchange)
                    if not move.exchange or sum(exchanged.values()) > len(rack) or bag_count < 7:
                        raise ValueError(f"invalid logged exchange size or bag in {game_id}:{ply}")
                    if any(n > available[letter] for letter, n in exchanged.items()):
                        raise ValueError(f"logged exchange cannot be made from actor rack in {game_id}:{ply}")
                elif required_blanks > available["?"] or any(n > available[letter] for letter, n in required_letters.items()):
                    raise ValueError(f"logged action cannot be made from actor rack in {game_id}:{ply}")
                if split != "training" or ply == selected_ordinal:
                    root = _features(before_board, rack, unseen, scores, actor, bag_count, ply, zero_count, lexicon)
                    action = action_tensors(SimpleNamespace(rack=rack), [move])
                    selected_payload = (root, action, actor, ply)
                    if split != "training":
                        final_slot = index
                        board_planes[final_slot], tile_tokens[final_slot], scalars[final_slot] = root
                        square_indices[final_slot] = action[0].numpy()[0, 0]
                        letter_ids[final_slot] = action[1].numpy()[0, 0]
                        blank_flags[final_slot] = action[2].numpy()[0, 0]
                        action_features[final_slot] = action[3].numpy()[0, 0]
                        baseline[final_slot] = baseline_features(root[2])
                        targets[final_slot] = 255  # filled only after terminal score replay
                        game_ids[final_slot] = game_id.encode("ascii")
                        seed_ids[final_slot] = expected[game_id]
                        index += 1
                _write_board(board, move)
                post_scores = [0, 0]
                post_scores[actor] = int(row["totalscore"])
                post_scores[1 - actor] = int(row["oppscore"])
                if ply + 1 < len(rows):
                    expected_actor_score = scores[actor] + move.score
                    if post_scores[actor] != expected_actor_score or post_scores[1 - actor] != scores[1 - actor]:
                        raise ValueError(f"nonterminal score transition mismatch in {game_id}:{ply}")
                scores = post_scores
                zero_count = zero_count + 1 if move.score == 0 else 0

            summary = summary_by_id[game_id]
            final_scores = (int(summary[score_columns[0]]), int(summary[score_columns[1]]))
            if scores != list(final_scores):
                raise ValueError(f"replayed terminal totals disagree in {game_id}: {scores} != {final_scores}")
            summary_turns = [int(summary[column]) for column in turn_columns]
            if actor_turns != summary_turns:
                raise ValueError(f"replayed turn counts disagree in {game_id}: {actor_turns} != {summary_turns}")
            if split == "training":
                if selected_payload is None:
                    raise AssertionError("training sample was not captured")
                root, action, actor, _ = selected_payload
                board_planes[index], tile_tokens[index], scalars[index] = root
                square_indices[index] = action[0].numpy()[0, 0]
                letter_ids[index] = action[1].numpy()[0, 0]
                blank_flags[index] = action[2].numpy()[0, 0]
                action_features[index] = action[3].numpy()[0, 0]
                baseline[index] = baseline_features(root[2])
                targets[index] = outcome_class(actor, final_scores)
                game_ids[index] = game_id.encode("ascii")
                seed_ids[index] = expected[game_id]
                index += 1
            else:
                game_rows = [i for i in range(index - len(rows), index)]
                if len(game_rows) != len(rows):
                    raise AssertionError("evaluation decision count mismatch")
                for row_index, row in zip(game_rows, rows):
                    targets[row_index] = outcome_class(_actor_id(row["playerID"]), final_scores)
            replayed_games += 1

        if index != row_count:
            raise AssertionError(f"dataset row count mismatch: {index} != {row_count}")
        if np.any(targets == 255):
            raise AssertionError("M664 target assignment left uninitialized labels")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(
            output_path,
            board_planes=board_planes, tile_tokens=tile_tokens, scalars=scalars,
            square_indices=square_indices, letter_ids=letter_ids, blank_flags=blank_flags,
            action_features=action_features, baseline=baseline, outcome=targets,
            game_id=game_ids, seed_id=seed_ids,
        )
        connection.close()

    return {
        "experiment_id": "M-664", "split": split, "status": "PASS",
        "games": replayed_games, "turn_rows": sum(ordinals.values()),
        "examples": int(index), "sample_rule": "one_uniform_logged_turn_per_training_game" if split == "training" else "all_logged_turns",
        "outcome_counts": {str(label): int(np.sum(targets == label)) for label in (0, 1, 2)},
        "game_groups": int(len(np.unique(game_ids))),
        "turn_log_sha256": sha256(turn_path), "game_log_sha256": sha256(game_path),
        "dataset_sha256": sha256(output_path), "dataset_path": str(output_path),
        "elapsed_seconds": time.monotonic() - build_started,
        "replay_and_terminal_score_check": "PASS",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("training", "validation", "test"))
    parser.add_argument("--turn-log", type=Path, required=True)
    parser.add_argument("--game-log", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--input-freeze", type=Path, required=True)
    parser.add_argument("--cap-seconds", type=float, default=3600.0)
    args = parser.parse_args()
    freeze = json.loads(args.freeze.read_text(encoding="utf-8"))
    if args.split == "test" and freeze.get("status") != "FROZEN_BEFORE_TEST_LABEL_ACCESS":
        raise SystemExit("M664 test labels are still sealed")
    try:
        result = build_dataset(args.turn_log, args.game_log, args.split, args.output,
                               args.freeze, args.input_freeze, args.cap_seconds)
    except Exception as exc:
        failure_path = args.output.with_suffix(".failure.json")
        failure_path.write_text(json.dumps({
            "experiment_id": "M-664", "split": args.split, "status": "FAILED",
            "error_type": type(exc).__name__, "error": str(exc),
            "labels_may_have_been_accessed": True,
            "fresh_seed_block_retired": args.split in ("validation", "test"),
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        raise
    report = args.output.with_suffix(".audit.json")
    report.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
