"""Collect the fresh, label-logged M635 NWL23 Macondo cohort."""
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
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PYTHON = ENGINE / ".venv/Scripts/python.exe"
PANEL = ENGINE / "scripts/ex043_macondo_panel.py"
MACONDO = ROOT / ".tools/macondo-v0.13.9"
BOT = ROOT / ".tools/macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools/onnxruntime-v1.29.1/onnxruntime-win-x64-1.29.1/lib/onnxruntime.dll"
FREEZE = EXP / "M-635_implementation_freeze.json"
MANIFEST = EXP / "M-635_collection_manifest.json"
PANEL_OUT = EXP / "bench-external/M-635_macondo_simming_20270883_40games.json"
TURNS_OUT = EXP / "bench-external/M-635_macondo_simming_20270883_40games_turns.jsonl"
LOG_OUT = EXP / "bench-external/M-635_macondo_simming_20270883_40games.log"


def digest(path: Path) -> str:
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


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong Python: {sys.executable}; expected {PYTHON}")
    import scrabble_native
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if (spec is None or not spec.origin or Path(spec.origin).resolve() != Path(frozen["native_extension"]).resolve()
            or any(not hasattr(scrabble_native, name) for name in frozen["required_native_exports"])):
        raise SystemExit("M635 runtime does not match the frozen interpreter/native extension")
    for item in frozen["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if digest(path) != item["sha256"] or path.stat().st_size != item["bytes"]:
            raise SystemExit(f"frozen input mismatch: {item['path']}")
    if MANIFEST.exists() or any(path.exists() for path in (PANEL_OUT, TURNS_OUT, LOG_OUT)):
        raise SystemExit("refusing to overwrite M635 collection artifacts")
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
    command = [
        str(PYTHON), str(PANEL), "--base-seed", "20270883", "--games", "40",
        "--json-out", str(PANEL_OUT), "--turn-jsonl-out", str(TURNS_OUT),
        "--include-macondo-rack-in-turns", "--macondo-dir", str(MACONDO),
        "--macondo-opponent", "macondo-simming", "--experiment-id", "M-635",
        "--search-trials", "8", "--search-candidates", "12", "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "1200", "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy", "--search-warmup-native",
    ]
    manifest = {"experiment_id": "M-635", "status": "RUNNING", "seed_range": [20270883, 20270922]}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    started = time.monotonic()
    with LOG_OUT.open("wb") as log:
        kwargs = {"cwd": ENGINE, "env": env, "stdout": log, "stderr": subprocess.STDOUT}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        process = subprocess.Popen(command, **kwargs)
        try:
            code = process.wait(timeout=7200)
        except subprocess.TimeoutExpired:
            stop_tree(process)
            manifest.update(status="INCOMPLETE", failure="7200-second cap", elapsed_seconds=time.monotonic()-started)
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            raise SystemExit("M635 time cap; process tree stopped; all seeds retired")
    manifest["elapsed_seconds"] = time.monotonic() - started
    if code:
        manifest.update(status="INCOMPLETE", failure=f"panel exit {code}")
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"M635 panel failed ({code}); preserve artifacts and retire seeds")
    for label, path in (("panel", PANEL_OUT), ("turns", TURNS_OUT), ("log", LOG_OUT)):
        if not path.is_file():
            manifest.update(status="INCOMPLETE", failure=f"missing {label} output")
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            raise SystemExit(f"M635 successful process omitted {label}; retire seeds")
        manifest[label] = {"path": str(path.relative_to(ROOT)), "sha256": digest(path), "bytes": path.stat().st_size}
    manifest.update(status="COMPLETE", games=40, python=str(Path(sys.executable).resolve()),
                    native_extension=str(Path(spec.origin).resolve()))
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-635", "status": "COMPLETE",
                      "elapsed_seconds": manifest["elapsed_seconds"],
                      "panel_sha256": manifest["panel"]["sha256"],
                      "turns_sha256": manifest["turns"]["sha256"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
