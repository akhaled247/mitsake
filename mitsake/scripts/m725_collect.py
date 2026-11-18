"""One-shot M725 fresh Macondo collection; requires frozen implementation and reservation."""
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
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PYTHON = ENGINE / ".venv" / "Scripts" / "python.exe"
PANEL = ENGINE / "scripts" / "ex043_macondo_panel.py"
MACONDO = ROOT / ".tools" / "macondo-v0.13.9"
BOT = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
ONNX = ROOT / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
FREEZE = EXP / "M-725_implementation_freeze.json"
RESERVATION = EXP / "M-725_seed_reservation.json"
WALL_CAP = 7200
PROFILES = (("macondo-hasty", 20296718), ("macondo-simming", 20296738))
PANEL_ARGS = ("--games", "20", "--search-trials", "8", "--search-candidates", "12",
              "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "1200",
              "--search-candidate-pool", "equity_score_union", "--search-reply-eval", "max_score",
              "--search-rollout-utility", "legacy", "--search-warmup-native")
REQUIRED_EXPORTS = ("last_depth2_root_movegen_ms", "last_depth2_cvar_diagnostics")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_frozen(path: Path, status: str, hash_key: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    recorded = body.pop(hash_key, None)
    if doc.get("status") != status or recorded != canonical_sha(body):
        raise RuntimeError(f"M725 {path.name} checksum/status invalid")
    return doc


def stop_tree(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill(); proc.wait()


def normalize_public_turns(source: Path, target: Path, profile: str) -> None:
    if target.exists():
        raise FileExistsError(f"M725 normalized turn stream already exists: {target}")
    with source.open("r", encoding="utf-8") as inp, target.open("x", encoding="utf-8") as out:
        for line_number, line in enumerate(inp, 1):
            row = json.loads(line)
            actor = row.get("agent_id")
            if actor == profile:
                row["agent_id"] = "macondo-simming"
            elif actor != "search":
                raise RuntimeError(f"M725 unexpected actor at turn row {line_number}: {actor}")
            out.write(json.dumps(row, separators=(",", ":")) + "\n")


def main() -> None:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong interpreter {sys.executable}")
    if any(not path.exists() for path in (MACONDO, BOT, ONNX, PANEL)):
        raise SystemExit("M725 pinned Macondo runtime dependency is missing")
    freeze = verify_frozen(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    reservation = verify_frozen(RESERVATION, "RESERVED_PRE_COLLECTION", "reservation_sha256")
    if reservation.get("implementation_freeze_sha256") != sha(FREEZE):
        raise SystemExit("M725 reservation does not link to the frozen implementation")
    if reservation.get("seed_ranges") != {p: [b, b + 19] for p, b in PROFILES}:
        raise SystemExit("M725 reservation seed frames differ from preregistration")
    for entry in freeze["frozen_files"]:
        path = ROOT / entry["path"]
        if not path.is_file() or path.stat().st_size != entry["bytes"] or sha(path) != entry["sha256"]:
            raise SystemExit(f"M725 frozen source changed: {entry['path']}")
    for entry in freeze["binary_files"]:
        path = ROOT / entry["path"]
        if not path.is_file() or sha(path) != entry["sha256"]:
            raise SystemExit(f"M725 pinned binary changed: {entry['path']}")
    import scrabble_native
    if any(not hasattr(scrabble_native, name) for name in REQUIRED_EXPORTS):
        raise SystemExit("M725 native extension API is incomplete")
    if freeze.get("native_extension_sha256") != sha(Path(scrabble_native.__file__)):
        raise SystemExit("M725 native extension differs from the frozen build")

    manifest_path = EXP / "M-725_collection_manifest.json"
    if manifest_path.exists():
        raise FileExistsError("M725 collection already started")
    targets = []
    for profile, base in PROFILES:
        stem = f"M-725_{profile}_{base}_20games"
        targets.extend([EXP / "bench-external" / f"{stem}.{ext}" for ext in ("json", "log")])
        targets.append(EXP / "bench-external" / f"{stem}_turns.jsonl")
        targets.append(EXP / "bench-external" / f"{stem}_normalized_turns.jsonl")
    if any(path.exists() for path in targets):
        raise FileExistsError("refusing to overwrite M725 panel outputs")

    env = os.environ.copy()
    env.update({"SCRABBLE_ENGINE": "rust", "EX043_OPPONENT_VERSION": "v0.13.9+NWL23.kwg+cgp-bot",
                "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_CGP_BOT_EXE": str(BOT),
                "MACONDO_CGP_BOT_TIMEOUT_SIM": "12", "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_BOT_MASTER_SEED": "db4631ec4107cabeb55b5869592f9445dc65858ef3184f1b77919cd86a8eebfe",
                "MACONDO_ONNXRUNTIME_LIB": str(ONNX)})
    manifest = {"experiment": "M725", "status": "RUNNING", "profiles": [],
                "wall_cap_seconds": WALL_CAP, "implementation_freeze_sha256": sha(FREEZE),
                "seat_schedule": "EX043 alternates SearchAgent seat across 20 games/profile",
                "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot", "lexicon": "NWL23"}
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    started = time.monotonic()
    try:
        for profile, base in PROFILES:
            stem = f"M-725_{profile}_{base}_20games"
            panel = EXP / "bench-external" / f"{stem}.json"
            turns = EXP / "bench-external" / f"{stem}_turns.jsonl"
            log = EXP / "bench-external" / f"{stem}.log"
            command = [str(PYTHON), str(PANEL), "--base-seed", str(base),
                       "--json-out", str(panel), "--turn-jsonl-out", str(turns),
                       "--include-macondo-rack-in-turns", "--macondo-dir", str(MACONDO),
                       "--macondo-opponent", profile, "--experiment-id", "M-725", *PANEL_ARGS]
            row = {"profile": profile, "seed_range": [base, base + 19], "status": "RUNNING",
                   "command": command}
            manifest["profiles"].append(row)
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            with log.open("wb") as output:
                options = {"cwd": ENGINE, "env": env, "stdout": output, "stderr": subprocess.STDOUT}
                if os.name == "nt":
                    options["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
                else:
                    options["start_new_session"] = True
                proc = subprocess.Popen(command, **options)
                try:
                    code = proc.wait(timeout=max(0, WALL_CAP - (time.monotonic() - started)))
                except subprocess.TimeoutExpired:
                    stop_tree(proc); code = 124
            if code:
                row.update(status="INCOMPLETE", exit_code=code)
                manifest.update(status="INCOMPLETE", failure=profile, elapsed_seconds=time.monotonic() - started)
                manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                raise SystemExit(f"M725 collection stopped at {profile}, exit {code}")
            for key, path in (("panel", panel), ("turns", turns), ("log", log)):
                if not path.is_file():
                    raise RuntimeError(f"M725 missing {key} output: {path}")
                row[key] = {"path": str(path.relative_to(ROOT)), "sha256": sha(path),
                            "bytes": path.stat().st_size}
            normalized = EXP / "bench-external" / f"{stem}_normalized_turns.jsonl"
            normalize_public_turns(turns, normalized, profile)
            row["normalized_turns"] = {"path": str(normalized.relative_to(ROOT)),
                                       "sha256": sha(normalized), "bytes": normalized.stat().st_size}
            row["status"] = "COMPLETE"
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    except BaseException as error:
        if manifest.get("status") == "RUNNING":
            manifest.update(status="INCOMPLETE", failure=repr(error), elapsed_seconds=time.monotonic() - started)
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise
    manifest.update(status="COMPLETE", elapsed_seconds=time.monotonic() - started,
                    python_executable=str(PYTHON.resolve()), macondo_path=str(MACONDO),
                    macondo_sha256=sha(MACONDO / "macondo.exe"),
                    cgp_bot_sha256=sha(BOT), onnx_sha256=sha(ONNX))
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
