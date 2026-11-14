import sys
import time

from scripts.m391_execution_watchdog import _run_bounded


def test_watchdog_kills_and_reaps_child_process():
    started = time.perf_counter()
    result = _run_bounded(
        [sys.executable, "-c", "import time; time.sleep(5)"],
        timeout_seconds=0.2,
        cwd=None,
        env=__import__("os").environ.copy(),
    )
    assert result["status"] == "timeout"
    assert result["reaped"] is True
    assert result["kill_reap_seconds"] < 5.0
    assert time.perf_counter() - started < 5.5


def test_watchdog_collects_normal_worker_exit():
    result = _run_bounded(
        [sys.executable, "-c", "print('done')"],
        timeout_seconds=5.0,
        cwd=None,
        env=__import__("os").environ.copy(),
    )
    assert result["status"] == "exit"
    assert result["returncode"] == 0
    assert "done" in result["stdout"]
    assert result["reaped"] is True
