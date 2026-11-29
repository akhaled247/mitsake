"""Run one M855 worker phase under the audited direct-child watchdog."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WATCHDOG_PATH = ROOT / "mitsake" / "scripts" / "m841_process_watchdog.py"
SPEC = importlib.util.spec_from_file_location("m841_process_watchdog", WATCHDOG_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load direct-child watchdog")
WATCHDOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WATCHDOG)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("capture", "rollout"), required=True)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--cohort", type=Path)
    parser.add_argument("--cohort-freeze", type=Path)
    parser.add_argument("--experiment-id", required=True)
    parser.add_argument("--seed-reservation", type=Path, required=True)
    args = parser.parse_args()
    artifact = args.artifact_dir.resolve()
    worker_out = artifact / f"{args.phase}_worker"
    supervisor_out = artifact / f"{args.phase}_supervisor"
    reservation_path = args.seed_reservation.resolve(strict=True)
    reservation = json.loads(reservation_path.read_text(encoding="utf-8"))
    if reservation.get("experiment_id") != args.experiment_id:
        parser.error("experiment ID does not match seed reservation")
    command = [
        sys.executable,
        str(ROOT / "mitsake" / "scripts" / "m855_ismcts_transfer_worker.py"),
        "--phase", args.phase, "--output-dir", str(worker_out),
        "--experiment-id", args.experiment_id, "--seed-reservation", str(reservation_path),
        "--seed-first", str(reservation["seed_first"]), "--seed-last", str(reservation["seed_last"]),
    ]
    timeout = 600.0 if args.phase == "capture" else 300.0
    if args.phase == "rollout":
        if args.cohort is None or args.cohort_freeze is None:
            parser.error("rollout requires --cohort and --cohort-freeze")
        command.extend([
            "--cohort", str(args.cohort.resolve(strict=True)),
            "--cohort-freeze", str(args.cohort_freeze.resolve(strict=True)),
        ])
    result = WATCHDOG.supervise(
        command, cwd=ROOT / "mitsake", log_dir=supervisor_out,
        timeout_seconds=timeout,
    )
    result.update({
        "experiment_id": "M-855", "phase": args.phase,
        "worker_output_dir": str(worker_out),
        "direct_child_only": True, "timeout_seconds": timeout,
    })
    summary = supervisor_out / "supervisor_result.json"
    if summary.exists():
        raise FileExistsError(f"refusing to overwrite M855 supervisor result: {summary}")
    summary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)
    if result["timed_out"] or result["exit_code"] != 0:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
