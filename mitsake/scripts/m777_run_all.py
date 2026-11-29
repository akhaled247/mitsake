"""Serial M777 collection with integrity-only progress and frozen input checks."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = tuple(range(20297336, 20297364))
DATA = EXP / "M-777_data"
PROGRESS = EXP / "M-777_collection_progress.jsonl"
RUNNER = ROOT / "scripts" / "m777_run_cluster.py"
FREEZE = EXP / "M-777_source_freeze.json"
TOTAL_WALL_LIMIT = 8 * 60 * 60
CLUSTER_WALL_LIMIT = 1810


def append(row: dict) -> None:
    with PROGRESS.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.parse_args()
    if PROGRESS.exists() or DATA.exists():
        raise SystemExit("refusing to overwrite M777 collection artifacts")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in frozen["source_hashes"].items():
        actual = hashlib.sha256((REPO / relative).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(f"frozen hash mismatch: {relative}")
    reservation = json.loads((EXP / "M-777_seed_reservation.json").read_text(encoding="utf-8"))
    if (reservation.get("status") != "RESERVED_NOT_INVOKED"
            or tuple(reservation.get("cluster_seeds", [])) != SEEDS):
        raise SystemExit("M777 seed reservation mismatch")

    DATA.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    append({"experiment_id": "M-777", "event": "COLLECTION_STARTED",
            "planned_clusters": len(SEEDS), "integrity_only": True})
    valid_count = 0
    invoked: list[int] = []
    for index, seed in enumerate(SEEDS):
        elapsed = time.perf_counter() - started
        if elapsed + CLUSTER_WALL_LIMIT > TOTAL_WALL_LIMIT:
            append({"experiment_id": "M-777", "event": "STOP_TOTAL_WALL_BOUND",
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
            cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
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
        invoked.append(seed)
        record_path = target / "process_record.json"
        record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.exists() else {}
        ok = (exit_code == 0 and record.get("status") == "INTEGRITY_PASS"
              and record.get("experiment_id") == "M-777")
        row = {
            "experiment_id": "M-777", "seed": seed,
            "status": "INTEGRITY_PASS" if ok else "INTEGRITY_STOP",
            "runner_exit_code": exit_code,
            "elapsed_seconds": time.perf_counter() - began,
            "arm_order": record.get("arm_order"),
            "arm_integrity": [arm.get("integrity_status") for arm in record.get("arms", [])],
            "initial_state_pairing_valid": record.get("cross_arm_initial_state_pairing_valid"),
            "integrity_only": True,
        }
        append(row)
        if ok:
            valid_count += 1
        else:
            append({"experiment_id": "M-777", "event": "STOP_FIRST_INTEGRITY_FAILURE",
                    "valid_clusters": valid_count, "invoked_seeds": invoked,
                    "uninvoked_seeds": list(SEEDS[index + 1:]), "integrity_only": True})
            break
    else:
        append({"experiment_id": "M-777", "event": "ALL_CLUSTERS_COMPLETED",
                "valid_clusters": valid_count, "integrity_only": True})
    print(json.dumps({"experiment_id": "M-777", "invoked_clusters": len(invoked),
                      "integrity_valid_clusters": valid_count,
                      "progress_log": str(PROGRESS), "data_dir": str(DATA)}, indent=2))
    return 0 if valid_count >= 24 else 1


if __name__ == "__main__":
    raise SystemExit(main())
