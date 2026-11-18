import json
import os
import subprocess
import sys
import time
from pathlib import Path

from scrabble_engine.research_supervisor import pid_is_alive, reconcile_stale_worker, supervise_panel

ROOT = Path(__file__).resolve().parents[1]


def test_supervisor_persists_success_and_log_hash(tmp_path: Path):
    state_path = tmp_path / "worker.json"
    log_path = tmp_path / "worker.log"
    state = supervise_panel(
        [sys.executable, "-c", "print('panel complete')"], cwd=tmp_path,
        state_path=state_path, log_path=log_path, timeout_seconds=10,
        heartbeat_seconds=0.1,
    )

    assert state["status"] == "COMPLETE"
    assert state["exit_code"] == 0
    assert state["log_bytes"] > 0
    assert state["log_sha256"]
    assert json.loads(state_path.read_text(encoding="utf-8"))["status"] == "COMPLETE"


def test_supervisor_persists_nonzero_empty_output(tmp_path: Path):
    state = supervise_panel(
        [sys.executable, "-c", "raise SystemExit(73)"], cwd=tmp_path,
        state_path=tmp_path / "failed.json", log_path=tmp_path / "failed.log",
        timeout_seconds=10, heartbeat_seconds=0.1,
    )

    assert state["status"] == "FAILED"
    assert state["exit_code"] == 73
    assert state["log_bytes"] == 0


def test_supervisor_times_out_child_and_persists_terminal_state(tmp_path: Path):
    state = supervise_panel(
        [sys.executable, "-c", "import time; time.sleep(30)"], cwd=tmp_path,
        state_path=tmp_path / "timeout.json", log_path=tmp_path / "timeout.log",
        timeout_seconds=0.5, heartbeat_seconds=0.1, poll_seconds=0.05,
    )

    assert state["status"] == "TIMED_OUT"
    assert state["exit_code"] is not None


def test_reconcile_marks_stale_dead_worker_interrupted(tmp_path: Path):
    state_path = tmp_path / "stale.json"
    state_path.write_text(json.dumps({
        "status": "RUNNING", "pid": 12345,
        "heartbeat_monotonic": time.monotonic() - 60,
    }), encoding="utf-8")

    state = reconcile_stale_worker(
        state_path, stale_after_seconds=30, pid_alive=lambda _pid: False,
    )

    assert state["status"] == "INTERRUPTED"
    assert "heartbeat expired" in state["interruption_reason"]


def test_pid_liveness_check_is_non_signaling_for_current_process():
    assert pid_is_alive(os.getpid())


def test_generic_panel_runner_persists_fake_child_failure(tmp_path: Path):
    state_path = tmp_path / "cli-failed.json"
    log_path = tmp_path / "cli-failed.log"
    result = subprocess.run(
        [
            sys.executable, str(ROOT / "scripts" / "research_panel_runner.py"),
            "--state", str(state_path), "--log", str(log_path),
            "--timeout-seconds", "10", "--", sys.executable, "-c",
            "raise SystemExit(73)",
        ],
        cwd=ROOT, capture_output=True, text=True, timeout=20, check=False,
    )

    assert result.returncode == 1
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert state["status"] == "FAILED"
    assert state["exit_code"] == 73
    assert state["log_bytes"] == 0
    assert not list(tmp_path.glob(".*.tmp"))
