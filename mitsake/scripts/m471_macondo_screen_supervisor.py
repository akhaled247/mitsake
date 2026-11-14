"""Run both frozen M471 five-game panels under one combined wall cap."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(args: argparse.Namespace) -> int:
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    names = (
        "M-471_control.json",
        "M-471_control.jsonl",
        "M-471_treatment.json",
        "M-471_treatment.jsonl",
        "M-471_supervisor.json",
        "M-471_control.log",
        "M-471_treatment.log",
    )
    existing = [name for name in names if (output_dir / name).exists()]
    if existing:
        raise FileExistsError(f"refusing to overwrite M471 outputs: {existing}")

    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    started = time.monotonic()
    runs = []
    for arm, root_order in (("control", 0), ("treatment", 13)):
        remaining = args.cap_seconds - (time.monotonic() - started)
        if remaining <= 0:
            break
        panel_json = output_dir / f"M-471_{arm}.json"
        turn_jsonl = output_dir / f"M-471_{arm}.jsonl"
        log_path = output_dir / f"M-471_{arm}.log"
        command = [
            sys.executable,
            str(ROOT / "scripts" / "ex043_macondo_panel.py"),
            "--experiment-id",
            f"M-471-{arm}",
            "--base-seed",
            str(args.seed),
            "--games",
            str(args.games),
            "--macondo-dir",
            str(args.macondo_dir.resolve()),
            "--macondo-opponent",
            "macondo-simming",
            "--json-out",
            str(panel_json),
            "--turn-jsonl-out",
            str(turn_jsonl),
            "--include-search-rack-in-turns",
            "--search-trials",
            "8",
            "--search-candidates",
            "12",
            "--search-rollout-depth",
            "2",
            "--search-rollout-depth-ms-cap",
            "1200",
            "--search-total-decision-deadline-ms",
            "1200",
            "--search-decision-deadline-reserve-ms",
            "300",
            "--search-warmup-native",
            "--search-exact-endgame-tile-threshold",
            "6",
            "--search-candidate-pool",
            "equity_score_union",
            "--search-reply-eval",
            "max_score",
            "--search-rollout-utility",
            "legacy",
            "--search-exact-endgame-keep-completed-action",
            "--search-exact-endgame-root-order",
            str(root_order),
        ]
        arm_started = time.monotonic()
        with log_path.open("w", encoding="utf-8") as log_file:
            proc = subprocess.Popen(
                command,
                cwd=ROOT,
                env=env,
                stdout=log_file,
                stderr=subprocess.STDOUT,
            )
            try:
                returncode = proc.wait(timeout=remaining)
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
                record = {
                    "experiment": "M-471",
                    "status": "COMBINED_CAP_TIMEOUT",
                    "cap_seconds": args.cap_seconds,
                    "elapsed_seconds": time.monotonic() - started,
                    "runs": runs,
                    "timed_out_arm": arm,
                    "partial_outputs": [str(panel_json), str(turn_jsonl), str(log_path)],
                }
                (output_dir / "M-471_supervisor.json").write_text(
                    json.dumps(record, indent=2) + "\n", encoding="utf-8"
                )
                return 124
        run_record = {
            "arm": arm,
            "root_order": root_order,
            "returncode": returncode,
            "elapsed_seconds": time.monotonic() - arm_started,
            "panel_json": str(panel_json),
            "turn_jsonl": str(turn_jsonl),
            "log": str(log_path),
        }
        runs.append(run_record)
        if returncode != 0:
            record = {
                "experiment": "M-471",
                "status": "ARM_FAILED",
                "cap_seconds": args.cap_seconds,
                "elapsed_seconds": time.monotonic() - started,
                "runs": runs,
            }
            (output_dir / "M-471_supervisor.json").write_text(
                json.dumps(record, indent=2) + "\n", encoding="utf-8"
            )
            return returncode

    record = {
        "experiment": "M-471",
        "status": "BOTH_PANELS_COMPLETE" if len(runs) == 2 else "COMBINED_CAP_EXHAUSTED",
        "cap_seconds": args.cap_seconds,
        "elapsed_seconds": time.monotonic() - started,
        "seed": args.seed,
        "games_per_arm": args.games,
        "runs": runs,
    }
    (output_dir / "M-471_supervisor.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )
    return 0 if len(runs) == 2 else 124


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--games", type=int, default=5)
    parser.add_argument("--macondo-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--cap-seconds", type=float, default=7200.0)
    raise SystemExit(run(parser.parse_args()))
