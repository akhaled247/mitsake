"""Durable, one-shot subprocess supervision for research panels.

This module records worker state separately from panel output. It never retries a
failed panel and never reuses a worker's seed range.
"""

from __future__ import annotations

import hashlib
import ctypes
import json
import os
import signal
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Sequence
from .research_fileio import atomic_write_json


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _atomic_json(path: Path, value: dict) -> None:
    atomic_write_json(path, value)


def _terminate_tree(proc: subprocess.Popen[bytes]) -> None:
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False,
        )
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def pid_is_alive(pid: int) -> bool:
    """Check PID liveness without sending a signal (especially on Windows)."""
    if pid <= 0:
        return False
    if os.name == "nt":
        from ctypes import wintypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        open_process = kernel32.OpenProcess
        open_process.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        open_process.restype = wintypes.HANDLE
        get_exit_code = kernel32.GetExitCodeProcess
        get_exit_code.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
        get_exit_code.restype = wintypes.BOOL
        close_handle = kernel32.CloseHandle
        close_handle.argtypes = (wintypes.HANDLE,)
        close_handle.restype = wintypes.BOOL

        handle = open_process(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return ctypes.get_last_error() == 5  # access denied: conservatively assume alive
        try:
            exit_code = wintypes.DWORD()
            if not get_exit_code(handle, ctypes.byref(exit_code)):
                return True
            return exit_code.value == 259  # STILL_ACTIVE
        finally:
            close_handle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def reconcile_stale_worker(
    state_path: Path,
    *,
    stale_after_seconds: float,
    pid_alive: Callable[[int], bool] = pid_is_alive,
    now: float | None = None,
) -> dict:
    """Mark a dead worker interrupted after its heartbeat expires; never retry it."""
    state = json.loads(state_path.read_text(encoding="utf-8"))
    if state.get("status") not in {"STARTING", "RUNNING"}:
        return state
    heartbeat = float(state["heartbeat_monotonic"])
    current = time.monotonic() if now is None else now
    if current - heartbeat <= stale_after_seconds or pid_alive(int(state.get("pid", -1))):
        return state
    state.update(status="INTERRUPTED", updated_at_utc=_utc_now(),
                 interruption_reason="heartbeat expired and worker process is absent")
    _atomic_json(state_path, state)
    return state


def supervise_panel(
    command: Sequence[str],
    *,
    cwd: Path,
    state_path: Path,
    log_path: Path,
    timeout_seconds: float,
    env: dict[str, str] | None = None,
    heartbeat_seconds: float = 5.0,
    poll_seconds: float = 0.2,
) -> dict:
    """Run one panel child with atomic heartbeats and a durable terminal status."""
    if not command or timeout_seconds <= 0 or heartbeat_seconds <= 0 or poll_seconds <= 0:
        raise ValueError("command and all timing values must be positive")
    if state_path.exists() or log_path.exists():
        raise FileExistsError("supervisor state and log paths must be fresh")

    state = {
        "status": "STARTING", "command": list(command), "cwd": str(cwd.resolve()),
        "started_at_utc": _utc_now(), "updated_at_utc": _utc_now(),
        "heartbeat_monotonic": time.monotonic(), "timeout_seconds": timeout_seconds,
    }
    _atomic_json(state_path, state)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    proc: subprocess.Popen[bytes] | None = None
    start = time.monotonic()
    try:
        with log_path.open("xb") as log:
            proc = subprocess.Popen(
                list(command), cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT,
                creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0),
                start_new_session=(os.name != "nt"),
            )
            state.update(status="RUNNING", pid=proc.pid, updated_at_utc=_utc_now(),
                         heartbeat_monotonic=time.monotonic())
            _atomic_json(state_path, state)
            next_heartbeat = time.monotonic() + heartbeat_seconds
            timed_out = False
            while True:
                code = proc.poll()
                current = time.monotonic()
                if code is not None:
                    break
                if current - start >= timeout_seconds:
                    timed_out = True
                    _terminate_tree(proc)
                    code = proc.returncode
                    break
                if current >= next_heartbeat:
                    state.update(updated_at_utc=_utc_now(), heartbeat_monotonic=current)
                    _atomic_json(state_path, state)
                    next_heartbeat = current + heartbeat_seconds
                time.sleep(poll_seconds)
        log_hash = hashlib.sha256(log_path.read_bytes()).hexdigest()
        state.update(
            status="TIMED_OUT" if timed_out else ("COMPLETE" if code == 0 else "FAILED"),
            exit_code=code, elapsed_seconds=time.monotonic() - start,
            log_bytes=log_path.stat().st_size, log_sha256=log_hash,
            updated_at_utc=_utc_now(), heartbeat_monotonic=time.monotonic(),
        )
        _atomic_json(state_path, state)
        return state
    except BaseException as error:
        if proc is not None and proc.poll() is None:
            _terminate_tree(proc)
        state.update(status="INTERRUPTED", updated_at_utc=_utc_now(),
                     interruption_reason=f"{type(error).__name__}: {error}")
        _atomic_json(state_path, state)
        raise
