"""Fail-closed M732 interruption repair; never relaunches an arm or seed."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
JOURNAL = EXP / "M-732_collection_events.jsonl"
MANIFEST = EXP / "M-732_collection_manifest.json"
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.research_fileio import atomic_write_json
from scrabble_engine.research_supervisor import pid_is_alive


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def kill_tree(pid: int) -> None:
    if pid <= 0 or not pid_is_alive(pid):
        return
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    else:
        try:
            os.kill(pid, 9)
        except ProcessLookupError:
            pass


def reconcile() -> dict:
    if MANIFEST.exists():
        raise RuntimeError("terminal M732 manifest already exists; do not reconcile or relaunch")
    if not JOURNAL.is_file():
        raise FileNotFoundError(JOURNAL)
    events = [json.loads(line) for line in JOURNAL.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not events or events[0].get("event") != "COLLECTION_STARTED":
        raise RuntimeError("M732 event journal has no valid start record")
    start = events[0]
    collector_pid = int(start["collector_pid"])
    if collector_pid != os.getpid() and pid_is_alive(collector_pid):
        raise RuntimeError(f"M732 collector pid {collector_pid} is still alive; leave its state untouched")
    plan = start.get("plan", [])
    supervisor_pids = {event.get("profile", "") + "/" + event.get("arm", ""): int(event["pid"])
                       for event in events if event.get("event") == "SUPERVISOR_PID"}
    terminal = {(event.get("profile"), event.get("arm")): event
                for event in events if event.get("event") == "ARM_TERMINAL"}
    rows = []
    for item in plan:
        key = (item["profile"], item["arm"])
        completed = terminal.get(key)
        if completed and completed.get("status") == "COMPLETE":
            rows.append({**item, "status": "COMPLETE", "reconciled_from_journal": True,
                         "artifact_hashes": completed.get("artifact_hashes", {})})
            continue
        pid = supervisor_pids.get(key[0] + "/" + key[1])
        if pid:
            kill_tree(pid)
        state_path = Path(item["worker_state_path"])
        worker = {}
        if state_path.is_file():
            try:
                worker = json.loads(state_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                worker = {"status": "UNREADABLE"}
            worker_pid = int(worker.get("pid", -1))
            if worker_pid > 0:
                kill_tree(worker_pid)
            if worker.get("status") in {"STARTING", "RUNNING"}:
                worker.update(status="INTERRUPTED", interruption_reason="collector interrupted; M732 is one-shot")
                atomic_write_json(state_path, worker)
        rows.append({**item, "status": "INTERRUPTED" if worker or pid else "RETIRED_NOT_STARTED",
                     "worker_state": worker, "reconciled_from_journal": True})
    with JOURNAL.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps({"experiment": "M732", "event": "RECONCILED_INCOMPLETE",
                                 "utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                 "collector_pid": collector_pid}, sort_keys=True, separators=(",", ":")) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    result = {"experiment": "M732", "status": "INTERRUPTED", "failure": "collector exited without terminal manifest",
              "events_path": str(JOURNAL), "events_sha256": sha(JOURNAL),
              "implementation_freeze_sha256": start.get("freeze_sha256"),
              "seed_reservation_sha256": start.get("reservation_sha256"),
              "arms": rows, "all_reserved_seeds_retired": True, "analysis_allowed": False,
              "reconcile_result": "one-shot collection reconciled; do not relaunch or analyze"}
    with MANIFEST.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-collector-stopped", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(reconcile(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
