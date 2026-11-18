"""Parent-enforced process deadline for M683 root evaluations."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path
from typing import Sequence


def _atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def _kill_process_tree(process: subprocess.Popen) -> None:
    if os.name == "nt" and process.poll() is None:
        try:
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
                timeout=5,
            )
        except (OSError, subprocess.TimeoutExpired):
            pass
    if process.poll() is None:
        process.kill()
    process.wait(timeout=5)


def run_bounded_worker(
    command: Sequence[str],
    *,
    timeout_seconds: float,
    cwd: str | Path,
    log_path: str | Path,
    status_path: str | Path,
    memory_limit_bytes: int | None = None,
) -> dict:
    """Run one worker, kill its process tree at the deadline, and persist status."""
    if timeout_seconds <= 0:
        raise ValueError("worker deadline must be positive")
    if memory_limit_bytes is not None and memory_limit_bytes <= 0:
        raise ValueError("worker memory limit must be positive")
    argv = tuple(str(part) for part in command)
    if not argv:
        raise ValueError("worker command cannot be empty")
    log = Path(log_path)
    status = Path(status_path)
    if log.exists() or status.exists():
        raise FileExistsError("refusing to overwrite M683 worker artifacts")

    started = time.monotonic()
    creationflags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    try:
        process = subprocess.Popen(
            argv,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=False,
            creationflags=creationflags,
        )
    except OSError as exc:
        payload = {
            "status": "LAUNCH_FAILURE",
            "failure": f"{type(exc).__name__}: {exc}",
            "command_sha256": hashlib.sha256("\0".join(argv).encode()).hexdigest(),
            "elapsed_seconds": time.monotonic() - started,
            "worker_exited": True,
        }
        _atomic_json(status, payload)
        log.write_text("", encoding="utf-8")
        return payload

    stop_reason = None
    deadline = started + timeout_seconds
    if memory_limit_bytes is not None:
        import psutil

    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            stop_reason = "TIMEOUT"
            break
        try:
            output, _ = process.communicate(timeout=min(0.1, remaining))
            break
        except subprocess.TimeoutExpired:
            if memory_limit_bytes is not None:
                try:
                    worker = psutil.Process(process.pid)
                    rss = worker.memory_info().rss + sum(
                        child.memory_info().rss
                        for child in worker.children(recursive=True)
                    )
                except psutil.NoSuchProcess:
                    rss = 0
                if rss > memory_limit_bytes:
                    stop_reason = "MEMORY_CAP"
                    break

    if stop_reason is not None:
        _kill_process_tree(process)
        output, _ = process.communicate()

    elapsed = time.monotonic() - started
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_bytes(output or b"")
    payload = {
        "status": stop_reason or (
            "COMPLETE" if process.returncode == 0 else "WORKER_FAILURE"
        ),
        "command_sha256": hashlib.sha256("\0".join(argv).encode()).hexdigest(),
        "elapsed_seconds": elapsed,
        "timeout_seconds": timeout_seconds,
        "return_code": process.returncode,
        "worker_pid": process.pid,
        "worker_exited": process.poll() is not None,
        "log_sha256": hashlib.sha256(output or b"").hexdigest(),
    }
    _atomic_json(status, payload)
    if process.poll() is None:
        raise AssertionError("M683 worker remained alive after terminal status")
    return payload
