"""Frozen one-shot M728 four-arm Macondo collection."""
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
LEXICON = MACONDO / "data" / "lexica" / "gaddag" / "NWL23.kwg"
FREEZE = EXP / "M-728_implementation_freeze.json"
RESERVATION = EXP / "M-728_seed_reservation.json"
MANIFEST = EXP / "M-728_collection_manifest.json"
WALL_CAP = 7200
PROFILES = (("macondo-hasty", 20296758), ("macondo-simming", 20296788))
ARMS = (
    ("max-score", "max_score", 10.0),
    ("shared-t4", "equity_softmax_stream", 4.0),
    ("hasty-t2", "equity_softmax_hasty_stream", 10.0),
    ("simming-t6", "equity_softmax_simming_stream", 10.0),
)
COMMON = (
    "--games", "30", "--search-trials", "8", "--search-candidates", "12",
    "--search-rollout-depth", "2", "--search-rollout-depth-ms-cap", "6000",
    "--search-candidate-pool", "equity_score_union", "--search-rollout-utility", "legacy",
    "--search-warmup-native",
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict, field: str) -> str:
    body = dict(value)
    recorded = body.pop(field, None)
    expected = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if recorded != expected:
        raise RuntimeError(f"invalid checksum in {field}")
    return recorded


def verify_doc(path: Path, status: str, hash_key: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if doc.get("status") != status:
        raise RuntimeError(f"unexpected {path.name} status")
    canonical_sha(doc, hash_key)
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
        proc.kill()
        proc.wait()


def main() -> int:
    if Path(sys.executable).resolve() != PYTHON.resolve():
        raise SystemExit(f"wrong interpreter {sys.executable}")
    for path in (FREEZE, RESERVATION, PANEL, MACONDO / "macondo.exe", BOT, ONNX, LEXICON):
        if not path.exists():
            raise SystemExit(f"missing frozen dependency: {path}")
    freeze = verify_doc(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    reservation = verify_doc(RESERVATION, "RESERVED_PRE_COLLECTION", "reservation_sha256")
    if reservation.get("implementation_freeze_sha256") != sha(FREEZE):
        raise SystemExit("reservation is not linked to the implementation freeze")
    if not freeze.get("tier2_runtime_sha256"):
        raise SystemExit("freeze lacks the passed Tier2 runtime artifact")
    if reservation.get("seed_ranges") != {
        profile: [base, base + 29] for profile, base in PROFILES
    }:
        raise SystemExit("seed reservation differs from preregistration")
    for entry in freeze["frozen_files"]:
        path = ROOT / entry["path"]
        if not path.is_file() or path.stat().st_size != entry["bytes"] or sha(path) != entry["sha256"]:
            raise SystemExit(f"frozen source changed: {entry['path']}")
    for entry in freeze["binary_files"]:
        path = ROOT / entry["path"]
        if not path.is_file() or sha(path) != entry["sha256"]:
            raise SystemExit(f"frozen binary changed: {entry['path']}")
    if MANIFEST.exists():
        raise FileExistsError("M728 collection was already launched")
    targets = []
    for profile, base in PROFILES:
        for arm_name, _reply, _tau in ARMS:
            stem = f"M-728_{profile}_{arm_name}_{base}_30games"
            targets.extend(EXP / "bench-external" / f"{stem}.{ext}" for ext in ("json", "log"))
    if any(path.exists() for path in targets):
        raise FileExistsError("M728 panel output already exists")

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
    manifest = {
        "experiment": "M728", "status": "RUNNING", "arms": [],
        "wall_cap_seconds": WALL_CAP, "implementation_freeze_sha256": sha(FREEZE),
        "seed_reservation_sha256": sha(RESERVATION),
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot", "lexicon": "NWL23",
        "schedule": "profile blocks; same 30 seeds across four arms; EX043 alternates search seat by game index",
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    started = time.monotonic()
    try:
        for profile, base in PROFILES:
            for arm_name, reply_eval, reply_tau in ARMS:
                if time.monotonic() - started >= WALL_CAP:
                    raise TimeoutError("M728 total wall cap reached before next arm")
                stem = f"M-728_{profile}_{arm_name}_{base}_30games"
                panel = EXP / "bench-external" / f"{stem}.json"
                log = EXP / "bench-external" / f"{stem}.log"
                command = [
                    str(PYTHON), str(PANEL), "--base-seed", str(base),
                    "--json-out", str(panel), "--experiment-id", "M728",
                    "--macondo-dir", str(MACONDO), "--macondo-opponent", profile,
                    "--search-reply-eval", reply_eval, "--search-depth2-reply-tau", str(reply_tau),
                    *COMMON,
                ]
                row = {
                    "profile": profile, "arm": arm_name,
                    "seed_range": [base, base + 29], "status": "RUNNING", "command": command,
                }
                manifest["arms"].append(row)
                MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                with log.open("xb") as output:
                    proc = subprocess.Popen(
                        command, cwd=ENGINE, env=env, stdout=output,
                        stderr=subprocess.STDOUT,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
                        start_new_session=os.name != "nt",
                    )
                    timeout = max(0.0, WALL_CAP - (time.monotonic() - started))
                    try:
                        code = proc.wait(timeout=timeout)
                    except subprocess.TimeoutExpired:
                        stop_tree(proc)
                        code = 124
                if code != 0 or not panel.is_file():
                    row.update(status="INCOMPLETE", exit_code=code)
                    manifest.update(status="INCOMPLETE", failed_arm=arm_name,
                                    elapsed_seconds=time.monotonic() - started)
                    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                    raise RuntimeError(f"M728 panel failed: {profile}/{arm_name}, exit={code}")
                row.update(status="COMPLETE", panel_sha256=sha(panel), log_sha256=sha(log))
                MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        manifest.update(status="COMPLETE", elapsed_seconds=time.monotonic() - started)
        MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    except BaseException as error:
        if manifest.get("status") == "RUNNING":
            manifest.update(status="INCOMPLETE", failure=repr(error),
                            elapsed_seconds=time.monotonic() - started)
            MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        raise
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
