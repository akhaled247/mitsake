"""Run M476's matched posterior screen under one cap and seeded Macondo calls."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER_SEED = "4d34373600000000000000000000000000000000000000000000000000000000"
HELPER_VERSION = "v0.13.8+NWL23.kwg+cgp-bot+seeded-cgp-v1+threads16"


def run(args: argparse.Namespace) -> int:
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    names = [f"M-476_{arm}.{ext}" for arm in ("control", "treatment") for ext in ("json", "jsonl", "log")]
    names.append("M-476_supervisor.json")
    existing = [name for name in names if (output_dir / name).exists()]
    if existing:
        raise FileExistsError(f"refusing to overwrite M476 outputs: {existing}")

    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["MACONDO_CGP_BOT_EXE"] = str(args.helper.resolve())
    env["MACONDO_BOT_MASTER_SEED"] = MASTER_SEED
    env["MACONDO_BOT_SIM_THREADS"] = "16"
    env["MACONDO_CGP_BOT_TIMEOUT_SIM"] = "1200"
    env["EX043_OPPONENT_VERSION"] = HELPER_VERSION
    env.pop("MACONDO_BOT_SEED", None)
    started = time.monotonic()
    runs = []

    for arm, model in (("control", "uniform"), ("treatment", "observed_play_softmax_native_budgeted_posterior")):
        remaining = args.cap_seconds - (time.monotonic() - started)
        if remaining <= 0:
            break
        panel_json = output_dir / f"M-476_{arm}.json"
        turn_jsonl = output_dir / f"M-476_{arm}.jsonl"
        log_path = output_dir / f"M-476_{arm}.log"
        command = [
            sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"),
            "--experiment-id", f"M-476-{arm}", "--base-seed", str(args.seed),
            "--games", str(args.games), "--macondo-dir", str(args.macondo_dir.resolve()),
            "--macondo-opponent", "macondo-simming", "--json-out", str(panel_json),
            "--turn-jsonl-out", str(turn_jsonl), "--include-search-rack-in-turns",
            "--search-trials", "48", "--search-candidates", "12",
            "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
            "--search-total-decision-deadline-ms", "6000",
            "--search-decision-deadline-reserve-ms", "250", "--search-warmup-native",
            "--search-exact-endgame-tile-threshold", "6", "--search-candidate-pool",
            "equity_score_union", "--search-reply-eval", "max_score",
            "--search-rollout-utility", "legacy", "--search-opponent-rack-model", model,
        ]
        arm_started = time.monotonic()
        with log_path.open("w", encoding="utf-8") as log_file:
            proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log_file, stderr=subprocess.STDOUT)
            try:
                returncode = proc.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                else:
                    proc.kill()
                proc.wait()
                record = {
                    "experiment": "M-476", "status": "COMBINED_CAP_TIMEOUT",
                    "cap_seconds": args.cap_seconds, "elapsed_seconds": time.monotonic() - started,
                    "helper": str(args.helper.resolve()), "helper_master_seed": MASTER_SEED,
                    "sim_threads": 16, "runs": runs, "timed_out_arm": arm,
                    "partial_outputs": [str(panel_json), str(turn_jsonl), str(log_path)],
                }
                (output_dir / "M-476_supervisor.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
                return 124
        run_record = {
            "arm": arm, "opponent_rack_model": model, "returncode": returncode,
            "elapsed_seconds": time.monotonic() - arm_started,
            "panel_json": str(panel_json), "turn_jsonl": str(turn_jsonl), "log": str(log_path),
        }
        runs.append(run_record)
        if returncode != 0:
            record = {"experiment": "M-476", "status": "ARM_FAILED", "cap_seconds": args.cap_seconds,
                      "elapsed_seconds": time.monotonic() - started, "helper": str(args.helper.resolve()),
                      "helper_master_seed": MASTER_SEED, "sim_threads": 16, "runs": runs}
            (output_dir / "M-476_supervisor.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            return returncode

    record = {
        "experiment": "M-476", "status": "BOTH_PANELS_COMPLETE" if len(runs) == 2 else "COMBINED_CAP_EXHAUSTED",
        "cap_seconds": args.cap_seconds, "elapsed_seconds": time.monotonic() - started,
        "seed": args.seed, "games_per_arm": args.games, "helper": str(args.helper.resolve()),
        "helper_master_seed": MASTER_SEED, "sim_threads": 16, "runs": runs,
    }
    (output_dir / "M-476_supervisor.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return 0 if len(runs) == 2 else 124


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--games", type=int, default=5)
    parser.add_argument("--macondo-dir", type=Path, required=True)
    parser.add_argument("--helper", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--cap-seconds", type=float, default=7200.0)
    raise SystemExit(run(parser.parse_args()))
