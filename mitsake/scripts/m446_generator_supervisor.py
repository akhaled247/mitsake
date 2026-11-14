"""External Windows process-tree watchdog for the frozen M446 source confirmation."""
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
WORKER = ROOT / "scripts" / "m446_endgame_generator_corpus.py"
FREEZE = VAULT / "M-446_implementation_freeze.json"
POLICIES = ("greedy", "equity", "mobility")
BATCH_CAP = 900.0
TOTAL_CAP = 2700.0


def _execution_state(enabled: bool) -> None:
    if os.name != "nt":
        raise OSError("M446 supervisor requires Windows")
    if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000001 if enabled else 0x80000000):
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


def _verify_freeze() -> dict:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if (frozen.get("experiment_id") != "M-446" or
            frozen.get("seeds") != list(range(20267535, 20267565)) or
            frozen.get("policies") != list(POLICIES) or
            frozen.get("batch_cap_seconds") != BATCH_CAP or
            frozen.get("total_cap_seconds") != TOTAL_CAP):
        raise RuntimeError("M446 freeze metadata mismatch")
    for item in frozen.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or _hash(path) != item["sha256"]:
            raise RuntimeError(f"M446 frozen input mismatch: {item['path']}")
    if not frozen.get("files"):
        raise RuntimeError("M446 freeze has no files")
    return frozen


def _checkpoint(data: dict) -> None:
    temp = VAULT / "M-446_collection_manifest.json.tmp"
    temp.write_text(json.dumps(data, indent=2, sort_keys=True), encoding="utf-8")
    temp.replace(VAULT / "M-446_collection_manifest.json")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true")
    args = parser.parse_args(argv)
    if args.preflight:
        if not WORKER.is_file() or BATCH_CAP <= 0 or TOTAL_CAP <= 0:
            raise RuntimeError("M446 supervisor configuration invalid")
        frozen = _verify_freeze()
        outputs = [VAULT / name for name in (
            "M-446_collection_manifest.json", "M-446_greedy.jsonl", "M-446_greedy_manifest.json",
            "M-446_equity.jsonl", "M-446_equity_manifest.json", "M-446_mobility.jsonl",
            "M-446_mobility_manifest.json", "M-446_public_audit.json")]
        if any(path.exists() for path in outputs):
            raise RuntimeError("M446 output path already exists; refuse launch")
        print(json.dumps({"status": "PREFLIGHT_PASS", "policies": POLICIES,
                          "batch_cap_seconds": BATCH_CAP, "total_cap_seconds": TOTAL_CAP,
                          "frozen_files": len(frozen["files"])}))
        return 0
    frozen = _verify_freeze()
    started = time.monotonic()
    payload = {"collection_id": "M-446", "status": "running", "abort_reason": None,
               "seeds": list(range(20267535, 20267565)), "policies": [],
               "batch_cap_seconds": BATCH_CAP, "total_cap_seconds": TOTAL_CAP,
               "freeze_sha256": _hash(FREEZE),
               "worker_sha256": _hash(WORKER), "supervisor_sha256": _hash(Path(__file__).resolve()),
               "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
               "usage": "public source confirmation only; no actions/values/outcomes/strength analysis"}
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
            manifest_path = VAULT / f"M-446_{policy}_manifest.json"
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
