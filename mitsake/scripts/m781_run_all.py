"""Serial M781 collection with integrity-only progress and frozen input checks."""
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
SEEDS = tuple(range(20297420, 20297428))
DATA = EXP / "M-781_data"
PROGRESS = EXP / "M-781_collection_progress.jsonl"
RUNNER = ROOT / "scripts" / "m781_run_cluster.py"
FREEZE = EXP / "M-781_source_freeze.json"
STARTUP_LOGS = EXP / "M-781_startup_logs"
TOTAL_WALL_LIMIT = 8 * 60 * 60
CLUSTER_WALL_LIMIT = 2710


def append(row: dict) -> None:
    with PROGRESS.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")


def panel_env() -> dict[str, str]:
    env = os.environ.copy()
    native_dir = REPO / ".tools" / "m780-native"
    native_binary = native_dir / "scrabble_native" / "scrabble_native.cp313-win_amd64.pyd"
    if not native_binary.is_file():
        raise SystemExit(f"frozen M781 native extension missing: {native_binary}")
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(native_dir) + (os.pathsep + existing if existing else "")
    return env


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.parse_args()
    if PROGRESS.exists() or DATA.exists() or STARTUP_LOGS.exists():
        raise SystemExit("refusing to overwrite M781 collection artifacts")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in frozen["source_hashes"].items():
        actual = hashlib.sha256((REPO / relative).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(f"frozen hash mismatch: {relative}")
    reservation = json.loads((EXP / "M-781_seed_reservation.json").read_text(encoding="utf-8"))
    if (reservation.get("status") != "RESERVED_NOT_INVOKED"
            or tuple(reservation.get("cluster_seeds", [])) != SEEDS):
        raise SystemExit("M781 seed reservation mismatch")

    STARTUP_LOGS.mkdir(parents=True, exist_ok=False)
    preflight_cmd = [sys.executable, str(RUNNER), "--preflight", "--seed",
                     str(SEEDS[0]), "--artifact-dir", str(DATA)]
    preflight = subprocess.run(
        preflight_cmd, cwd=ROOT, env=panel_env(), text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45,
    )
    preflight_stdout = STARTUP_LOGS / "preflight.stdout.log"
    preflight_stderr = STARTUP_LOGS / "preflight.stderr.log"
    preflight_stdout.write_text(preflight.stdout, encoding="utf-8")
    preflight_stderr.write_text(preflight.stderr, encoding="utf-8")
    try:
        preflight_record = json.loads(preflight.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        preflight_record = {}
    preflight_ok = (
        preflight.returncode == 0 and preflight_record.get("preflight_pass") is True
        and preflight_record.get("seed_consumed") is False
        and preflight_record.get("game_invocations") == 0
        and Path(preflight_record.get("runner_path", "")).resolve() == RUNNER.resolve()
        and [(row.get("arm"), row.get("trials"), row.get("returncode"))
             for row in preflight_record.get("arms", [])]
        == [("budget8", 8, 0), ("budget16", 16, 0), ("budget32", 32, 0)]
    )
    (STARTUP_LOGS / "preflight_result.json").write_text(
        json.dumps({"argv": preflight_cmd, "cwd": str(ROOT), "returncode": preflight.returncode,
                    "stdout_sha256": hashlib.sha256(preflight.stdout.encode()).hexdigest(),
                    "stderr_sha256": hashlib.sha256(preflight.stderr.encode()).hexdigest(),
                    "record": preflight_record, "pass": preflight_ok}, indent=2) + "\n",
        encoding="utf-8",
    )
    if not preflight_ok:
        raise SystemExit(f"M781 seedless preflight failed; see {STARTUP_LOGS}")

    DATA.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    append({"experiment_id": "M-781", "event": "COLLECTION_STARTED",
            "planned_clusters": len(SEEDS), "integrity_only": True})
    valid_count = 0
    invoked: list[int] = []
    for index, seed in enumerate(SEEDS):
        elapsed = time.perf_counter() - started
        if elapsed + CLUSTER_WALL_LIMIT > TOTAL_WALL_LIMIT:
            append({"experiment_id": "M-781", "event": "STOP_TOTAL_WALL_BOUND",
                    "elapsed_seconds": elapsed, "valid_clusters": valid_count,
                    "invoked_seeds": invoked, "uninvoked_seeds": list(SEEDS[index:]),
                    "integrity_only": True})
            break
        target = DATA / str(seed)
        if target.exists():
            raise SystemExit(f"refusing to overwrite {target}")
        began = time.perf_counter()
        proc = subprocess.Popen(
            [sys.executable, str(RUNNER), "--seed", str(seed), "--artifact-dir", str(DATA)],
            cwd=ROOT, env=panel_env(), text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        try:
            stdout, stderr = proc.communicate(timeout=CLUSTER_WALL_LIMIT)
            exit_code = proc.returncode
        except subprocess.TimeoutExpired:
            try:
                root_proc = psutil.Process(proc.pid)
                for child in root_proc.children(recursive=True):
                    child.kill()
            except psutil.Error:
                pass
            proc.kill()
            proc.communicate()
            stdout, stderr, exit_code = "", "outer watchdog timeout", None
        (STARTUP_LOGS / f"{seed}.runner_stdout.log").write_text(stdout, encoding="utf-8")
        (STARTUP_LOGS / f"{seed}.runner_stderr.log").write_text(stderr, encoding="utf-8")
        invoked.append(seed)
        record_path = target / "process_record.json"
        record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.exists() else {}
        ok = (exit_code == 0 and record.get("status") == "INTEGRITY_PASS"
              and record.get("experiment_id") == "M-781")
        row = {
            "experiment_id": "M-781", "seed": seed,
            "status": "INTEGRITY_PASS" if ok else "INTEGRITY_STOP",
            "runner_exit_code": exit_code,
            "elapsed_seconds": time.perf_counter() - began,
            "arm_order": record.get("arm_order"),
            "arm_integrity": [arm.get("integrity_status") for arm in record.get("arms", [])],
            "initial_state_pairing_valid": record.get("cross_arm_initial_state_pairing_valid"),
            "runner_stdout_sha256": hashlib.sha256(stdout.encode()).hexdigest(),
            "runner_stderr_sha256": hashlib.sha256(stderr.encode()).hexdigest(),
            "integrity_only": True,
        }
        append(row)
        if ok:
            valid_count += 1
        else:
            append({"experiment_id": "M-781", "event": "STOP_FIRST_INTEGRITY_FAILURE",
                    "valid_clusters": valid_count, "invoked_seeds": invoked,
                    "uninvoked_seeds": list(SEEDS[index + 1:]), "integrity_only": True})
            break
    else:
        append({"experiment_id": "M-781", "event": "ALL_CLUSTERS_COMPLETED",
                "valid_clusters": valid_count, "integrity_only": True})
    print(json.dumps({"experiment_id": "M-781", "invoked_clusters": len(invoked),
                      "integrity_valid_clusters": valid_count,
                      "progress_log": str(PROGRESS), "data_dir": str(DATA),
                      "startup_logs": str(STARTUP_LOGS)}, indent=2))
    return 0 if valid_count >= 7 else 1


if __name__ == "__main__":
    raise SystemExit(main())
