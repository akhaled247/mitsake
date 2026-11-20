"""One-shot, source-verified M743 200-game collection with an 8h cap."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
PANEL_SCRIPT = ENGINE / "scripts" / "ex043_macondo_panel.py"
MACONDO_DIR = ROOT / ".tools" / "macondo-v0.13.8"
FREEZE = EXP / "M-743_implementation_freeze.json"
WALL_CAP_SECONDS = 28_800


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def append_event(path: Path, value: dict) -> None:
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(value, sort_keys=True) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def verify_freeze() -> dict:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python interpreter: {sys.executable}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M743 implementation freeze is not ready")
    for relative, expected in freeze["source_sha256"].items():
        if sha(ROOT / relative) != expected:
            raise SystemExit(f"frozen source changed: {relative}")
    for relative, expected in freeze["binary_sha256"].items():
        if sha(ROOT / relative) != expected:
            raise SystemExit(f"frozen binary changed: {relative}")
    split = EXP / "M-743_seed_split.json"
    reservation = EXP / "M-743_seed_reservation.json"
    if (sha(split) != freeze["seed_split_sha256"]
            or sha(reservation) != freeze["seed_reservation_sha256"]):
        raise SystemExit("M743 seed split or reservation changed after freeze")
    return freeze


def stop_process_tree(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def main() -> None:
    argparse.ArgumentParser().parse_args()
    freeze = verify_freeze()
    stem = "M-743_calibration"
    panel = EXP / "bench-external" / f"{stem}_20297080_200games.json"
    turns = EXP / "bench-external" / f"{stem}_20297080_200games_turns.jsonl"
    log = EXP / "bench-external" / f"{stem}_20297080_200games.log"
    manifest = EXP / f"{stem}_collection_manifest.json"
    events = EXP / f"{stem}_collection_events.jsonl"
    summary = EXP / f"{stem}_collection_summary.json"
    if any(path.exists() for path in (panel, turns, log, manifest, events, summary)):
        raise SystemExit("M743 collection outputs already exist; no retry is allowed")

    command = [
        str(PYTHON), str(PANEL_SCRIPT), "--experiment-id", "M743-WINPROB-CALIBRATION",
        "--base-seed", "20297080", "--games", "200", "--seat-swap-pairs",
        "--macondo-dir", str(MACONDO_DIR), "--macondo-opponent", "macondo-simming",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
        "--search-candidates", "12", "--search-trials", "8",
        "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy", "--search-depth2-objective", "spread",
        "--search-depth2-transition", "legacy", "--search-depth2-allocator", "uniform",
        "--search-depth2-rack-sampling", "uniform", "--search-opponent-rack-model", "uniform",
        "--search-exact-endgame-tile-threshold", "6", "--search-warmup-native",
        "--turn-jsonl-out", str(turns), "--json-out", str(panel),
    ]
    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "EX043_OPPONENT_VERSION": "v0.13.8+NWL23.kwg+cgp-bot",
        "MACONDO_CGP_BOT_EXE": str((ROOT / ".tools" / "macondo-cgp-bot.exe").resolve()),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "600",
    })
    record = {
        "experiment_id": "M-743",
        "status": "RUN_PLAN_FROZEN",
        "freeze_sha256": freeze["freeze_sha256"],
        "seed_range": [20297080, 20297179],
        "games": 200,
        "wall_cap_seconds": WALL_CAP_SECONDS,
        "command": command,
        "environment": {key: env[key] for key in (
            "SCRABBLE_ENGINE", "EX043_OPPONENT_VERSION", "MACONDO_CGP_BOT_EXE",
            "MACONDO_CGP_BOT_TIMEOUT_SIM")},
        "policy": "one shot; failure retires the reserved block; no replacement",
    }
    manifest.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    append_event(events, {"event": "COLLECTION_STARTED", "timestamp_local": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                          "pid_parent": os.getpid(), "freeze_sha256": freeze["freeze_sha256"]})
    started = time.monotonic()
    status, exit_code = "INCOMPLETE", 1
    with log.open("xb") as output:
        options = {"cwd": ENGINE, "env": env, "stdout": output, "stderr": subprocess.STDOUT}
        if os.name == "nt":
            options["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            options["start_new_session"] = True
        proc = subprocess.Popen(command, **options)
        try:
            exit_code = proc.wait(timeout=WALL_CAP_SECONDS)
        except subprocess.TimeoutExpired:
            stop_process_tree(proc)
            exit_code = 124
    elapsed = time.monotonic() - started
    if exit_code == 0 and panel.is_file() and turns.is_file():
        status = "COLLECTION_PROCESS_COMPLETE_INTEGRITY_PENDING"
        artifacts = {
            "panel": {"path": panel.relative_to(ROOT).as_posix(), "sha256": sha(panel), "bytes": panel.stat().st_size},
            "turns": {"path": turns.relative_to(ROOT).as_posix(), "sha256": sha(turns), "bytes": turns.stat().st_size},
            "log": {"path": log.relative_to(ROOT).as_posix(), "sha256": sha(log), "bytes": log.stat().st_size},
        }
    else:
        status = "COLLECTION_FAILED_BLOCK_RETIRED"
        artifacts = {}
    result = {"experiment_id": "M-743", "status": status, "exit_code": exit_code,
              "elapsed_seconds": elapsed, "artifacts": artifacts,
              "seed_block_retired": True,
              "note": "A successful process still requires frozen dataset integrity checks."}
    summary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    append_event(events, {"event": status, **result})
    print(json.dumps(result, indent=2))
    if status != "COLLECTION_PROCESS_COMPLETE_INTEGRITY_PENDING":
        raise SystemExit(exit_code or 1)


if __name__ == "__main__":
    main()
