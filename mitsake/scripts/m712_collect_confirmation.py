"""Collect M712's conditional confirmation with output isolation and tree cleanup."""
from __future__ import annotations

import hashlib
import importlib.util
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
PANEL = ENGINE / "scripts" / "ex043_macondo_panel.py"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
SEED = 20296618
GAMES = 10
DEADLINE_SECONDS = 14400
FREEZE = EXP / "M-712_confirmation_freeze.json"
MANIFEST = EXP / "M-712_confirmation_collection_manifest.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stop_process_tree(process: subprocess.Popen) -> None:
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


def run_arm(label: str, objective: str, deadline: float, env: dict[str, str]) -> dict:
    name = "spread" if label == "A_spread" else "margin_cvar25"
    stem = f"M-712_confirmation_{name}_{SEED}_{GAMES}games"
    panel = EXP / "bench-external" / f"{stem}.json"
    turns = EXP / "bench-external" / f"{stem}_turns.jsonl"
    log = EXP / "bench-external" / f"{stem}.log"
    if any(path.exists() for path in (panel, turns, log)):
        raise RuntimeError(f"refusing to overwrite existing artifacts for {label}")
    command = [
        sys.executable, str(PANEL), "--base-seed", str(SEED), "--games", str(GAMES),
        "--json-out", str(panel), "--turn-jsonl-out", str(turns),
        "--macondo-dir", str(MACONDO), "--macondo-opponent", "macondo-simming",
        "--experiment-id", "M-712", "--search-trials", "64", "--search-candidates", "12",
        "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
        "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
        "--search-rollout-utility", "legacy", "--search-depth2-objective", objective,
        "--search-warmup-native",
    ]
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("M712 four-hour combined deadline exhausted before arm launch")
    print(json.dumps({"event": "arm_started", "arm": label}), flush=True)
    with log.open("wb") as stream:
        kwargs = {"cwd": ENGINE, "env": env, "stdout": stream, "stderr": subprocess.STDOUT}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        process = subprocess.Popen(command, **kwargs)
        try:
            code = process.wait(timeout=remaining)
        except subprocess.TimeoutExpired:
            stop_process_tree(process)
            raise TimeoutError(f"M712 four-hour deadline expired during {label}; process tree stopped")
    if code:
        raise RuntimeError(f"{label} panel returned {code}; preserve outputs and stop")
    return {
        "arm": label, "objective": objective,
        "panel": str(panel.relative_to(ROOT)), "panel_sha256": digest(panel),
        "turns": str(turns.relative_to(ROOT)), "turns_sha256": digest(turns),
        "log": str(log.relative_to(ROOT)), "log_sha256": digest(log),
    }


def main() -> None:
    if not FREEZE.is_file() or MANIFEST.exists():
        raise SystemExit("required confirmation freeze missing or manifest already exists")
    expected_python = (ENGINE / ".venv" / "Scripts" / "python.exe").resolve()
    if Path(sys.executable).resolve() != expected_python:
        raise SystemExit(f"M712 must run under the frozen repository venv: {expected_python}")
    import scrabble_native
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    if spec is None or not spec.origin:
        raise SystemExit("the compiled scrabble_native extension is not importable from the M712 venv")

    required_exports = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")
    missing_exports = [name for name in required_exports if not hasattr(scrabble_native, name)]
    if missing_exports:
        raise SystemExit(f"M712 native preflight failed; missing exports: {missing_exports}")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("status") != "FROZEN_PRE_COLLECTION" or frozen.get("stage") != "confirmation":
        if frozen.get("status") != "FROZEN_PRE_COLLECTION" or frozen.get("stage") != "fresh_confirmation":
            raise SystemExit("M712 confirmation freeze is invalid")
    if frozen.get("macondo_helper_timeout_seconds") != 12:
        raise SystemExit("M712 confirmation requires the frozen 12-second helper context")
    if frozen.get("python_executable") != str(expected_python):
        raise SystemExit("M712 frozen executable does not match the active interpreter")
    if frozen.get("loaded_extension") != str(Path(spec.origin).resolve()):
        raise SystemExit("M712 loaded native extension differs from the frozen extension")
    mismatches = [item["path"] for item in frozen["frozen_files"]
                  if digest(Path(item["path"]) if Path(item["path"]).is_absolute()
                            else ROOT / item["path"]) != item["sha256"]]
    if mismatches:
        raise SystemExit(f"frozen input mismatch: {mismatches}")
    extension_records = [item for item in frozen["frozen_files"]
                         if item.get("kind") == "loaded_venv_release_extension"]
    if len(extension_records) != 1 or digest(Path(extension_records[0]["path"])) != extension_records[0]["sha256"]:
        raise SystemExit("M712 loaded native-extension hash check failed")
    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_CGP_BOT_EXE": str(BOT),
        "MACONDO_CGP_BOT_TIMEOUT_SIM": "12",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
        "MACONDO_ONNXRUNTIME_LIB": str(ONNX),
    })
    started = time.monotonic()
    deadline = started + DEADLINE_SECONDS
    manifest = {"experiment_id": "M-712", "stage": "confirmation", "status": "RUNNING", "arms": []}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    try:
        manifest["arms"].append(run_arm("A_spread", "spread", deadline, env))
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        manifest["arms"].append(run_arm("B_margin_cvar25", "margin_cvar25", deadline, env))
        manifest["status"] = "COMPLETE"
    except BaseException as exc:
        manifest.update(status="INCOMPLETE", failure=repr(exc), elapsed_seconds=time.monotonic()-started)
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise
    manifest["elapsed_seconds"] = time.monotonic() - started
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-712", "status": "COMPLETE",
                      "elapsed_seconds": manifest["elapsed_seconds"], "arms": len(manifest["arms"])}), flush=True)


if __name__ == "__main__":
    main()
