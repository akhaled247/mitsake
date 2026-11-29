import json
import sys

from scripts.m841_process_watchdog import supervise


def test_m841_fast_child_logs_both_streams_and_exits(tmp_path):
    result = supervise(
        [sys.executable, "-u", "-c",
         "import sys; print('out', flush=True); print('err', file=sys.stderr, flush=True)"],
        cwd=tmp_path,
        log_dir=tmp_path / "fast",
        timeout_seconds=2.0,
    )
    assert result["timed_out"] is False
    assert result["exit_code"] == 0
    assert (tmp_path / "fast" / "stdout.log").read_text() == "out\n"
    assert (tmp_path / "fast" / "stderr.log").read_text() == "err\n"
    events = [json.loads(x) for x in (tmp_path / "fast" / "lifecycle.jsonl").read_text().splitlines()]
    assert events[0]["event"] == "START"
    assert events[-1]["event"] == "EXIT"


def test_m841_blocked_child_is_terminated_reaped_and_keeps_progress(tmp_path):
    result = supervise(
        [sys.executable, "-u", "-c",
         "import time; print('entered', flush=True); time.sleep(10)"],
        cwd=tmp_path,
        log_dir=tmp_path / "blocked",
        timeout_seconds=1.0,
    )
    assert result["timed_out"] is True
    assert result["child_reaped"] is True
    assert result["elapsed_seconds"] < 2.0
    assert (tmp_path / "blocked" / "stdout.log").read_text() == "entered\n"
    events = [json.loads(x) for x in (tmp_path / "blocked" / "lifecycle.jsonl").read_text().splitlines()]
    assert events[0]["event"] == "START"
    assert any(event["event"] == "DEADLINE" for event in events)
    assert events[-1]["event"].startswith("TIMEOUT_")
