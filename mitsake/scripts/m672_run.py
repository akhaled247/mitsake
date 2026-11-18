"""One-shot, output-isolated M672 champion-relative Macondo panels."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-672_implementation_freeze.json"
PREREG = EXP / "M-672_e4s8_protocol_repair_preregistration.md"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
EXTERNAL_RUNNER = ROOT / "scripts" / "ex043_macondo_panel.py"
SEEDS = {"screen": (20296153, 5), "confirm": (20296158, 20)}
WALL_CAP = {"screen": 7200.0, "confirm": 14400.0}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_freeze() -> None:
    if not FREEZE.is_file():
        raise RuntimeError("M672 source freeze is required before running panels")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("experiment") != "M672":
        raise RuntimeError("wrong M672 source freeze")
    for item in freeze["files"]:
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or digest(path) != item["sha256"]:
            raise RuntimeError(f"M672 frozen source mismatch: {item['path']}")
    for stage, (seed, games) in SEEDS.items():
        if freeze["stages"][stage] != {"base_seed": seed, "games_per_arm": games}:
            raise RuntimeError(f"M672 {stage} seed plan mismatch")


def write_run_manifest(stage: str, payload: dict) -> None:
    path = EXP / f"M-672_{stage}_run_manifest.json"
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def panel_command(stage: str, arm: str) -> list[str]:
    base_seed, games = SEEDS[stage]
    tag = f"M-672_{stage}_{arm}"
    cmd = [
        sys.executable, str(EXTERNAL_RUNNER),
        "--base-seed", str(base_seed), "--games", str(games),
        "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
        "--search-warmup-native",
        "--search-candidates", "6" if arm == "control" else "12",
        "--search-trials", "4" if arm == "control" else "8",
        "--search-rollout-depth", "1" if arm == "control" else "2",
        "--search-rollout-depth-ms-cap", "1200",
        "--search-exact-endgame-tile-threshold", "6",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy",
        "--search-candidate-pool", "equity" if arm == "control" else "equity4_score8_budget96",
        "--experiment-id", tag,
        "--json-out", str(EXP / f"{tag}_panel.json"),
        "--turn-jsonl-out", str(EXP / f"{tag}_turns.jsonl"),
    ]
    return cmd


def validate_cli_arguments() -> None:
    """Fail before opening a stage manifest if panel flags are not accepted."""
    for stage in ("screen", "confirm"):
        for arm in ("control", "treatment"):
            cmd = panel_command(stage, arm) + ["--help"]
            proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
            if proc.returncode != 0:
                raise RuntimeError(f"M672 panel CLI rejected {stage}/{arm}: {proc.stderr[-2000:]}")


def run(stage: str) -> None:
    verify_freeze()
    validate_cli_arguments()
    if stage == "confirm":
        activation = EXP / "M-672_screen_activation.json"
        screen = EXP / "M-672_screen_results.json"
        if not screen.is_file() or not activation.is_file():
            raise RuntimeError("M672 screen must pass integrity and be analyzed first")
        gate = json.loads(activation.read_text(encoding="utf-8"))
        if not gate.get("confirmation_authorized") or gate.get("screen_sha256") != digest(screen):
            raise RuntimeError("M672 confirmation activation gate did not pass")
    stage_started = time.monotonic()
    run_manifest = EXP / f"M-672_{stage}_run_manifest.json"
    if run_manifest.exists():
        raise RuntimeError(f"M672 {stage} run manifest exists; one attempt only")
    stage_status = {"experiment": "M672", "stage": stage, "arms": [],
                    "wall_cap_seconds": WALL_CAP[stage], "completed": False}
    write_run_manifest(stage, stage_status)
    for arm in ("control", "treatment"):
        cmd = panel_command(stage, arm)
        out_path = Path(cmd[cmd.index("--json-out") + 1])
        turns_path = Path(cmd[cmd.index("--turn-jsonl-out") + 1])
        console = EXP / f"M-672_{stage}_{arm}_console.log"
        if out_path.exists() or turns_path.exists() or console.exists():
            raise RuntimeError(f"M672 {stage}/{arm} outputs already exist; one attempt only")
        env = os.environ.copy()
        env.update({
            "SCRABBLE_ENGINE": "rust",
            "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
            "MACONDO_DEFAULT_LEXICON": "NWL23",
            "MACONDO_CGP_BOT_EXE": str(REPO / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"),
            "MACONDO_CGP_BOT_TIMEOUT_SIM": "24",
            "MACONDO_BOT_SIM_THREADS": "1",
            "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
            "MACONDO_ONNXRUNTIME_LIB": str(REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"),
        })
        remaining = WALL_CAP[stage] - (time.monotonic() - stage_started)
        if remaining <= 0:
            raise TimeoutError(f"M672 {stage} combined wall cap reached; retire the seed block")
        started = time.monotonic()
        try:
            with console.open("xb") as log:
                proc = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
                try:
                    return_code = proc.wait(timeout=remaining)
                except subprocess.TimeoutExpired as exc:
                    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                    proc.wait()
                    raise exc
        except subprocess.TimeoutExpired as exc:
            stage_status["arms"].append({"arm": arm, "return_code": None, "timed_out": True,
                                         "wall_seconds": round(time.monotonic() - started, 3),
                                         "console_sha256": digest(console) if console.is_file() else None})
            stage_status["combined_wall_seconds"] = round(time.monotonic() - stage_started, 3)
            write_run_manifest(stage, stage_status)
            raise TimeoutError(f"M672 {stage}/{arm} exceeded combined cap; retire seed block") from exc
        elapsed = time.monotonic() - started
        arm_status = {"arm": arm, "return_code": return_code, "wall_seconds": round(elapsed, 3),
                      "console_sha256": digest(console)}
        stage_status["arms"].append(arm_status)
        stage_status["combined_wall_seconds"] = round(time.monotonic() - stage_started, 3)
        write_run_manifest(stage, stage_status)
        print(json.dumps({"stage": stage, **arm_status}), flush=True)
        if return_code:
            raise SystemExit(f"M672 {stage}/{arm} failed; retire the full stage seed block")
    stage_status["combined_wall_seconds"] = round(time.monotonic() - stage_started, 3)
    stage_status["completed"] = True
    write_run_manifest(stage, stage_status)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("screen", "confirm"))
    args = parser.parse_args()
    run(args.stage)


if __name__ == "__main__":
    main()
