"""Collect one frozen M629 Macondo NWL23 action/rack-label stage."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL = MITSake / "scripts" / "ex043_macondo_panel.py"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
MASTER_SEED = "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe"


def _sha(path: Path) -> str:
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def _verify_freeze(stage: str) -> None:
    freeze_path = EXPERIMENTS / f"M-629_{stage}_freeze.json"
    if not freeze_path.is_file():
        raise RuntimeError(f"stage must be frozen before collection: {freeze_path}")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if freeze.get("stage") != stage or freeze.get("status") != "FROZEN_PRE_COLLECTION_AND_SCORING":
        raise RuntimeError("stage freeze metadata is invalid")
    for entry in freeze.get("frozen_files", []):
        path = ROOT / entry["path"] if not Path(entry["path"]).is_absolute() else Path(entry["path"])
        if not path.is_file() or _sha(path) != entry["sha256"]:
            raise RuntimeError(f"frozen input changed or missing: {entry['path']}")
    if stage == "confirmation":
        dev_path = EXPERIMENTS / "M-629_action_conditioned_development_20270733_20270752_analysis.json"
        dev = json.loads(dev_path.read_text(encoding="utf-8"))
        if dev.get("status") != "PASS_ADVANCE_TO_CONFIRMATION":
            raise RuntimeError("confirmation is conditional on a passing development gate")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("development", "confirmation"))
    args = parser.parse_args()
    _verify_freeze(args.stage)
    start, stop = (20270733, 20270752) if args.stage == "development" else (20270753, 20270772)
    prefix = f"M-629_action_conditioned_{args.stage}_{start}_{stop}"
    panel_out = EXPERIMENTS / "bench-external" / f"{prefix}.json"
    turns_out = EXPERIMENTS / "bench-external" / f"{prefix}_turns.jsonl"
    if panel_out.exists() or turns_out.exists():
        raise SystemExit("refusing to overwrite an existing M629 collection artifact")
    for required in (PANEL, MACONDO, BOT, ONNX):
        if not required.exists():
            raise FileNotFoundError(required)

    env = os.environ.copy()
    env.update(
        {
            "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
            "MACONDO_DEFAULT_LEXICON": "NWL23",
            "MACONDO_CGP_BOT_EXE": str(BOT),
            "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_BOT_MASTER_SEED": MASTER_SEED,
            "MACONDO_ONNXRUNTIME_LIB": str(ONNX),
        }
    )
    command = [
        sys.executable,
        str(PANEL),
        "--base-seed",
        str(start),
        "--games",
        "20",
        "--json-out",
        str(panel_out),
        "--turn-jsonl-out",
        str(turns_out),
        "--include-macondo-rack-in-turns",
        "--macondo-dir",
        str(MACONDO),
        "--macondo-opponent",
        "macondo-simming",
        "--experiment-id",
        "M-629",
        "--search-trials",
        "8",
        "--search-candidates",
        "12",
        "--search-rollout-depth",
        "2",
        "--search-rollout-depth-ms-cap",
        "1200",
        "--search-candidate-pool",
        "equity_score_union",
        "--search-reply-eval",
        "max_score",
        "--search-rollout-utility",
        "legacy",
        "--search-depth2-objective",
        "spread",
        "--search-warmup-native",
    ]
    started = time.perf_counter()
    print(json.dumps({"stage": args.stage, "seed_range": [start, stop], "command": command}), flush=True)
    try:
        completed = subprocess.run(command, cwd=MITSake, env=env, timeout=3600)
    except subprocess.TimeoutExpired:
        print(
            json.dumps(
                {
                    "status": "STAGE_TIMEOUT",
                    "partial_panel_exists": panel_out.exists(),
                    "partial_turns_exists": turns_out.exists(),
                    "elapsed_seconds": time.perf_counter() - started,
                }
            ),
            flush=True,
        )
        raise SystemExit(124)
    if completed.returncode:
        print(
            json.dumps(
                {"status": "COLLECTOR_FAILED", "returncode": completed.returncode,
                 "elapsed_seconds": time.perf_counter() - started}
            ),
            flush=True,
        )
        raise SystemExit(completed.returncode)
    print(
        json.dumps(
            {
                "status": "COLLECTION_PROCESS_COMPLETE",
                "stage": args.stage,
                "panel": str(panel_out),
                "turns": str(turns_out),
                "elapsed_seconds": time.perf_counter() - started,
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
