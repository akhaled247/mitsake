"""Run M436's three fixed training batches with hard Windows process-tree caps."""
from __future__ import annotations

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
COLLECTOR = ROOT / "scripts" / "m436_fast_source_cohort_corpus.py"
BATCHES = ("training-01", "training-02", "training-03")
BATCH_CAP_SECONDS = 900.0
TOTAL_CAP_SECONDS = 3600.0
ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001


def _execution_state(enabled: bool) -> None:
    if os.name != "nt":
        raise OSError("M436 supervisor requires Windows")
    flags = ES_CONTINUOUS | ES_SYSTEM_REQUIRED if enabled else ES_CONTINUOUS
    if not ctypes.windll.kernel32.SetThreadExecutionState(flags):
        raise ctypes.WinError()


def _kill_tree(pid: int) -> None:
    result = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                            capture_output=True, text=True, timeout=30, check=False)
    if result.returncode != 0:
        detail = (result.stdout + result.stderr).strip()
        raise RuntimeError(f"taskkill failed for collector PID {pid}: {detail}")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _write_checkpoint(payload: dict) -> None:
    temporary = VAULT / "M-436_collection_manifest.json.tmp"
    target = VAULT / "M-436_collection_manifest.json"
    temporary.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    temporary.replace(target)


def _batch_record(batch_id: str) -> dict:
    path = VAULT / f"M-436_{batch_id}_manifest.json"
    if not path.exists():
        return {"batch_id": batch_id, "status": "missing_manifest"}
    manifest = json.loads(path.read_text(encoding="utf-8"))
    return {"batch_id": batch_id, "split": manifest.get("split"),
            "status": manifest.get("status"), "games_completed": manifest.get("games_completed"),
            "decision_rows": manifest.get("decision_rows"), "elapsed_seconds": manifest.get("elapsed_seconds"),
            "data_sha256": manifest.get("data_sha256")}


def _base_payload(started: float) -> dict:
    return {"collection_id": "M-436", "status": "running", "abort_reason": None,
            "total_cap_seconds": TOTAL_CAP_SECONDS, "elapsed_seconds": 0.0,
            "batches": [], "seed_split": {"training": [20267475, 20267489]},
            "git_revision": subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, text=True).strip(),
            "collector_sha256": _sha256(COLLECTOR), "supervisor_sha256": _sha256(Path(__file__).resolve()),
            "usage": "collection only; no model fitting, strength panel, or rung inference"}


def run_all() -> int:
    started = time.monotonic()
    deadline = started + TOTAL_CAP_SECONDS
    payload = _base_payload(started)
    _write_checkpoint(payload)
    _execution_state(True)
    try:
        for batch_id in BATCHES:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                payload["abort_reason"] = "total_wall_cap"
                break
            timeout = min(BATCH_CAP_SECONDS, remaining)
            command = [sys.executable, str(COLLECTOR), "--batch-id", batch_id]
            process = subprocess.Popen(command, cwd=REPO, stdout=subprocess.PIPE,
                                       stderr=subprocess.STDOUT, text=True,
                                       creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            try:
                output, _ = process.communicate(timeout=timeout)
                if output:
                    sys.stdout.write(output)
                record = _batch_record(batch_id)
                if process.returncode != 0 or record.get("status") != "complete":
                    payload["abort_reason"] = ("batch_timeout" if process.returncode is None else
                                               f"batch_failed:{batch_id}:exit_{process.returncode}")
                    payload["batches"].append(record)
                    break
            except subprocess.TimeoutExpired:
                _kill_tree(process.pid)
                output, _ = process.communicate(timeout=30)
                if output:
                    sys.stdout.write(output)
                record = _batch_record(batch_id)
                record["status"] = "timeout" if record.get("status") != "complete" else record["status"]
                payload["batches"].append(record)
                payload["abort_reason"] = f"batch_timeout:{batch_id}:{timeout:.3f}s"
                break
            payload["batches"].append(record)
            payload["elapsed_seconds"] = round(time.monotonic() - started, 3)
            _write_checkpoint(payload)
        else:
            payload["status"] = "complete"
        payload["elapsed_seconds"] = round(time.monotonic() - started, 3)
        if payload["status"] != "complete" and not payload["abort_reason"]:
            payload["abort_reason"] = "incomplete_collection"
        _write_checkpoint(payload)
        print(json.dumps({"status": payload["status"], "elapsed_seconds": payload["elapsed_seconds"],
                          "completed_batches": len(payload["batches"]), "abort_reason": payload["abort_reason"]}, sort_keys=True))
        return 0 if payload["status"] == "complete" else 2
    except KeyboardInterrupt:
        payload["abort_reason"] = "supervisor_interrupted"
        raise
    except BaseException as exc:
        payload["abort_reason"] = f"supervisor_error:{type(exc).__name__}:{exc}"
        raise
    finally:
        payload["elapsed_seconds"] = round(time.monotonic() - started, 3)
        payload["status"] = "complete" if len(payload["batches"]) == len(BATCHES) and all(
            row.get("status") == "complete" for row in payload["batches"]) and not payload["abort_reason"] else "incomplete"
        if payload["status"] == "incomplete" and not payload["abort_reason"]:
            payload["abort_reason"] = "supervisor_exit_before_all_batches"
        _write_checkpoint(payload)
        _execution_state(False)


if __name__ == "__main__":
    raise SystemExit(run_all())
