"""Run a frozen corpus collector with an outer Windows wall-time guard.

The wrapper prevents idle system sleep while a long collection is active and
terminates the launched process tree if the registered wall budget expires.
"""
from __future__ import annotations

import argparse
import ctypes
import os
import subprocess
import sys
from typing import Sequence

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001


def _execution_state(enabled: bool) -> None:
    if os.name != "nt":
        raise OSError("M435 supervisor requires Windows")
    flags = ES_CONTINUOUS | ES_SYSTEM_REQUIRED if enabled else ES_CONTINUOUS
    result = ctypes.windll.kernel32.SetThreadExecutionState(flags)
    if not result:
        raise ctypes.WinError()


def _kill_tree(pid: int) -> None:
    result = subprocess.run(
        ["taskkill", "/PID", str(pid), "/T", "/F"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if result.returncode != 0:
        detail = (result.stdout + result.stderr).strip()
        raise RuntimeError(f"taskkill failed for collector PID {pid}: {detail}")


def run(command: Sequence[str], timeout_seconds: float) -> int:
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    if not command:
        raise ValueError("collector command is required")
    _execution_state(True)
    process: subprocess.Popen[str] | None = None
    try:
        process = subprocess.Popen(
            list(command),
            cwd=PathRoot,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        )
        try:
            output, _ = process.communicate(timeout=timeout_seconds)
        except subprocess.TimeoutExpired:
            _kill_tree(process.pid)
            output, _ = process.communicate(timeout=30)
            if output:
                sys.stdout.write(output)
            print(f"M435_SUPERVISOR_TIMEOUT pid={process.pid} seconds={timeout_seconds}", file=sys.stderr)
            return 124
        if output:
            sys.stdout.write(output)
        return int(process.returncode)
    except KeyboardInterrupt:
        if process is not None and process.poll() is None:
            _kill_tree(process.pid)
            process.communicate(timeout=30)
        return 130
    finally:
        _execution_state(False)


PathRoot = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout-seconds", type=float, required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    command = list(args.command)
    if command and command[0] == "--":
        command.pop(0)
    if not command:
        parser.error("provide a collector command after --")
    return run(command, args.timeout_seconds)


if __name__ == "__main__":
    raise SystemExit(main())
