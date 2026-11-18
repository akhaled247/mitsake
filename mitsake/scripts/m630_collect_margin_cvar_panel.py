"""Collect one M630 stage with arm results withheld until both panels finish."""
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
STAGES = {
    "screen": (20270773, 5, 2 * 60 * 60, "M-630_screen_freeze.json"),
    "confirmation": (20270778, 10, 4 * 60 * 60, "M-630_confirmation_freeze.json"),
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_arm(stage: str, arm: str, objective: str, start_seed: int, games: int,
            env: dict[str, str], deadline: float) -> dict:
    label = "spread" if arm == "A_spread" else "margin_cvar25"
    stem = f"M-630_{stage}_{label}_{start_seed}_{games}games"
    panel = EXP / "bench-external" / f"{stem}.json"
    turns = EXP / "bench-external" / f"{stem}_turns.jsonl"
    log = EXP / "bench-external" / f"{stem}.log"
    if panel.exists() or turns.exists() or log.exists():
        raise RuntimeError(f"refusing to overwrite prior {arm} artifact")
    command = [
        sys.executable, str(PANEL_SCRIPT),
        "--base-seed", str(start_seed), "--games", str(games),
        "--json-out", str(panel), "--turn-jsonl-out", str(turns),
        "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
        "--experiment-id", "M-630",
        "--search-trials", "64", "--search-candidates", "12",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
        "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy",
        "--search-depth2-objective", objective, "--search-warmup-native",
    ]
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("M630 combined wall cap exhausted before arm launch")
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
        "panel_sha256": digest(panel),
        "turns": str(turns.relative_to(ROOT)),
        "turns_sha256": digest(turns),
        "log": str(log.relative_to(ROOT)),
        "log_sha256": digest(log),
    }


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in STAGES:
        raise SystemExit("usage: m630_collect_margin_cvar_panel.py screen|confirmation")
    stage = sys.argv[1]
    start_seed, games, deadline_seconds, freeze_name = STAGES[stage]
    freeze_path = EXP / freeze_name
    manifest_path = EXP / f"M-630_{stage}_collection_manifest.json"
    if not freeze_path.is_file():
        raise SystemExit(f"missing precollection freeze: {freeze_path.name}")
    if manifest_path.exists():
        raise SystemExit(f"refusing to overwrite {manifest_path.name}")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if freeze.get("stage") != stage or freeze.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("precollection freeze does not match this stage")
    mismatches = [
        item["path"] for item in freeze["frozen_files"]
        if digest(Path(item["path"]) if Path(item["path"]).is_absolute() else ROOT / item["path"])
        != item["sha256"]
    ]
    if mismatches:
        raise SystemExit(f"frozen source/runtime/artifact hash mismatch: {mismatches}")
    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_CGP_BOT_EXE": str(BOT),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "1200",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
        "MACONDO_ONNXRUNTIME_LIB": str(ONNX),
    })
    started = time.monotonic()
    deadline = started + deadline_seconds
    manifest = {"experiment_id": "M-630", "stage": stage, "status": "RUNNING", "arms": []}
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    try:
        manifest["arms"].append(run_arm(stage, "A_spread", "spread", start_seed, games, env, deadline))
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        manifest["arms"].append(run_arm(stage, "B_margin_cvar25", "margin_cvar25", start_seed, games, env, deadline))
        manifest["status"] = "COMPLETE"
    except BaseException as exc:
        manifest["status"] = "INCOMPLETE"
        manifest["failure"] = repr(exc)
        manifest["elapsed_seconds"] = time.monotonic() - started
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise
    manifest["elapsed_seconds"] = time.monotonic() - started
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-630", "stage": stage, "status": manifest["status"],
                      "elapsed_seconds": manifest["elapsed_seconds"], "arm_count": len(manifest["arms"])}), flush=True)


if __name__ == "__main__":
    main()
