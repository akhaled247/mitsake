"""M841 parent-enforced child deadline and durable lifecycle event logger."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Sequence

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RUN = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-841_process_logs"


def _event(stream, event: str, **fields) -> None:
    row = {"monotonic_ns": time.monotonic_ns(), "event": event, **fields}
    stream.write(json.dumps(row, sort_keys=True) + "\n")
    stream.flush()


def supervise(
    command: Sequence[str],
    *,
    cwd: str | Path,
    log_dir: str | Path,
    timeout_seconds: float,
    poll_interval: float = 0.01,
    terminate_grace_seconds: float = 0.1,
) -> dict:
    if not command or timeout_seconds <= 0 or poll_interval <= 0:
        raise ValueError("command, timeout, and poll interval must be positive")
    directory = Path(log_dir)
    directory.mkdir(parents=True, exist_ok=True)
    stdout_path = directory / "stdout.log"
    stderr_path = directory / "stderr.log"
    events_path = directory / "lifecycle.jsonl"
    started = time.monotonic()
    with events_path.open("w", encoding="utf-8", newline="\n") as events:
        with stdout_path.open("wb", buffering=0) as stdout, stderr_path.open(
            "wb", buffering=0
        ) as stderr:
            child = subprocess.Popen(
                list(command),
                cwd=str(cwd),
                stdin=subprocess.DEVNULL,
                stdout=stdout,
                stderr=stderr,
                shell=False,
            )
            _event(events, "START", pid=child.pid, command=list(command), cwd=str(Path(cwd).resolve()))
            deadline = started + timeout_seconds
            next_poll = started
            while True:
                return_code = child.poll()
                now = time.monotonic()
                if return_code is not None:
                    elapsed = now - started
                    _event(events, "EXIT", exit_code=return_code, elapsed_seconds=elapsed)
                    return {
                        "timed_out": False,
                        "exit_code": return_code,
                        "elapsed_seconds": elapsed,
                        "pid": child.pid,
                        "stdout_path": str(stdout_path),
                        "stderr_path": str(stderr_path),
                        "events_path": str(events_path),
                    }
                if now >= deadline:
                    _event(events, "DEADLINE", elapsed_seconds=now - started)
                    child.terminate()
                    try:
                        return_code = child.wait(timeout=terminate_grace_seconds)
                        terminal_event = "TIMEOUT_TERMINATED"
                    except subprocess.TimeoutExpired:
                        child.kill()
                        return_code = child.wait()
                        terminal_event = "TIMEOUT_KILLED"
                    elapsed = time.monotonic() - started
                    _event(events, terminal_event, exit_code=return_code, elapsed_seconds=elapsed)
                    return {
                        "timed_out": True,
                        "exit_code": return_code,
                        "elapsed_seconds": elapsed,
                        "pid": child.pid,
                        "child_reaped": child.poll() is not None,
                        "stdout_path": str(stdout_path),
                        "stderr_path": str(stderr_path),
                        "events_path": str(events_path),
                    }
                if now >= next_poll:
                    _event(events, "POLL", elapsed_seconds=now - started, child_running=True)
                    next_poll = now + poll_interval
                time.sleep(min(poll_interval, max(0.0, deadline - now)))


def run_controls(output_dir: str | Path) -> dict:
    root = Path(output_dir)
    fast = supervise(
        [sys.executable, "-u", "-c",
         "import sys; print('FAST_STDOUT', flush=True); print('FAST_STDERR', file=sys.stderr, flush=True)"],
        cwd=ROOT,
        log_dir=root / "fast",
        timeout_seconds=2.0,
    )
    blocked = supervise(
        [sys.executable, "-u", "-c",
         "import time; print('BLOCKED_START', flush=True); time.sleep(10)"],
        cwd=ROOT,
        log_dir=root / "blocked",
        timeout_seconds=1.0,
    )
    fast_out = Path(fast["stdout_path"]).read_text(encoding="utf-8")
    fast_err = Path(fast["stderr_path"]).read_text(encoding="utf-8")
    blocked_out = Path(blocked["stdout_path"]).read_text(encoding="utf-8")
    blocked_events = [
        json.loads(line)
        for line in Path(blocked["events_path"]).read_text(encoding="utf-8").splitlines()
    ]
    checks = {
        "fast_exited_zero": not fast["timed_out"] and fast["exit_code"] == 0,
        "fast_stdout_durable": fast_out == "FAST_STDOUT\n",
        "fast_stderr_durable": fast_err == "FAST_STDERR\n",
        "blocked_timed_out": blocked["timed_out"],
        "blocked_progress_durable": blocked_out == "BLOCKED_START\n",
        "blocked_terminal_event": blocked_events[-1]["event"].startswith("TIMEOUT_"),
        "blocked_child_reaped": blocked.get("child_reaped", False),
        "blocked_wall_under_2s": blocked["elapsed_seconds"] <= 2.0,
    }
    return {
        "experiment_id": "M-841",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "fast": fast,
        "blocked": blocked,
        "no_seeds": True,
        "no_nwl23": True,
        "no_macondo": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-841_preflight.json",
    )
    args = parser.parse_args()
    if not args.preflight:
        parser.error("M841 exposes only its registered --preflight synthetic controls")
    result = run_controls(args.output.parent / "children")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
