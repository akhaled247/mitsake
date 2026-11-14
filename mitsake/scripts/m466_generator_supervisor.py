"""External Windows process-tree watchdog for frozen M466 cohort collection."""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
VAULT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE_ROOT = VAULT / "traces"
WORKER = ROOT / "scripts" / "m466_mobility_public_cohort.py"
FREEZE = VAULT / "M-466_implementation_freeze.json"
BATCHES = ("validation-01", "validation-02", "validation-03", "validation-04", "validation-05", "validation-06", "validation-07", "validation-08", "validation-09", "validation-10", "validation-11", "validation-12", "validation-13", "validation-14", "validation-15", "validation-16", "validation-17", "validation-18", "validation-19", "validation-20", "validation-21", "validation-22", "validation-23", "validation-24", "validation-25", "validation-26", "validation-27", "validation-28", "validation-29", "validation-30", "validation-31", "validation-32", "validation-33", "validation-34", "validation-35", "validation-36", "validation-37", "validation-38", "validation-39", "validation-40", "validation-41", "validation-42", "validation-43", "validation-44", "validation-45", "validation-46", "validation-47", "validation-48", "validation-49", "validation-50", "validation-51", "validation-52", "validation-53", "validation-54", "validation-55", "validation-56", "validation-57", "validation-58", "validation-59", "validation-60", "validation-61", "validation-62", "validation-63", "validation-64", "validation-65", "validation-66", "validation-67", "validation-68", "validation-69", "validation-70", "validation-71", "validation-72")
BATCH_CAP = 3600.0
TOTAL_CAP = 14400.0


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if (frozen.get("experiment_id") != "M-466" or frozen.get("batches") != list(BATCHES) or
            frozen.get("batch_cap_seconds") != BATCH_CAP or frozen.get("total_cap_seconds") != TOTAL_CAP):
        raise RuntimeError("M466 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or _hash(path) != item["sha256"]:
            raise RuntimeError(f"M466 frozen input mismatch: {item['path']}")
    if not frozen.get("files"):
        raise RuntimeError("M466 freeze has no inputs")
    return frozen


def _execution_state(enabled: bool) -> None:
    if os.name != "nt":
        raise OSError("M466 supervisor requires Windows")
    if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if enabled else 0x80000000):
        raise ctypes.WinError()


def _kill_tree(pid: int) -> None:
    result = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                            capture_output=True, text=True, timeout=30, check=False)
    if result.returncode:
        raise RuntimeError(f"taskkill failed for {pid}: {(result.stdout + result.stderr).strip()}")


def _checkpoint(data: dict) -> None:
    path = VAULT / "M-466_collection_manifest.json"
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    temp.replace(path)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args(argv)
    if args.preflight:
        frozen = _verify_freeze()
        if WORKER.name != "m466_mobility_public_cohort.py" or not WORKER.is_file():
            raise RuntimeError("M466 supervisor must target the ID-matched public collector")
        outputs = [VAULT / "M-466_collection_manifest.json", VAULT / "M-466_public_audit.json"]
        for batch in BATCHES:
            outputs.extend((TRACE_ROOT / f"M-466_{batch}.jsonl", VAULT / f"M-466_{batch}_manifest.json"))
        if any(path.exists() for path in outputs):
            raise RuntimeError("M466 output path already exists; refuse launch")
        print(json.dumps({"status": "PREFLIGHT_PASS", "batches": BATCHES,
                          "batch_cap_seconds": BATCH_CAP, "total_cap_seconds": TOTAL_CAP,
                          "frozen_files": len(frozen["files"])}))
        return 0
    frozen = _verify_freeze()
    started = time.monotonic()
    payload = {"collection_id": "M-466", "status": "running", "abort_reason": None,
               "batches": [], "batch_ids": list(BATCHES), "batch_cap_seconds": BATCH_CAP,
               "total_cap_seconds": TOTAL_CAP, "freeze_sha256": _hash(FREEZE),
               "supervisor_sha256": _hash(Path(__file__).resolve()), "worker_sha256": _hash(WORKER),
               "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
               "usage": "public-state collection only; no move regret or outcome analysis"}
    _checkpoint(payload)
    _execution_state(True)
    proc = None
    try:
        for batch_id in BATCHES:
            remaining = started + TOTAL_CAP - time.monotonic()
            if remaining <= 0:
                payload["abort_reason"] = "total_wall_cap"
                break
            proc = subprocess.Popen([sys.executable, str(WORKER), "--batch-id", batch_id], cwd=REPO,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            try:
                output, _ = proc.communicate(timeout=min(BATCH_CAP, remaining))
                if output:
                    sys.stdout.write(output)
            except subprocess.TimeoutExpired:
                _kill_tree(proc.pid)
                output, _ = proc.communicate(timeout=30)
                if output:
                    sys.stdout.write(output)
                payload["abort_reason"] = f"batch_timeout:{batch_id}"
                payload["batches"].append({"batch_id": batch_id, "status": "timeout"})
                break
            manifest_path = VAULT / f"M-466_{batch_id}_manifest.json"
            record = {"batch_id": batch_id, "status": "missing_manifest"}
            if manifest_path.exists():
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                record = {"batch_id": batch_id, "status": manifest.get("status"),
                          "games_completed": manifest.get("games_completed"),
                          "decision_rows": manifest.get("decision_rows"),
                          "elapsed_seconds": manifest.get("elapsed_seconds"),
                          "trace_sha256": manifest.get("trace_sha256")}
            payload["batches"].append(record)
            if proc.returncode != 0 or record["status"] != "complete":
                payload["abort_reason"] = f"batch_failed:{batch_id}:exit_{proc.returncode}"
                break
            proc = None
            payload["elapsed_seconds"] = round(time.monotonic() - started, 3)
            _checkpoint(payload)
        payload["status"] = "complete" if len(payload["batches"]) == len(BATCHES) and all(
            row["status"] == "complete" for row in payload["batches"]) else "incomplete"
        payload["abort_reason"] = payload["abort_reason"] or (None if payload["status"] == "complete" else "incomplete_batch_set")
        payload["elapsed_seconds"] = round(time.monotonic() - started, 3)
        payload["seed_split"] = {"validation": list(range(20267765, 20268125))}
        _checkpoint(payload)
        print(json.dumps({"status": payload["status"], "elapsed_seconds": payload["elapsed_seconds"],
                          "batches_completed": sum(row["status"] == "complete" for row in payload["batches"]),
                          "abort_reason": payload["abort_reason"]}, sort_keys=True))
        return 0 if payload["status"] == "complete" else 2
    except KeyboardInterrupt:
        if proc is not None and proc.poll() is None:
            _kill_tree(proc.pid)
            proc.communicate(timeout=30)
        payload["abort_reason"] = "supervisor_interrupted"
        raise
    finally:
        if payload["status"] == "running":
            payload["status"] = "incomplete"
            payload["abort_reason"] = payload["abort_reason"] or "supervisor_interrupted"
            payload["elapsed_seconds"] = round(time.monotonic() - started, 3)
            _checkpoint(payload)
        _execution_state(False)


if __name__ == "__main__":
    raise SystemExit(main())
