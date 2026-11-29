"""Integrity-first serial M788 screen; no interim strength aggregation."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = tuple(range(20297451, 20297456))
DATA = EXP / "M-788_data"
PROGRESS = EXP / "M-788_collection_progress.jsonl"
RUNNER = ROOT / "scripts" / "m788_run_cluster.py"
FREEZE = EXP / "M-788_source_freeze.json"
RESERVATION = EXP / "M-788_seed_reservation.json"
STARTUP = EXP / "M-788_startup_logs"
TOTAL_LIMIT_SECONDS = 8 * 60 * 60
CLUSTER_LIMIT_SECONDS = 3700


def append(row: dict) -> None:
    with PROGRESS.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")


def verify_freeze() -> None:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in frozen["source_hashes"].items():
        actual = hashlib.sha256((REPO / relative).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(f"frozen source mismatch: {relative}")
    reservation = json.loads(RESERVATION.read_text(encoding="utf-8"))
    if (reservation.get("status") != "RESERVED_NOT_INVOKED"
            or tuple(reservation.get("cluster_seeds", [])) != SEEDS):
        raise SystemExit("M788 seed reservation mismatch")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.parse_args()
    verify_freeze()
    if any(path.exists() for path in (PROGRESS, DATA, STARTUP)):
        raise SystemExit("refusing to overwrite M788 collection artifacts")
    STARTUP.mkdir(parents=True, exist_ok=False)
    preflight_cmd = [
        sys.executable, str(RUNNER), "--preflight", "--seed", str(SEEDS[0]),
        "--artifact-dir", str(DATA),
    ]
    env = os.environ.copy()
    env.update({
        "SCRABBLE_ENGINE": "rust",
        "MACONDO_CGP_BOT_EXE": str(REPO / ".tools" / "macondo-cgp-bot-v0.13.9.exe"),
        "MACONDO_BOT_SIM_THREADS": "1",
    })
    preflight = subprocess.run(
        preflight_cmd, cwd=ROOT, env=env, text=True, capture_output=True, timeout=90,
    )
    (STARTUP / "preflight.stdout.log").write_text(preflight.stdout, encoding="utf-8")
    (STARTUP / "preflight.stderr.log").write_text(preflight.stderr, encoding="utf-8")
    try:
        record = json.loads(preflight.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        record = {}
    preflight_ok = (
        preflight.returncode == 0 and record.get("experiment_id") == "M-788"
        and record.get("preflight_pass") is True and record.get("seed_consumed") is False
        and record.get("game_invocations") == 0
    )
    (STARTUP / "preflight_result.json").write_text(
        json.dumps({
            "argv": preflight_cmd, "cwd": str(ROOT), "returncode": preflight.returncode,
            "stdout_sha256": hashlib.sha256(preflight.stdout.encode()).hexdigest(),
            "stderr_sha256": hashlib.sha256(preflight.stderr.encode()).hexdigest(),
            "record": record, "pass": preflight_ok,
        }, indent=2) + "\n", encoding="utf-8",
    )
    if not preflight_ok:
        raise SystemExit(f"M788 preflight failed; see {STARTUP}")

    DATA.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    append({"experiment_id": "M-788", "event": "COLLECTION_STARTED",
            "planned_clusters": len(SEEDS), "integrity_only": True})
    invoked: list[int] = []
    valid = 0
    for index, seed in enumerate(SEEDS):
        elapsed = time.perf_counter() - started
        if elapsed + CLUSTER_LIMIT_SECONDS > TOTAL_LIMIT_SECONDS:
            append({"experiment_id": "M-788", "event": "STOP_TOTAL_WALL_BOUND",
                    "elapsed_seconds": elapsed, "valid_clusters": valid,
                    "invoked_seeds": invoked, "uninvoked_seeds": list(SEEDS[index:]),
                    "integrity_only": True})
            break
        began = time.perf_counter()
        proc = subprocess.Popen(
            [sys.executable, str(RUNNER), "--seed", str(seed), "--artifact-dir", str(DATA)],
            cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        try:
            stdout, stderr = proc.communicate(timeout=CLUSTER_LIMIT_SECONDS)
            returncode = proc.returncode
        except subprocess.TimeoutExpired:
            try:
                root = psutil.Process(proc.pid)
                for child in root.children(recursive=True):
                    child.kill()
            except psutil.Error:
                pass
            proc.kill()
            stdout, stderr = proc.communicate()
            returncode = proc.returncode
        (STARTUP / f"{seed}.runner_stdout.log").write_text(stdout, encoding="utf-8")
        (STARTUP / f"{seed}.runner_stderr.log").write_text(stderr, encoding="utf-8")
        invoked.append(seed)
        record_path = DATA / str(seed) / "process_record.json"
        cluster = json.loads(record_path.read_text(encoding="utf-8")) if record_path.is_file() else {}
        passed = returncode == 0 and cluster.get("status") == "INTEGRITY_PASS"
        append({
            "experiment_id": "M-788", "seed": seed,
            "status": "INTEGRITY_PASS" if passed else "INTEGRITY_STOP",
            "runner_exit_code": returncode,
            "elapsed_seconds": time.perf_counter() - began,
            "arm_order": cluster.get("arm_order"),
            "arm_integrity": [arm.get("status") for arm in cluster.get("arms", [])],
            "initial_state_pairing_valid": cluster.get("cross_arm_initial_state_pairing_valid"),
            "stdout_sha256": hashlib.sha256(stdout.encode()).hexdigest(),
            "stderr_sha256": hashlib.sha256(stderr.encode()).hexdigest(),
            "integrity_only": True,
        })
        if passed:
            valid += 1
        else:
            append({"experiment_id": "M-788", "event": "STOP_FIRST_INTEGRITY_FAILURE",
                    "valid_clusters": valid, "invoked_seeds": invoked,
                    "uninvoked_seeds": list(SEEDS[index + 1:]), "integrity_only": True})
            break
    else:
        append({"experiment_id": "M-788", "event": "ALL_CLUSTERS_COMPLETED",
                "valid_clusters": valid, "integrity_only": True})
    print(json.dumps({"experiment_id": "M-788", "invoked_clusters": len(invoked),
                      "integrity_valid_clusters": valid, "data_dir": str(DATA),
                      "progress_log": str(PROGRESS), "startup_logs": str(STARTUP)}, indent=2))
    return 0 if valid == len(SEEDS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
