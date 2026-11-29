"""Serial M770 collector; requires --execute and logs integrity only."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DATA = EXPERIMENTS / "M-770_data"
PROGRESS = EXPERIMENTS / "M-770_collection_progress.jsonl"
RUNNER = ROOT / "scripts" / "m770_run_cluster.py"
SEEDS = tuple(range(20297272, 20297304))


def append_progress(row):
    with PROGRESS.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--execute",
        action="store_true",
        required=True,
        help="explicitly start the frozen 32-cluster M770 collection",
    )
    args = parser.parse_args()
    if not args.execute:
        raise SystemExit("collection requires --execute")
    if PROGRESS.exists():
        raise SystemExit(f"refusing to overwrite progress log: {PROGRESS}")
    DATA.mkdir(parents=True, exist_ok=False)
    append_progress({"experiment_id": "M-770", "event": "COLLECTION_STARTED", "seed_count": len(SEEDS)})
    for index, seed in enumerate(SEEDS, start=1):
        target = DATA / str(seed)
        if target.exists():
            append_progress({"seed": seed, "status": "NOT_STARTED_TARGET_EXISTS"})
            raise SystemExit(f"refusing to overwrite existing cluster directory for {seed}")
        started = time.perf_counter()
        result = subprocess.run(
            [
                sys.executable,
                str(RUNNER),
                "--seed",
                str(seed),
                "--artifact-dir",
                str(DATA),
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        elapsed = time.perf_counter() - started
        record_path = target / "process_record.json"
        record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.is_file() else {}
        process_ok = (
            result.returncode == 0
            and record.get("status") == "COMPLETE"
            and record.get("experiment_id") == "M-770"
            and record.get("collector_cpu_measurement_valid") is True
            and record.get("macondo_helper_cpu_measurement_valid") is True
            and record.get("macondo_helper_cpu_coverage_complete") is True
        )
        row = {
            "seed": seed,
            "cluster_index": index,
            "status": "COMPLETE_INTEGRITY" if process_ok else "FAILED_INTEGRITY",
            "exit_code": result.returncode,
            "elapsed_seconds": elapsed,
            "collector_cpu_measurement_valid": record.get("collector_cpu_measurement_valid"),
            "macondo_helper_cpu_measurement_valid": record.get("macondo_helper_cpu_measurement_valid"),
            "helper_coverage_complete": record.get("macondo_helper_cpu_coverage_complete"),
            "process_record_present": bool(record),
        }
        append_progress(row)
        print(json.dumps(row), flush=True)
        if not process_ok:
            append_progress({"event": "COLLECTION_STOPPED_INTEGRITY_FAILURE", "failed_seed": seed})
            raise SystemExit(1)
    append_progress({"experiment_id": "M-770", "event": "COLLECTION_COMPLETE", "completed_clusters": len(SEEDS)})
    print(json.dumps({"experiment_id": "M-770", "event": "COLLECTION_COMPLETE", "clusters": len(SEEDS)}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
