"""Collect M482's frozen five-game public-state cohort under one hard cap."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT = "M-482"
BASE_SEED = 20268178
GAMES = 5
MASTER_SEED = "4d34383200000000000000000000000000000000000000000000000000000000"
HELPER_VERSION = "v0.13.8+NWL23.kwg+cgp-bot+seeded-cgp-v1+threads16"
CAP_SECONDS = 7200.0


def run(macondo_dir: Path, helper: Path, output_dir: Path, cap_seconds: float) -> dict:
    if cap_seconds <= 0 or cap_seconds > CAP_SECONDS:
        raise ValueError(f"cap_seconds must be in (0, {CAP_SECONDS}]")
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "panel": output_dir / "M-482_control.json",
        "trace": output_dir / "M-482_control.jsonl",
        "log": output_dir / "M-482_control.log",
        "supervisor": output_dir / "M-482_supervisor.json",
    }
    existing = [str(path) for path in paths.values() if path.exists()]
    if existing:
        raise FileExistsError(f"refusing to overwrite M482 outputs: {existing}")
    macondo_dir = macondo_dir.resolve()
    helper = helper.resolve()
    if not macondo_dir.is_dir() or not helper.is_file():
        raise FileNotFoundError("pinned Macondo directory or seeded helper is unavailable")

    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["MACONDO_CGP_BOT_EXE"] = str(helper)
    env["MACONDO_BOT_MASTER_SEED"] = MASTER_SEED
    env["MACONDO_BOT_SIM_THREADS"] = "16"
    env["MACONDO_CGP_BOT_TIMEOUT_SIM"] = "1200"
    env["EX043_OPPONENT_VERSION"] = HELPER_VERSION
    env.pop("MACONDO_BOT_SEED", None)
    command = [
        sys.executable,
        str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--experiment-id", "M-482-control",
        "--base-seed", str(BASE_SEED),
        "--games", str(GAMES),
        "--macondo-dir", str(macondo_dir),
        "--macondo-opponent", "macondo-simming",
        "--json-out", str(paths["panel"]),
        "--turn-jsonl-out", str(paths["trace"]),
        "--include-search-rack-in-turns",
        "--search-trials", "48",
        "--search-candidates", "12",
        "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "6000",
        "--search-total-decision-deadline-ms", "6000",
        "--search-decision-deadline-reserve-ms", "250",
        "--search-warmup-native",
        "--search-exact-endgame-tile-threshold", "6",
        "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy",
        "--search-opponent-rack-model", "uniform",
    ]
    started = time.monotonic()
    with paths["log"].open("w", encoding="utf-8") as log_file:
        proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log_file, stderr=subprocess.STDOUT)
        try:
            returncode = proc.wait(timeout=cap_seconds)
            status = "COMPLETE" if returncode == 0 else "COLLECTOR_FAILED"
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
            else:
                proc.kill()
            proc.wait()
            returncode = 124
            status = "HARD_CAP_TIMEOUT"
    result = {
        "schema_version": 1,
        "experiment_id": EXPERIMENT,
        "status": status,
        "returncode": returncode,
        "elapsed_seconds": time.monotonic() - started,
        "seed_start": BASE_SEED,
        "seed_end": BASE_SEED + GAMES - 1,
        "games": GAMES,
        "opponent": "NWL23 Macondo v0.13.8 macondo-simming/SIMMING_BOT",
        "opponent_helper_version": HELPER_VERSION,
        "helper_path": str(helper),
        "helper_master_seed": MASTER_SEED,
        "sim_threads": 16,
        "macondo_dir": str(macondo_dir),
        "cap_seconds": cap_seconds,
        "commands": command,
        "artifacts": {key: str(path) for key, path in paths.items() if path.exists()},
    }
    paths["supervisor"].write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--macondo-dir", type=Path, required=True)
    parser.add_argument("--helper", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--cap-seconds", type=float, default=CAP_SECONDS)
    args = parser.parse_args()
    result = run(args.macondo_dir, args.helper, args.output_dir, args.cap_seconds)
    print(json.dumps({key: value for key, value in result.items() if key != "commands"}, indent=2))
    raise SystemExit(0 if result["status"] == "COMPLETE" else result["returncode"] or 1)


if __name__ == "__main__":
    main()
