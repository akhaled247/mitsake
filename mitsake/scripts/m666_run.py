"""One-shot, hash-checked execution of the frozen M666 control and treatment."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FREEZE = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-666_implementation_freeze_retry1.json"
EXECUTION = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-666_execution.json"
LOG_DIR = ROOT / "ai-vault-scrabble/AI_Vault/experiments/bench-external"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(records: list[dict]) -> None:
    for item in records:
        path = ROOT / item["path"]
        if not path.is_file() or digest(path) != item["sha256"]:
            raise RuntimeError(f"frozen input mismatch: {item['path']}")


def kill_tree(pid: int) -> None:
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, check=False)


def main() -> int:
    if EXECUTION.exists():
        raise FileExistsError(f"refusing to repeat M666: {EXECUTION}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("status") != "CORRECTED_FROZEN_BEFORE_OUTCOME_ACCESS":
        raise RuntimeError("M666 retry1 freeze is not active")
    verify(freeze["source_hashes"])
    verify(freeze["runtime_hashes"])
    for arm in ("control", "treatment"):
        command = freeze["commands"][arm]
        for flag in ("--json-out", "--turn-jsonl-out"):
            output = Path(command[command.index(flag) + 1])
            if output.exists():
                raise FileExistsError(f"refusing to overwrite M666 output: {output}")
    for arm in ("control", "treatment"):
        log = LOG_DIR / f"M-666_{arm}_20296028_40games.stdout.log"
        if log.exists():
            raise FileExistsError(f"refusing to overwrite M666 log: {log}")
    if not LOG_DIR.is_dir():
        raise FileNotFoundError(LOG_DIR)

    started = time.monotonic()
    results = []
    for arm in ("control", "treatment"):
        remaining = float(freeze["combined_wall_cap_seconds"]) - (time.monotonic() - started)
        if remaining <= 0:
            break
        log = LOG_DIR / f"M-666_{arm}_20296028_40games.stdout.log"
        flags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        with log.open("x", encoding="utf-8") as stream:
            proc = subprocess.Popen(
                freeze["commands"][arm], cwd=ROOT, stdout=stream,
                stderr=subprocess.STDOUT, creationflags=flags,
            )
            try:
                returncode = proc.wait(timeout=remaining)
                timed_out = False
            except subprocess.TimeoutExpired:
                kill_tree(proc.pid)
                proc.wait()
                returncode = None
                timed_out = True
        results.append({"arm": arm, "returncode": returncode, "timed_out": timed_out, "log": log.relative_to(ROOT).as_posix()})
        if timed_out or returncode != 0:
            break
    complete = len(results) == 2 and all(row["returncode"] == 0 and not row["timed_out"] for row in results)
    payload = {
        "experiment_id": "M-666",
        "status": "BOTH_PANELS_EXECUTED_AWAITING_FROZEN_AUDIT" if complete else "INCOMPLETE_SEED_BLOCK_RETIRED",
        "elapsed_seconds": time.monotonic() - started,
        "arms": results,
        "outcomes_read_by_runner": False,
    }
    EXECUTION.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
