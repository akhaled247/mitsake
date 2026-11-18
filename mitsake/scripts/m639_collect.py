"""Run frozen M639 T3 and phase-aware posterior arms on common seeds."""
from __future__ import annotations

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
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PYTHON = ENGINE / ".venv/Scripts/python.exe"
FREEZE = EXP / "M-639_implementation_freeze.json"
MANIFEST = EXP / "M-639_collection_manifest.json"
PANEL = EXP / "bench-external"
MACONDO = ROOT / ".tools/macondo-v0.13.9"
BOT = ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stop_tree(process: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()


def verify_freeze(frozen: dict) -> None:
    for item in frozen["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            raise SystemExit(f"M639 frozen input mismatch: {item['path']}")


def arm_paths(arm: str) -> tuple[Path, Path, Path]:
    stem = f"M-639_{arm}_20270963_20games"
    return PANEL / f"{stem}.json", PANEL / f"{stem}_turns.jsonl", PANEL / f"{stem}.log"


def run_arm(arm: str, model: str, env: dict, manifest: dict) -> None:
    panel, turns, log = arm_paths(arm)
    if any(p.exists() for p in (panel, turns, log)):
        raise SystemExit(f"refusing to overwrite M639 {arm} artifact")
    command = [
        str(PYTHON), str(ENGINE / "scripts/ex043_macondo_panel.py"),
        "--experiment-id", f"M-639-{arm}", "--base-seed", "20270963", "--games", "20",
        "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
        "--search-trials", "8", "--search-candidates", "12", "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "1200", "--search-total-decision-deadline-ms", "2500",
        "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy", "--search-opponent-rack-model", model,
        "--search-warmup-native", "--json-out", str(panel), "--turn-jsonl-out", str(turns),
    ]
    started = time.monotonic()
    with log.open("xb") as log_handle:
        kwargs = {"cwd": ENGINE, "env": env, "stdout": log_handle,
                  "stderr": subprocess.STDOUT}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        process = subprocess.Popen(command, **kwargs)
        try:
            code = process.wait(timeout=7200)
        except subprocess.TimeoutExpired:
            stop_tree(process)
            manifest.update(status="INCOMPLETE", failed_arm=arm,
                            failure="7200-second arm cap; complete seed block retired",
                            elapsed_seconds_by_arm={**manifest.get("elapsed_seconds_by_arm", {}),
                                                    arm: time.monotonic() - started})
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            raise SystemExit(f"M639 {arm} hit time cap; both arms' seed block retired")
    manifest.setdefault("elapsed_seconds_by_arm", {})[arm] = time.monotonic() - started
    if code:
        manifest.update(status="INCOMPLETE", failed_arm=arm,
                        failure=f"panel exit {code}; complete seed block retired")
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"M639 {arm} failed ({code}); preserve artifacts and retire complete block")
    if not panel.is_file() or not turns.is_file():
        manifest.update(status="INCOMPLETE", failed_arm=arm,
                        failure="panel omitted outputs; complete seed block retired")
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"M639 {arm} omitted outputs; retire complete block")
    parsed = json.loads(panel.read_text(encoding="utf-8"))
    if parsed.get("games") != 20 or parsed.get("truncated_games") != 0:
        manifest.update(status="INCOMPLETE", failed_arm=arm,
                        failure="game count or terminal completion mismatch; complete block retired")
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"M639 {arm} incomplete game panel; retire complete block")
    manifest["arms"][arm] = {
        "panel": {"path": str(panel.relative_to(ROOT)), "sha256": sha(panel), "bytes": panel.stat().st_size},
        "turns": {"path": str(turns.relative_to(ROOT)), "sha256": sha(turns), "bytes": turns.stat().st_size},
        "log": {"path": str(log.relative_to(ROOT)), "sha256": sha(log), "bytes": log.stat().st_size},
        "games": 20, "truncated_games": 0,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python: {sys.executable}; expected {PYTHON}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    verify_freeze(frozen)
    if MANIFEST.exists():
        raise SystemExit("refusing to overwrite M639 collection manifest")
    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
        "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_EXE": str(BOT),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "1200", "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_MASTER_SEED": frozen["master_seed"], "MACONDO_ONNXRUNTIME_LIB": str(ONNX),
    })
    manifest = {"experiment_id": "M-639", "status": "RUNNING", "seed_range": [20270963, 20270982],
                "freeze_sha256": sha(FREEZE), "arms": {}}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    run_arm("control", frozen["control"], env, manifest)
    run_arm("treatment", frozen["treatment"], env, manifest)
    manifest["status"] = "COMPLETE"
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "COMPLETE", "elapsed_seconds_by_arm": manifest["elapsed_seconds_by_arm"],
                      "arms": list(manifest["arms"])}, indent=2))


if __name__ == "__main__":
    main()
