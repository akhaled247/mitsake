from __future__ import annotations

import base64
import csv
import hashlib
import json
from pathlib import Path

from scripts import m664_protocol


def test_m664_seed_encoding_and_domains_match_registered_blocks():
    seed = 20294128
    expected = base64.urlsafe_b64encode(
        hashlib.sha256(f"M664:game-seed:{seed}".encode()).digest()
    ).decode().rstrip("=")
    assert m664_protocol.game_uid(seed) == "seed:" + expected
    assert seed not in range(20294428, 20294728)


def test_prepare_writes_exact_unique_validation_and_test_seed_inputs(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(m664_protocol, "_repo_item", lambda path: {"path": str(path), "sha256": m664_protocol.sha256(path)})
    out = tmp_path / "M-664_data"
    result = m664_protocol.prepare(out)
    assert result["status"] == "PREPARED_NOT_COLLECTED"
    assert result["splits"]["validation"]["seed_count"] == 300
    assert result["splits"]["test"]["seed_start"] == 20294428
    for split, (start, count) in m664_protocol.SPLITS.items():
        seed_file = out / split / "seeds.txt"
        values = [line for line in seed_file.read_text(encoding="ascii").splitlines() if line and not line.startswith("#")]
        assert len(values) == count
        assert len(set(values)) == count
        assert values[0] == base64.urlsafe_b64encode(m664_protocol.seed_bytes(start)).decode().rstrip("=")
        config = json.loads((out / split / "autoplay.config.json").read_text(encoding="utf-8"))
        assert config["numGames"] == count
        assert config["threads"] == 8
        assert config["gamePairs"] is False


def test_id_only_validator_requires_exact_game_and_turn_coverage(tmp_path: Path):
    split_dir = tmp_path / "validation"
    split_dir.mkdir()
    start, count = m664_protocol.SPLITS["validation"]
    game_path = split_dir / "games-M664-validation.txt"
    turn_path = split_dir / "M664-validation.txt"
    stdout_path = split_dir / "macondo.stdout.log"
    with game_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["gameID", "HastyBot_score", "HastyBot1_score", "HastyBot_bingos", "HastyBot1_bingos", "HastyBot_turns", "HastyBot1_turns", "first"])
        for seed in range(start, start + count):
            writer.writerow([m664_protocol.game_uid(seed), 0, 0, 0, 0, 1, 1, "HastyBot"])
    with turn_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["playerID", "gameID", "score", "rack"])
        for seed in range(start, start + count):
            writer.writerow(["p1", m664_protocol.game_uid(seed), 0, "ABCDEFG"])
    stdout_path.write_text(f"Starting {count} games\n", encoding="utf-8")

    result = m664_protocol.validate_ids("validation", tmp_path)
    assert result["status"] == "PASS"
    assert result["games"] == count
    assert result["turn_rows"] == count
    assert result["outcomes_read"] is False


def test_source_freeze_manifest_paths_are_unique_and_exist():
    paths = m664_protocol._source_paths()
    assert len(paths) == len(set(paths))
    assert all(path.is_file() for path in paths)
    assert all(path.resolve().is_relative_to(m664_protocol.REPO.resolve()) for path in paths)

