"""M-392 corrected subprocess watchdog probe; outputs timing only."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import m391_execution_watchdog as watchdog
from scripts.m388_candidate_support import _inputs

ROOT_INDICES = tuple(range(8, 18))
WORKER = (ROOT / "scripts" / "m391_watchdog_worker.py").resolve()


def _absolute_worker_paths(directory: Path, root_index: int) -> tuple[Path, Path, Path]:
    directory = directory.resolve()
    return (
        (directory / f"root{root_index:02d}.json").resolve(),
        (directory / f"M-392_root_{root_index:02d}_timing.json").resolve(),
        (directory / f"M-392_root_{root_index:02d}_events.jsonl").resolve(),
    )


def run(trace: Path, audit: Path, output: Path) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M-392 output: {output}")
    rows = _inputs(trace, audit)
    selected = [(idx, rows[idx - 1]) for idx in ROOT_INDICES]
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    progress = output.with_suffix(output.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite M-392 progress: {progress}")
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT) + os.pathsep + env.get("PYTHONPATH", "")
    input_hashes = {"trace": watchdog._sha256(trace), "audit": watchdog._sha256(audit)}
    with progress.open("w", encoding="utf-8") as f:
        f.write(json.dumps({"kind": "manifest", "experiment_id": "M-392", **input_hashes}) + "\n")
    started = time.perf_counter()
    outcomes = []
    with tempfile.TemporaryDirectory(prefix="m392-"):
        for root_index, row in selected:
            if time.perf_counter() - started >= 2400.0:
                rec = {"root_index": root_index, "status": "not_started_cap"}
                outcomes.append(rec)
                with progress.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({"kind": "not_started_cap", **rec}) + "\n")
                continue
            row_path, result_path, events_path = _absolute_worker_paths(output.parent, root_index)
            if result_path.exists() or events_path.exists():
                raise FileExistsError(f"M-392 root artifacts already exist for {root_index}")
            row_path.write_text(json.dumps(row), encoding="utf-8")
            command = [sys.executable, str(WORKER), "--row", str(row_path),
                       "--result", str(result_path), "--events", str(events_path)]
            rec = watchdog._run_bounded(
                command, timeout_seconds=120.0, cwd=ROOT, env=env,
            )
            row_path.unlink(missing_ok=True)
            rec["root_index"] = root_index
            rec["events_exists"] = events_path.exists()
            rec["result_exists"] = result_path.exists()
            rec["events_sha256"] = watchdog._sha256(events_path) if events_path.exists() else None
            rec["worker_result_sha256"] = watchdog._sha256(result_path) if result_path.exists() else None
            if rec["status"] == "exit":
                if not events_path.exists() or not result_path.exists():
                    rec["status"] = "error"
                    rec["reason"] = "worker exited without both required timing artifacts"
                else:
                    detail = json.loads(result_path.read_text(encoding="utf-8"))
                    valid = (
                        detail.get("seed") == int(row["seed"])
                        and detail.get("game_index") == int(row["game_index"])
                        and detail.get("calls_completed") == 3264
                        and detail.get("discovery_calls_each_arm") == 96
                        and detail.get("holdout_calls") == 3072
                    )
                    if not valid:
                        rec["status"] = "error"
                        rec["reason"] = "worker identity/call accounting mismatch"
                    else:
                        rec["timing"] = detail
            outcomes.append(rec)
            with progress.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"kind": rec["status"], **rec}, separators=(",", ":")) + "\n")
            print(f"root {root_index} {rec['status']} in {rec['elapsed_seconds']:.2f}s", flush=True)
    complete = [x for x in outcomes if x["status"] == "exit"]
    timed_out = [x for x in outcomes if x["status"] == "timeout"]
    errors = [x for x in outcomes if x["status"] == "error" or x.get("reaped") is False]
    passed = len(complete) >= 8 and all(x.get("reaped") is True for x in timed_out) and not errors
    result = {
        "schema_version": 1,
        "experiment_id": "M-392",
        "status": "WATCHDOG_FEASIBILITY_PASSED" if passed else "WATCHDOG_FEASIBILITY_FAILED",
        "interpretation_limit": "Runtime feasibility only; no algorithm outcome or strength inference.",
        "roots_requested": 10,
        "roots_completed": len(complete),
        "timeouts": len(timed_out),
        "errors": len(errors),
        "all_timed_out_children_reaped": all(x.get("reaped") is True for x in timed_out),
        "whole_probe_elapsed_seconds": time.perf_counter() - started,
        "outcomes": outcomes,
        "trace_sha256": input_hashes["trace"],
        "audit_sha256": input_hashes["audit"],
        "progress_sha256": watchdog._sha256(progress),
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trace", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.trace, args.audit, args.output), indent=2))


if __name__ == "__main__":
    main()
