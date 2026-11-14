"""External Windows watchdog for the three frozen M438 policy batches."""
from __future__ import annotations

import ctypes
import argparse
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
WORKER = ROOT / "scripts" / "m438_endgame_generator_corpus.py"
POLICIES = ("greedy", "equity", "frontier")
BATCH_CAP = 900.0
TOTAL_CAP = 2700.0


def _execution_state(enabled: bool) -> None:
    if os.name != "nt":
        raise OSError("M438 supervisor requires Windows")
    flags = 0x80000001 if enabled else 0x80000000
    if not ctypes.windll.kernel32.SetThreadExecutionState(flags):
        raise ctypes.WinError()


def _kill_tree(pid: int) -> None:
    result = subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                            capture_output=True, text=True, timeout=30, check=False)
    if result.returncode:
        raise RuntimeError(f"taskkill failed for {pid}: {(result.stdout + result.stderr).strip()}")


def _hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _checkpoint(data: dict) -> None:
    temp = VAULT / "M-438_collection_manifest.json.tmp"
    temp.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    temp.replace(VAULT / "M-438_collection_manifest.json")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="validate frozen paths/caps without launching workers")
    args = parser.parse_args(argv)
    if args.preflight:
        if not WORKER.is_file() or BATCH_CAP <= 0 or TOTAL_CAP <= 0:
            raise RuntimeError("M438 supervisor configuration is invalid")
        print(json.dumps({"status": "PREFLIGHT_PASS", "policies": list(POLICIES),
                          "batch_cap_seconds": BATCH_CAP, "total_cap_seconds": TOTAL_CAP}, sort_keys=True))
        return 0
    started = time.monotonic()
    payload = {"collection_id": "M-438", "status": "running", "abort_reason": None,
               "seeds": [20267495, 20267496, 20267497, 20267498, 20267499],
               "policies": [], "batch_cap_seconds": BATCH_CAP, "total_cap_seconds": TOTAL_CAP,
               "worker_sha256": _hash(WORKER), "supervisor_sha256": _hash(Path(__file__).resolve()),
               "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
               "usage": "public position-source feasibility only; no action/value/strength analysis"}
    _checkpoint(payload)
    _execution_state(True)
    proc = None
    try:
        for policy in POLICIES:
            remaining = started + TOTAL_CAP - time.monotonic()
            if remaining <= 0:
                payload["abort_reason"] = "total_wall_cap"
                break
            proc = subprocess.Popen([sys.executable, str(WORKER), "--policy", policy], cwd=REPO,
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
                payload["abort_reason"] = f"policy_timeout:{policy}"
                payload["policies"].append({"policy_id": policy, "status": "timeout"})
                break
            manifest_path = VAULT / f"M-438_{policy}_manifest.json"
            record = {"policy_id": policy, "status": "missing_manifest"}
            if manifest_path.exists():
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                record = {"policy_id": policy, "status": manifest.get("status"),
                          "games_completed": manifest.get("games_completed"),
                          "elapsed_seconds": manifest.get("elapsed_seconds"),
                          "trace_sha256": manifest.get("trace_sha256")}
            payload["policies"].append(record)
            if proc.returncode != 0 or record["status"] != "complete":
                payload["abort_reason"] = f"policy_failed:{policy}:exit_{proc.returncode}"
                break
            proc = None
            payload["elapsed_seconds"] = round(time.monotonic() - started, 3)
            _checkpoint(payload)
        if len(payload["policies"]) == len(POLICIES) and all(p["status"] == "complete" for p in payload["policies"]):
            payload["status"] = "complete"
        else:
            payload["status"] = "incomplete"
            payload["abort_reason"] = payload["abort_reason"] or "incomplete_policy_set"
        payload["elapsed_seconds"] = round(time.monotonic() - started, 3)
        _checkpoint(payload)
        print(json.dumps({"status": payload["status"], "elapsed_seconds": payload["elapsed_seconds"],
                          "policies_completed": sum(p["status"] == "complete" for p in payload["policies"]),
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
