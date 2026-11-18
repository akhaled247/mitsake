"""Preregistered M658 Stage 0 Macondo throughput and ID-integrity pilot."""
from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "mitsake"
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = VAULT / "M-658_stage0_retry1_data"
MACONDO = REPO / ".tools" / "macondo-v0.13.8"
MACONDO_EXE = MACONDO / "macondo.exe"
SEED_START = 20283228
SEED_COUNT = 10_000
RUN_ID = "M658-stage0-retry1"
THREADS = 8
CAP_SECONDS = 3600.0
MIN_GAMES_PER_SECOND = 100.0
MAX_RAW_BYTES_PER_GAME = 10_000
EXPECTED_SOURCE_COMMIT = "d69baf9821d3a954c6da968e5daca20d8e20f07d"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def seed_bytes(seed_id: int) -> bytes:
    return hashlib.sha256(f"mitsake:M658:game-seed:{seed_id}".encode("utf-8")).digest()


def game_uid(seed_id: int) -> str:
    return "seed:" + base64.urlsafe_b64encode(seed_bytes(seed_id)).decode("ascii").rstrip("=")


def prepare(out_dir: Path = OUT) -> dict[str, Any]:
    _refuse_reuse(out_dir)
    out_dir.mkdir(parents=True, exist_ok=False)
    seed_path = out_dir / "seeds.txt"
    seed_path.write_text(
        "# M658 Stage 0 deterministic seeds; base64url(SHA256(domain-separated seed ID))\n"
        + "\n".join(
            base64.urlsafe_b64encode(seed_bytes(i)).decode("ascii").rstrip("=")
            for i in range(SEED_START, SEED_START + SEED_COUNT)
        )
        + "\n",
        encoding="ascii",
    )
    config = {
        "description": "M658 Stage 0 NWL23 HASTY_BOT autoplay throughput feasibility",
        "experimentId": RUN_ID,
        "lexicon": "NWL23",
        "letterDistribution": "English",
        "numGames": SEED_COUNT,
        "threads": THREADS,
        # Macondo v0.13.8 uses URL-path functions for the paired game log.
        # A basename plus cwd at out_dir is Windows-safe; absolute Windows
        # paths are not.
        "outputDir": ".",
        "block": True,
        "seedFile": str(seed_path.resolve()),
        "deterministic": True,
        "gamePairs": False,
        "player1": {"botCode": "HASTY_BOT"},
        "player2": {"botCode": "HASTY_BOT"},
    }
    config_path = out_dir / "autoplay.config.json"
    config_path.write_text(json.dumps(config, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    inputs = {
        "experiment_id": RUN_ID,
        "status": "PREPARED_NOT_COLLECTED",
        "seed_start": SEED_START,
        "seed_count": SEED_COUNT,
        "seed_derivation": "SHA256(UTF8('mitsake:M658:game-seed:<decimal-id>'))",
        "seed_file": seed_path.name,
        "seed_file_sha256": sha256(seed_path),
        "config_file": config_path.name,
        "config_sha256": sha256(config_path),
        "threads": THREADS,
        "cap_seconds": CAP_SECONDS,
        "min_games_per_second": MIN_GAMES_PER_SECOND,
        "max_raw_bytes_per_game": MAX_RAW_BYTES_PER_GAME,
    }
    manifest = out_dir / "collection_inputs.json"
    manifest.write_text(json.dumps(inputs, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    inputs["manifest_sha256"] = sha256(manifest)
    return inputs


def freeze(out_dir: Path = OUT) -> dict[str, Any]:
    _refuse_reuse(out_dir)
    inputs_path = out_dir / "collection_inputs.json"
    inputs = json.loads(inputs_path.read_text(encoding="utf-8"))
    if inputs.get("status") != "PREPARED_NOT_COLLECTED":
        raise ValueError("M658 inputs are not in PREPARED_NOT_COLLECTED state")
    if sha256(out_dir / inputs["seed_file"]) != inputs["seed_file_sha256"]:
        raise ValueError("M658 seed file changed after prepare")
    if sha256(out_dir / inputs["config_file"]) != inputs["config_sha256"]:
        raise ValueError("M658 autoplay config changed after prepare")
    source_commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    if source_commit != EXPECTED_SOURCE_COMMIT:
        raise ValueError(f"Macondo source commit mismatch: {source_commit}")
    lexicon_dir = MACONDO / "data" / "lexica" / "gaddag"
    files = [
        ROOT / "scripts" / "m658_autoplay_feasibility.py",
        ROOT / "tests" / "test_m658_autoplay_feasibility.py",
        REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-658_data_generation_feasibility_preregistration.md",
        REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-658_preregistration_amendment_windows_output_path.md",
        REPO / "docs" / "plan" / "benchmark-seeds.md",
        out_dir / inputs["seed_file"],
        out_dir / inputs["config_file"],
        inputs_path,
    ]
    freeze_data = {
        "experiment_id": RUN_ID,
        "status": "FROZEN_BEFORE_COLLECTION",
        "test_labels_read": False,
        "preregistration": "ai-vault-scrabble/AI_Vault/experiments/M-658_data_generation_feasibility_preregistration.md",
        "source_commit": source_commit,
        "source_files": [
            {"path": str(path.relative_to(REPO)), "sha256": sha256(path)} for path in files
        ],
        "macondo": {
            "executable": str(MACONDO_EXE.relative_to(REPO)),
            "executable_sha256": sha256(MACONDO_EXE),
            "lexicon_sha256": sha256(lexicon_dir / "NWL23.kwg"),
            "leave_table_sha256": sha256(lexicon_dir / "NWL23.klv2"),
        },
        "seed_start": SEED_START,
        "seed_count": SEED_COUNT,
        "threads": THREADS,
        "cap_seconds": CAP_SECONDS,
    }
    path = out_dir / "implementation_freeze.json"
    path.write_text(json.dumps(freeze_data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return freeze_data


def validate_id_only(turn_path: Path, game_path: Path, stdout_path: Path) -> dict[str, Any]:
    """Read only IDs and headers; never access score/outcome/rack/move columns."""
    expected = {game_uid(i) for i in range(SEED_START, SEED_START + SEED_COUNT)}
    if not stdout_path.is_file():
        return {"status": "FAIL", "reason": "missing_stdout"}
    stdout = stdout_path.read_text(encoding="utf-8", errors="replace")
    if f"Starting {SEED_COUNT} games" not in stdout:
        return {"status": "FAIL", "reason": "autoplay_not_acknowledged"}
    if not game_path.is_file() or not turn_path.is_file():
        return {"status": "FAIL", "reason": "missing_game_or_turn_log"}
    try:
        with game_path.open(newline="", encoding="utf-8") as stream:
            rows = csv.reader(stream)
            header = next(rows, [])
            if not header or header[0] != "gameID":
                return {"status": "FAIL", "reason": "game_log_header_mismatch"}
            game_ids = [row[0] for row in rows if row]
        with turn_path.open(newline="", encoding="utf-8") as stream:
            rows = csv.reader(stream)
            header = next(rows, [])
            if len(header) < 2 or header[0:2] != ["playerID", "gameID"]:
                return {"status": "FAIL", "reason": "turn_log_header_mismatch"}
            turn_ids = set()
            turn_rows = 0
            for row in rows:
                if len(row) < 2:
                    return {"status": "FAIL", "reason": "malformed_turn_row"}
                turn_ids.add(row[1])
                turn_rows += 1
    except (OSError, UnicodeError, csv.Error, StopIteration) as exc:
        return {"status": "FAIL", "reason": f"unreadable_csv:{type(exc).__name__}"}
    actual = set(game_ids)
    if len(game_ids) != SEED_COUNT or len(actual) != SEED_COUNT:
        return {"status": "FAIL", "reason": "game_count_or_uniqueness_mismatch",
                "game_rows": len(game_ids), "unique_game_ids": len(actual)}
    if actual != expected:
        return {"status": "FAIL", "reason": "seed_id_set_mismatch"}
    if turn_rows == 0 or turn_ids != expected:
        return {"status": "FAIL", "reason": "turn_game_coverage_mismatch",
                "turn_rows": turn_rows, "turn_game_ids": len(turn_ids)}
    bytes_per_game = (game_path.stat().st_size + turn_path.stat().st_size) / SEED_COUNT
    return {
        "status": "PASS",
        "games": len(game_ids),
        "turn_rows": turn_rows,
        "bytes_per_game": bytes_per_game,
        "exact_seed_set": True,
    }


def collect(out_dir: Path = OUT, cap_seconds: float = CAP_SECONDS) -> dict[str, Any]:
    _refuse_reuse(out_dir)
    freeze_path = out_dir / "implementation_freeze.json"
    if not freeze_path.is_file():
        raise FileNotFoundError("run freeze after implementation and input audit")
    frozen = json.loads(freeze_path.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_BEFORE_COLLECTION" or frozen.get("test_labels_read") is not False:
        raise ValueError("M658 collection blocked by invalid implementation freeze")
    for item in frozen["source_files"]:
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M658 frozen source/input changed: {item['path']}")
    if sha256(MACONDO_EXE) != frozen["macondo"]["executable_sha256"]:
        raise ValueError("Macondo executable changed after M658 freeze")
    lexicon_dir = MACONDO / "data" / "lexica" / "gaddag"
    if sha256(lexicon_dir / "NWL23.kwg") != frozen["macondo"]["lexicon_sha256"]:
        raise ValueError("Macondo NWL23 lexicon changed after M658 freeze")
    if sha256(lexicon_dir / "NWL23.klv2") != frozen["macondo"]["leave_table_sha256"]:
        raise ValueError("Macondo leave table changed after M658 freeze")
    commit = subprocess.check_output(
        ["git", "-C", str(REPO / ".tools" / "macondo-src"), "rev-parse", "HEAD"], text=True
    ).strip()
    if commit != frozen["source_commit"]:
        raise ValueError("Macondo source checkout changed after M658 freeze")

    config_path = out_dir / "autoplay.config.json"
    stdout_path = out_dir / "macondo.stdout.log"
    turn_path = out_dir / f"{RUN_ID}.txt"
    game_path = out_dir / f"games-{RUN_ID}.txt"
    command = f'autoplay "{config_path.resolve()}"'
    env = os.environ.copy()
    env["GOMAXPROCS"] = str(THREADS)
    started = time.monotonic()
    return_code = None
    status = "complete"
    with stdout_path.open("wb") as output:
        process = subprocess.Popen(
            [str(MACONDO_EXE), command], cwd=out_dir,
            stdout=output, stderr=subprocess.STDOUT, env=env,
        )
        try:
            process.communicate(timeout=cap_seconds)
            return_code = process.returncode
            if return_code != 0:
                status = "macondo_nonzero_exit"
        except subprocess.TimeoutExpired:
            status = "wall_cap"
            process.kill()
            process.communicate()
            return_code = process.returncode
    elapsed = time.monotonic() - started
    validation = validate_id_only(turn_path, game_path, stdout_path)
    game_rate = SEED_COUNT / max(elapsed, 1e-9)
    raw_bytes = sum(path.stat().st_size for path in (turn_path, game_path) if path.is_file())
    gates = {
        "process_and_autoplay_acknowledged": status == "complete" and validation.get("status") == "PASS",
        "exact_seed_game_and_turn_coverage": validation.get("status") == "PASS",
        "throughput_at_least_100_games_per_second": game_rate >= MIN_GAMES_PER_SECOND,
        "raw_log_size_at_most_10000_bytes_per_game": raw_bytes / SEED_COUNT <= MAX_RAW_BYTES_PER_GAME,
        "within_wall_cap": status != "wall_cap",
    }
    result = {
        "experiment_id": RUN_ID,
        "status": "PASS" if all(gates.values()) else "FAIL",
        "interpretation": "INFRASTRUCTURE_ONLY_NO_GAME_OUTCOME_ANALYSIS",
        "process_status": status,
        "return_code": return_code,
        "elapsed_seconds": elapsed,
        "games_per_second": game_rate,
        "raw_log_bytes": raw_bytes,
        "raw_bytes_per_game": raw_bytes / SEED_COUNT,
        "validation": validation,
        "gates": gates,
        "turn_log_sha256": sha256(turn_path) if turn_path.is_file() else None,
        "game_log_sha256": sha256(game_path) if game_path.is_file() else None,
        "stdout_sha256": sha256(stdout_path),
        "freeze_sha256": sha256(freeze_path),
        "seed_block_retired_after_attempt": True,
        "outcomes_read": False,
    }
    (out_dir / "pilot_result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8"
    )
    return result


def _refuse_reuse(out_dir: Path) -> None:
    if (out_dir / "pilot_result.json").exists() or (out_dir / "macondo.stdout.log").exists():
        raise ValueError("M658 Stage 0 collection was attempted; its seed block is retired")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "freeze", "collect"))
    parser.add_argument("--out-dir", type=Path, default=OUT)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(args.out_dir)
    elif args.command == "freeze":
        result = freeze(args.out_dir)
    else:
        result = collect(args.out_dir)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
