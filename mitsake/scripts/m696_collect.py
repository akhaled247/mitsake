"""One-shot fresh Macondo action-trace collection for M696."""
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
EXPECTED_PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
PANEL = ENGINE / "scripts" / "ex043_macondo_panel.py"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
FREEZE = EXP / "M-696_implementation_freeze.json"
MANIFEST = EXP / "M-696_collection_manifest.json"
PANEL_ARGS = (
    "--games", "20", "--search-trials", "8", "--search-candidates", "12",
    "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
    "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
    "--search-rollout-utility", "legacy", "--search-warmup-native",
)
PROFILE_MAP = (
    ("macondo-hasty", 20296418),
    ("macondo-simming", 20296438),
)
REQUIRED_EXPORTS = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")
WALL_CAP_SECONDS = 3600


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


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


def check_frozen_runtime() -> str:
    if Path(sys.executable).resolve() != EXPECTED_PYTHON.resolve():
        raise SystemExit(f"wrong interpreter: {sys.executable}")
    import scrabble_native

    missing = [name for name in REQUIRED_EXPORTS if not hasattr(scrabble_native, name)]
    spec = importlib.util.find_spec("scrabble_native.scrabble_native")
    extension = str(Path(spec.origin).resolve()) if spec and spec.origin else None
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if missing or frozen.get("native_extension") != extension:
        raise SystemExit(f"native runtime mismatch; missing={missing}, extension={extension}")
    if frozen.get("status") != "FROZEN_PRE_COLLECTION":
        raise SystemExit("M696 source freeze is not active")
    expected_profiles = {name: [base, base + 19] for name, base in PROFILE_MAP}
    if (frozen.get("profiles") != expected_profiles
            or frozen.get("games_per_profile") != 20
            or frozen.get("wall_cap_seconds") != WALL_CAP_SECONDS):
        raise SystemExit("M696 seed/profile/runtime freeze mismatch")
    for item in frozen["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        if digest(path) != item["sha256"]:
            raise SystemExit(f"frozen file changed: {path}")
    for item in frozen["binary_hashes"].values():
        path = ROOT / item["path"]
        if digest(path) != item["sha256"]:
            raise SystemExit(f"pinned binary/input changed: {path}")
    return extension


def main() -> int:
    if not FREEZE.is_file() or MANIFEST.exists():
        raise SystemExit("M696 freeze missing or collection already started")
    extension = check_frozen_runtime()
    outputs = []
    for opponent, base in PROFILE_MAP:
        stem = f"M-696_{opponent}_{base}_20games"
        outputs.extend((EXP / "bench-external" / f"{stem}.json",
                        EXP / "bench-external" / f"{stem}_turns.jsonl",
                        EXP / "bench-external" / f"{stem}.log"))
    if any(path.exists() for path in outputs):
        raise SystemExit("refusing to overwrite an M696 output")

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
    manifest = {
        "experiment_id": "M-696", "status": "RUNNING", "profiles": [],
        "wall_cap_seconds": WALL_CAP_SECONDS, "native_extension": extension,
        "seat_schedule": "ex043 alternates Mitsake seat by game_index; one unique seed per game",
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for opponent, base in PROFILE_MAP:
        if time.monotonic() - started >= WALL_CAP_SECONDS:
            manifest.update(status="INCOMPLETE", failure="total wall cap reached before profile")
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            return 2
        stem = f"M-696_{opponent}_{base}_20games"
        panel_out = EXP / "bench-external" / f"{stem}.json"
        turns_out = EXP / "bench-external" / f"{stem}_turns.jsonl"
        log_out = EXP / "bench-external" / f"{stem}.log"
        command = [
            str(EXPECTED_PYTHON), str(PANEL), "--base-seed", str(base),
            "--json-out", str(panel_out), "--turn-jsonl-out", str(turns_out),
            "--include-macondo-rack-in-turns", "--macondo-dir", str(MACONDO),
            "--macondo-opponent", opponent, "--experiment-id", "M-696",
            *PANEL_ARGS,
        ]
        profile = {"opponent": opponent, "seed_range": [base, base + 19], "status": "RUNNING"}
        manifest["profiles"].append(profile)
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        with log_out.open("wb") as log_stream:
            kwargs = {"cwd": ENGINE, "env": env, "stdout": log_stream,
                      "stderr": subprocess.STDOUT}
            if os.name == "nt":
                kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
            else:
                kwargs["start_new_session"] = True
            process = subprocess.Popen(command, **kwargs)
            remaining = max(0.0, WALL_CAP_SECONDS - (time.monotonic() - started))
            try:
                code = process.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                stop_tree(process)
                profile.update(status="INCOMPLETE", failure="total wall cap exceeded")
                manifest.update(status="INCOMPLETE", failure="panel process tree stopped at wall cap",
                                elapsed_seconds=time.monotonic() - started)
                MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                return 3
        if code:
            profile.update(status="INCOMPLETE", failure=f"panel exit={code}")
            manifest.update(status="INCOMPLETE", failure=f"{opponent} panel failed",
                            elapsed_seconds=time.monotonic() - started)
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            return 4
        for label, path in (("panel", panel_out), ("turns", turns_out), ("log", log_out)):
            if not path.is_file():
                profile.update(status="INCOMPLETE", failure=f"missing {label}")
                manifest.update(status="INCOMPLETE", failure=f"missing {opponent} {label}")
                MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                return 5
            profile[label] = {"path": str(path.relative_to(ROOT)), "sha256": digest(path),
                              "bytes": path.stat().st_size}
        profile.update(status="COMPLETE", games=20)
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    manifest.update(status="COMPLETE", elapsed_seconds=time.monotonic() - started,
                    python_executable=str(Path(sys.executable).resolve()),
                    opponent_version="v0.13.9+NWL23.kwg+cgp-bot")
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
