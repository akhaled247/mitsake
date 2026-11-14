"""M-391 hard process-timeout and native-call-tail feasibility probe."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m388_candidate_support import _sha256
from scripts.m377_paired_sequential_move_identification import _eligible_roots

TRACE_SHA256 = "9e19b76bc058db0492570418110d33b795d4e131732f626ffaeb346e50ba2ea6"
AUDIT_SHA256 = "b443fbc18e7cc006d8b00dc75c75da3c6c31195943d432bade5a3d7183ed3345"
ROOT_TIMEOUT_SECONDS = 120.0
KILL_REAP_SECONDS = 5.0
WHOLE_CAP_SECONDS = 2400.0
ROOT_INDICES = tuple(range(4, 14))


def _load_inputs(trace_path: Path, audit_path: Path) -> list[dict]:
    if _sha256(trace_path) != TRACE_SHA256 or _sha256(audit_path) != AUDIT_SHA256:
        raise ValueError("M-391 trace/audit hash mismatch")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    summary = audit.get("summary", {})
    if audit.get("experiment_id") != "M-386-observation" or not audit.get("integrity_pass"):
        raise ValueError("M-310 integrity audit failed")
    if (summary.get("scheduled_games") != 40 or summary.get("completed_valid_games") != 40
            or summary.get("unseen_multiset_checks_passed") != 477
            or summary.get("privacy_violations") or summary.get("excluded_games")):
        raise ValueError("M-310 summary differs from the frozen cohort")
    rows = [json.loads(x) for x in trace_path.read_text(encoding="utf-8").splitlines() if x.strip()]
    expected = {(s, s - 20266819) for s in range(20266819, 20266859)}
    if ({(int(x["seed"]), int(x["game_index"])) for x in rows} != expected
            or any(x.get("experiment_id") != "M-386-observation" for x in rows)):
        raise ValueError("M-386 public trace coverage mismatch")
    roots = _eligible_roots(rows)
    if len(roots) != 40:
        raise ValueError("M-391 expected exactly 40 registered eligible roots")
    return [roots[i - 1] for i in ROOT_INDICES]


def _run_bounded(command: list[str], *, timeout_seconds: float, cwd: Path, env: dict[str, str]):
    proc = subprocess.Popen(
        command,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    started = time.perf_counter()
    try:
        stdout, stderr = proc.communicate(timeout=timeout_seconds)
        return {
            "status": "exit" if proc.returncode == 0 else "error",
            "returncode": proc.returncode,
            "elapsed_seconds": time.perf_counter() - started,
            "stdout": stdout[-2000:],
            "stderr": stderr[-4000:],
            "reaped": proc.poll() is not None,
        }
    except subprocess.TimeoutExpired:
        kill_started = time.perf_counter()
        proc.kill()
        try:
            stdout, stderr = proc.communicate(timeout=KILL_REAP_SECONDS)
            reaped = proc.poll() is not None
        except subprocess.TimeoutExpired:
            stdout, stderr, reaped = "", "child did not exit after kill", False
        return {
            "status": "timeout",
            "returncode": proc.returncode,
            "elapsed_seconds": time.perf_counter() - started,
            "kill_reap_seconds": time.perf_counter() - kill_started,
            "stdout": stdout[-2000:] if stdout else "",
            "stderr": stderr[-4000:] if stderr else "",
            "reaped": reaped,
        }


def run(trace: Path, audit: Path, output: Path, worker_timeout: float = ROOT_TIMEOUT_SECONDS) -> dict:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite M-391 output: {output}")
    rows = _load_inputs(trace, audit)
    output.parent.mkdir(parents=True, exist_ok=True)
    progress = output.with_suffix(output.suffix + ".progress.jsonl")
    if progress.exists():
        raise FileExistsError(f"refusing to overwrite M-391 progress journal: {progress}")
    env = os.environ.copy()
    root_python = str(ROOT)
    env["PYTHONPATH"] = root_python + os.pathsep + env.get("PYTHONPATH", "")
    worker = ROOT / "scripts" / "m391_watchdog_worker.py"
    started = time.perf_counter()
    outcomes = []
    with progress.open("w", encoding="utf-8") as stream:
        stream.write(json.dumps({"kind": "manifest", "experiment_id": "M-391",
                                 "trace_sha256": _sha256(trace), "audit_sha256": _sha256(audit)}) + "\n")
    with tempfile.TemporaryDirectory(prefix="m391-") as tmp:
        temp_root = Path(tmp)
        for ordinal, (root_index, row) in enumerate(zip(ROOT_INDICES, rows), 1):
            if time.perf_counter() - started >= WHOLE_CAP_SECONDS:
                rec = {"root_index": root_index, "status": "not_started_cap"}
                outcomes.append(rec)
                with progress.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps({"kind": "not_started_cap", **rec}) + "\n")
                continue
            row_path = temp_root / f"root{root_index:02d}.json"
            result_path = output.parent / f"M-391_root_{root_index:02d}_timing.json"
            events_path = output.parent / f"M-391_root_{root_index:02d}_events.jsonl"
            row_path.write_text(json.dumps(row), encoding="utf-8")
            if result_path.exists() or events_path.exists():
                raise FileExistsError(f"M-391 per-root artifact exists for root {root_index}")
            command = [sys.executable, str(worker), "--row", str(row_path),
                       "--result", str(result_path), "--events", str(events_path)]
            rec = _run_bounded(command, timeout_seconds=worker_timeout, cwd=ROOT, env=env)
            rec["root_index"] = root_index
            rec["events_sha256"] = _sha256(events_path) if events_path.exists() else None
            rec["worker_result_sha256"] = _sha256(result_path) if result_path.exists() else None
            if rec["status"] == "exit" and result_path.exists():
                detail = json.loads(result_path.read_text(encoding="utf-8"))
                if detail.get("calls_completed") != 3264:
                    rec["status"] = "error"
                    rec["reason"] = "worker returned wrong evaluator-call count"
                rec["timing"] = detail
            outcomes.append(rec)
            with progress.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"kind": rec["status"], **rec}, separators=(",", ":")) + "\n")
            print(f"root {root_index} {rec['status']} in {rec['elapsed_seconds']:.2f}s", flush=True)
    completed = [x for x in outcomes if x["status"] == "exit"]
    hard_kills = [x for x in outcomes if x["status"] == "timeout"]
    errors = [x for x in outcomes if x["status"] == "error" or x.get("reaped") is False]
    passed = len(completed) >= 8 and all(x.get("reaped") for x in hard_kills) and not errors
    result = {
        "schema_version": 1,
        "experiment_id": "M-391",
        "status": "WATCHDOG_FEASIBILITY_PASSED" if passed else "WATCHDOG_FEASIBILITY_FAILED",
        "interpretation_limit": "Runtime feasibility only; algorithm outputs were discarded; no strength inference.",
        "roots_requested": 10,
        "roots_completed": len(completed),
        "timeouts": len(hard_kills),
        "errors": len(errors),
        "all_timed_out_children_reaped": all(x.get("reaped") for x in hard_kills),
        "root_timeout_seconds": worker_timeout,
        "whole_probe_elapsed_seconds": time.perf_counter() - started,
        "outcomes": outcomes,
        "trace_sha256": _sha256(trace),
        "audit_sha256": _sha256(audit),
        "progress_sha256": _sha256(progress),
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
