"""Collect M632's fresh labeled Macondo action-choice development cohort."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import signal
import subprocess
import time
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
EXPECTED_PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
PANEL = ENGINE / "scripts" / "ex043_macondo_panel.py"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
FREEZE = EXP / "M-632_development_freeze.json"
MANIFEST = EXP / "M-632_development_collection_manifest.json"
PANEL_OUT = EXP / "bench-external" / "M-632_development_20270803_40games.json"
TURNS_OUT = EXP / "bench-external" / "M-632_development_20270803_40games_turns.jsonl"
LOG_OUT = EXP / "bench-external" / "M-632_development_20270803_40games.log"
REQUIRED_EXPORTS = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")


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


def main() -> None:
    if Path(sys.executable).resolve() != EXPECTED_PYTHON.resolve():
        raise SystemExit(f"wrong interpreter: {sys.executable}; expected {EXPECTED_PYTHON}")
    import scrabble_native

    missing_exports = [name for name in REQUIRED_EXPORTS if not hasattr(scrabble_native, name)]
    if missing_exports:
        raise SystemExit(f"native extension is missing required exports: {missing_exports}")
    if not FREEZE.is_file() or MANIFEST.exists():
        raise SystemExit("required M632 development freeze missing or collection already started")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    extension_spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    imported_extension = str(Path(extension_spec.origin).resolve()) if extension_spec and extension_spec.origin else None
    if (frozen.get("status") != "FROZEN_PRE_COLLECTION"
            or Path(frozen.get("python_executable", "")).resolve() != Path(sys.executable).resolve()
            or frozen.get("native_extension") != imported_extension
            or frozen.get("required_native_exports") != list(REQUIRED_EXPORTS)):
        raise SystemExit("M632 interpreter/native API freeze mismatch")
    mismatches = [item["path"] for item in frozen["frozen_files"]
                  if digest(Path(item["path"]) if Path(item["path"]).is_absolute()
                            else ROOT / item["path"]) != item["sha256"]]
    if mismatches:
        raise SystemExit(f"frozen input mismatch: {mismatches}")
    if any(path.exists() for path in (PANEL_OUT, TURNS_OUT, LOG_OUT)):
        raise SystemExit("refusing to overwrite existing M632 development outputs")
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
        str(EXPECTED_PYTHON), str(PANEL), "--base-seed", "20270803", "--games", "40",
        "--json-out", str(PANEL_OUT), "--turn-jsonl-out", str(TURNS_OUT),
        "--include-macondo-rack-in-turns", "--macondo-dir", str(MACONDO),
        "--macondo-opponent", "macondo-simming", "--experiment-id", "M-632",
        "--search-trials", "8", "--search-candidates", "12", "--search-rollout-depth", "2",
        "--search-rollout-depth-ms-cap", "1200", "--search-candidate-pool", "equity_score_union",
        "--search-reply-eval", "max_score", "--search-rollout-utility", "legacy", "--search-warmup-native",
    ]
    manifest = {"experiment_id": "M-632", "stage": "development", "status": "RUNNING", "arms": []}
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    started = time.monotonic()
    with LOG_OUT.open("wb") as stream:
        kwargs = {"cwd": ENGINE, "env": env, "stdout": stream, "stderr": subprocess.STDOUT}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        process = subprocess.Popen(command, **kwargs)
        try:
            code = process.wait(timeout=7200)
        except subprocess.TimeoutExpired:
            stop_process_tree(process)
            manifest.update(status="INCOMPLETE", failure="development deadline exceeded",
                            elapsed_seconds=time.monotonic() - started)
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            raise SystemExit("M632 development deadline exceeded; process tree stopped; block retired")
    manifest["elapsed_seconds"] = time.monotonic() - started
    if code:
        manifest.update(status="INCOMPLETE", failure=f"panel exit code {code}")
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"M632 panel failed ({code}); preserve outputs and retire block")
    for label, path in (("panel", PANEL_OUT), ("turns", TURNS_OUT), ("log", LOG_OUT)):
        if not path.is_file():
            manifest.update(status="INCOMPLETE", failure=f"missing {label} output")
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            raise SystemExit(f"M632 successful process omitted {label} output; retire block")
        manifest[label] = {"path": str(path.relative_to(ROOT)), "sha256": digest(path),
                           "bytes": path.stat().st_size}
    manifest.update(status="COMPLETE", games=40, seed_range=[20270803, 20270842],
                    python_executable=str(Path(sys.executable).resolve()),
                    native_extension=imported_extension)
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-632", "status": "COMPLETE",
                      "elapsed_seconds": manifest["elapsed_seconds"], "games": 40,
                      "panel_sha256": manifest["panel"]["sha256"],
                      "turns_sha256": manifest["turns"]["sha256"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
