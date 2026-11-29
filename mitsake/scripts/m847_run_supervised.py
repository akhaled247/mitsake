"""Parent-watchdog entry point for the two M847 worker phases."""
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
    raise RuntimeError("cannot load M841 direct-child watchdog")
WATCHDOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WATCHDOG)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("capture", "compare"), required=True)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--cohort", type=Path)
    parser.add_argument("--cohort-freeze", type=Path)
    args = parser.parse_args()
    artifact_dir = args.artifact_dir.resolve()
    worker_out = artifact_dir / f"{args.phase}_worker"
    supervisor_out = artifact_dir / f"{args.phase}_supervisor"
    command = [
        sys.executable,
        str(ROOT / "mitsake" / "scripts" / "m847_transpose_transfer_worker.py"),
        "--phase",
        args.phase,
        "--output-dir",
        str(worker_out),
    ]
    if args.phase == "compare":
        if args.cohort is None or args.cohort_freeze is None:
            parser.error("compare requires --cohort and --cohort-freeze")
        command.extend(["--cohort", str(args.cohort.resolve(strict=True))])
        command.extend(["--cohort-freeze", str(args.cohort_freeze.resolve(strict=True))])

    timeout = 600.0 if args.phase == "capture" else 240.0
    result = WATCHDOG.supervise(
        command,
        cwd=ROOT / "mitsake",
        log_dir=supervisor_out,
        timeout_seconds=timeout,
    )
    result.update(
        {
            "experiment_id": "M-847",
            "phase": args.phase,
            "worker_output_dir": str(worker_out),
            "direct_child_only": True,
            "timeout_seconds": timeout,
        }
    )
    supervisor_out.mkdir(parents=True, exist_ok=True)
    summary = supervisor_out / "supervisor_result.json"
    if summary.exists():
        raise FileExistsError(f"refusing to overwrite M847 supervisor result: {summary}")
    summary.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)
    if result["timed_out"] or result["exit_code"] != 0:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
