from __future__ import annotations

import csv
from pathlib import Path

from scripts.m658_autoplay_feasibility import (
    SEED_COUNT,
    SEED_START,
    game_uid,
    prepare,
    seed_bytes,
    validate_id_only,
)


def test_m658_seed_derivation_is_stable_and_domain_separated():
    import hashlib

    assert seed_bytes(SEED_START) == hashlib.sha256(
        f"mitsake:M658:game-seed:{SEED_START}".encode()
    ).digest()
    assert seed_bytes(SEED_START) != hashlib.sha256(
        f"mitsake:M657:game-seed:{SEED_START}".encode()
    ).digest()
    assert game_uid(SEED_START) != game_uid(SEED_START + 1)


def test_m658_windows_config_uses_basename_output_in_run_directory(tmp_path: Path):
    out_dir = tmp_path / "pilot-output"
    prepare(out_dir)
    import json

    config = json.loads((out_dir / "autoplay.config.json").read_text(encoding="utf-8"))
    assert config["outputDir"] == "."
    assert config["threads"] == 8
    assert config["seedFile"] == str((out_dir / "seeds.txt").resolve())


def test_m658_output_gate_rejects_no_autoplay_acknowledgment(tmp_path: Path):
    stdout = tmp_path / "stdout.log"
    stdout.write_text("got quit signal\n", encoding="utf-8")
    result = validate_id_only(tmp_path / "turns.csv", tmp_path / "games.csv", stdout)
    assert result == {"status": "FAIL", "reason": "autoplay_not_acknowledged"}


def test_m658_output_gate_requires_exact_ids_and_complete_turn_coverage(tmp_path: Path):
    stdout = tmp_path / "stdout.log"
    stdout.write_text(f"Starting {SEED_COUNT} games, {8} threads\n", encoding="utf-8")
    games = tmp_path / "games.csv"
    turns = tmp_path / "turns.csv"
    with games.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["gameID", "score_should_not_be_read"])
        for seed_id in range(SEED_START, SEED_START + SEED_COUNT):
            writer.writerow([game_uid(seed_id), "opaque"])
    with turns.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["playerID", "gameID", "move_should_not_be_read"])
        for seed_id in range(SEED_START, SEED_START + SEED_COUNT):
            writer.writerow(["p1", game_uid(seed_id), "opaque"])
    result = validate_id_only(turns, games, stdout)
    assert result["status"] == "PASS"
    assert result["games"] == SEED_COUNT
    assert result["exact_seed_set"] is True


def test_m658_output_gate_rejects_truncated_seed_coverage(tmp_path: Path):
    stdout = tmp_path / "stdout.log"
    stdout.write_text(f"Starting {SEED_COUNT} games\n", encoding="utf-8")
    games = tmp_path / "games.csv"
    turns = tmp_path / "turns.csv"
    games.write_text("gameID\nwrong-id\n", encoding="utf-8")
    turns.write_text("playerID,gameID\np1,wrong-id\n", encoding="utf-8")
    result = validate_id_only(turns, games, stdout)
    assert result == {
        "status": "FAIL",
        "reason": "game_count_or_uniqueness_mismatch",
        "game_rows": 1,
        "unique_game_ids": 1,
    }
