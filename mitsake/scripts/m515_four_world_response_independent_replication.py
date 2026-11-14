"""Run M515's frozen paired EX-182/M507 Macondo screen under one wall cap."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
MASTER_SEED = "4d35313500000000000000000000000000000000000000000000000000000000"
HELPER_VERSION = "v0.13.9+NWL23.kwg+cgp-bot+cgo-1p2+M515"


def _kill_tree(proc: subprocess.Popen) -> None:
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-seed", type=int, default=20269613)
    parser.add_argument("--games", type=int, default=20)
    parser.add_argument("--cap-seconds", type=float, default=14400.0)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments",
    )
    parser.add_argument(
        "--macondo-dir", type=Path, default=REPO / ".tools" / "macondo-v0.13.9"
    )
    parser.add_argument(
        "--helper",
        type=Path,
        default=REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe",
    )
    args = parser.parse_args()
    if args.games != 20 or args.base_seed != 20269613:
        parser.error("M515 cohort is frozen at 20 games per arm and base seed 20269613")

    out_dir = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    names = [
        f"M-515_{arm}.{suffix}"
        for arm in ("control", "treatment")
        for suffix in ("json", "jsonl", "log")
    ] + ["M-515_supervisor.json"]
    existing = [name for name in names if (out_dir / name).exists()]
    if existing:
        raise FileExistsError(f"refusing to overwrite M515 outputs: {existing}")
    if not (args.macondo_dir / "macondo.exe").is_file():
        raise FileNotFoundError(args.macondo_dir / "macondo.exe")
    if not args.helper.is_file():
        raise FileNotFoundError(args.helper)

    env = os.environ.copy()
    env["SCRABBLE_ENGINE"] = "rust"
    env["MACONDO_CGP_BOT_EXE"] = str(args.helper.resolve())
    env["MACONDO_BOT_MASTER_SEED"] = MASTER_SEED
    env.pop("MACONDO_BOT_SEED", None)
    env["MACONDO_BOT_SIM_THREADS"] = "1"
    env["MACONDO_BOT_DECISION_TIMEOUT_SEC"] = "3.0"
    env["MACONDO_DEFAULT_LEXICON"] = "NWL23"
    env["MACONDO_DATA_PATH"] = str((args.macondo_dir / "data").resolve())
    env["EX043_OPPONENT_VERSION"] = HELPER_VERSION

    common = [
        sys.executable,
        str(ROOT / "scripts" / "ex043_macondo_panel.py"),
        "--base-seed", str(args.base_seed),
        "--games", str(args.games),
        "--macondo-dir", str(args.macondo_dir.resolve()),
        "--macondo-opponent", "macondo-simming",
        "--search-trials", "8",
        "--search-candidates", "12",
        "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "1200",
        "--search-total-decision-deadline-ms", "1200",
        "--search-decision-deadline-reserve-ms", "300",
        "--search-warmup-native",
        "--search-exact-endgame-tile-threshold", "6",
        "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy",
        "--search-exact-endgame-keep-completed-action",
        "--search-exact-endgame-root-order", "0",
    ]
    started = time.monotonic()
    runs: list[dict] = []
    status = "COMPLETE"
    for arm, inner_eval in (
        ("control", "score"),
        ("treatment", "counter_search_expected4"),
    ):
        remaining = args.cap_seconds - (time.monotonic() - started)
        if remaining <= 0:
            status = "COMBINED_CAP_EXPIRED"
            break
        panel_json = out_dir / f"M-515_{arm}.json"
        turn_jsonl = out_dir / f"M-515_{arm}.jsonl"
        log_path = out_dir / f"M-515_{arm}.log"
        command = common + [
            "--experiment-id", f"M-515-{arm}",
            "--search-depth2-inner-eval", inner_eval,
            "--json-out", str(panel_json),
            "--turn-jsonl-out", str(turn_jsonl),
            "--include-search-rack-in-turns",
        ]
        arm_start = time.monotonic()
        with log_path.open("w", encoding="utf-8") as log:
            proc = subprocess.Popen(
                command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT
            )
            try:
                returncode = proc.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                _kill_tree(proc)
                status = "COMBINED_CAP_EXPIRED"
                runs.append({
                    "arm": arm,
                    "inner_eval": inner_eval,
                    "returncode": None,
                    "elapsed_seconds": time.monotonic() - arm_start,
                    "partial_outputs": [str(panel_json), str(turn_jsonl), str(log_path)],
                })
                break
        runs.append({
            "arm": arm,
            "inner_eval": inner_eval,
            "returncode": returncode,
            "elapsed_seconds": time.monotonic() - arm_start,
            "panel_json": str(panel_json),
            "turn_jsonl": str(turn_jsonl),
            "log": str(log_path),
        })
        if returncode != 0:
            status = "PANEL_PROCESS_FAILED"
            break

    record = {
        "experiment_id": "M-515",
        "status": status,
        "base_seed": args.base_seed,
        "games_per_arm": args.games,
        "combined_wall_cap_seconds": args.cap_seconds,
        "elapsed_seconds": time.monotonic() - started,
        "macondo_master_seed": MASTER_SEED,
        "macondo_sim_threads": 1,
        "macondo_decision_timeout_seconds": 3.0,
        "helper_version_label": HELPER_VERSION,
        "runs": runs,
    }
    (out_dir / "M-515_supervisor.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(record, indent=2))
    return 0 if status == "COMPLETE" else 1


if __name__ == "__main__":
    raise SystemExit(main())






