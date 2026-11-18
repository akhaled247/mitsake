"""Reconcile an interrupted M729 collector without retrying any panel or seed."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
import time
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scrabble_engine.research_supervisor import pid_is_alive, reconcile_stale_worker


def atomic_json(path: Path, value: dict) -> None:
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent,
            prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temp_path = Path(handle.name)
            json.dump(value, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def reconcile(manifest_path: Path, *, stale_after_seconds: float = 30.0) -> dict:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("experiment") != "M729":
        raise ValueError("not an M729 collection manifest")
    if manifest.get("status") != "RUNNING":
        return manifest
    now = time.monotonic()
    heartbeat = float(manifest.get("heartbeat_monotonic", 0.0))
    collector_live = pid_is_alive(int(manifest.get("collector_pid", -1)))
    if collector_live or now - heartbeat <= stale_after_seconds:
        manifest["reconcile_result"] = "collector still live or heartbeat not stale; no change"
        return manifest

    active_workers = []
    for row in manifest.get("arms", []):
        if row.get("status") != "RUNNING":
            continue
        state_path = Path(row["worker_state_path"])
        if not state_path.is_file():
            row.update(status="INTERRUPTED", worker_status="MISSING_STATE")
            continue
        worker = reconcile_stale_worker(
            state_path, stale_after_seconds=stale_after_seconds,
        )
        row["worker_status"] = worker.get("status")
        row["worker_state_sha256"] = hashlib.sha256(state_path.read_bytes()).hexdigest()
        if worker.get("status") in {"STARTING", "RUNNING"}:
            active_workers.append(row.get("arm"))
        else:
            row["status"] = "INTERRUPTED"
    manifest.update(
        status="RUNNING" if active_workers else "INTERRUPTED",
        reconcile_result=("supervised worker remains active; do not relaunch" if active_workers
                          else "collector ended before all panels; collection retired; do not relaunch"),
        reconciled_at_monotonic=now,
    )
    if not active_workers:
        for row in manifest.get("arms", []):
            if row.get("status") == "NOT_STARTED":
                row["status"] = "RETIRED_NOT_STARTED"
    atomic_json(manifest_path, manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--stale-after-seconds", type=float, default=30.0)
    args = parser.parse_args()
    result = reconcile(args.manifest, stale_after_seconds=args.stale_after_seconds)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
