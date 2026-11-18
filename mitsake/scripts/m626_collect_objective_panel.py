"""Run M626's 100-pair objective panel with arm output withheld until completion."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PANEL_SCRIPT = MITSake / "scripts" / "ex043_macondo_panel.py"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"


def run_arm(arm: str, objective: str, env: dict[str, str], deadline: float) -> dict:
    base = f"M-626_{arm}_20270573_20270672"
    panel = EXP / "bench-external" / f"{base}.json"
    turns = EXP / "bench-external" / f"{base}_turns.jsonl"
    log = EXP / "bench-external" / f"{base}.log"
    if panel.exists() or turns.exists() or log.exists():
        raise RuntimeError(f"refusing to overwrite prior {arm} artifact")
    command = [
        sys.executable, str(PANEL_SCRIPT),
        "--base-seed", "20270573", "--games", "100",
        "--json-out", str(panel), "--turn-jsonl-out", str(turns),
        "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
        "--experiment-id", "M-626",
        "--search-trials", "8", "--search-candidates", "12",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
        "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy",
        "--search-depth2-objective", objective, "--search-warmup-native",
    ]
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("combined four-hour wall cap exhausted before arm launch")
    print(json.dumps({"stage": "arm_started", "arm": arm}), flush=True)
    with log.open("wb") as log_stream:
        completed = subprocess.run(
            command, cwd=MITSake, env=env, timeout=remaining,
            stdout=log_stream, stderr=subprocess.STDOUT,
        )
    if completed.returncode:
        raise RuntimeError(f"{arm} panel returned {completed.returncode}; preserve outputs and stop")
    return {
        "arm": arm,
        "objective": objective,
        "panel": str(panel.relative_to(ROOT)),
        "panel_sha256": hashlib.sha256(panel.read_bytes()).hexdigest(),
        "turns": str(turns.relative_to(ROOT)),
        "turns_sha256": hashlib.sha256(turns.read_bytes()).hexdigest(),
        "log": str(log.relative_to(ROOT)),
        "log_sha256": hashlib.sha256(log.read_bytes()).hexdigest(),
    }


def main() -> None:
    output = EXP / "M-626_collection_manifest.json"
    if output.exists():
        raise SystemExit("refusing to overwrite M626 collection manifest")
    env = os.environ.copy()
    env.update({
        "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_CGP_BOT_EXE": str(BOT),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
        "MACONDO_ONNXRUNTIME_LIB": str(ONNX),
    })
    started = time.monotonic()
    deadline = started + 4 * 60 * 60
    manifest = {"experiment_id": "M-626", "status": "RUNNING", "arms": []}
    output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    try:
        manifest["arms"].append(run_arm("A_spread", "spread", env, deadline))
        output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        manifest["arms"].append(run_arm("B_empirical_win", "empirical_win_prob", env, deadline))
        manifest["status"] = "COMPLETE"
    except BaseException as exc:
        manifest["status"] = "INCOMPLETE"
        manifest["failure"] = repr(exc)
        manifest["elapsed_seconds"] = time.monotonic() - started
        output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise
    manifest["elapsed_seconds"] = time.monotonic() - started
    output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-626", "status": manifest["status"],
                      "elapsed_seconds": manifest["elapsed_seconds"],
                      "arm_count": len(manifest["arms"])}), flush=True)


if __name__ == "__main__":
    main()
