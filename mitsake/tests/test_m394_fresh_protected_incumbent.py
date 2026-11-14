import os
import sys

from scripts import m394_fresh_protected_incumbent as m394
from scripts.m391_execution_watchdog import _run_bounded


def test_m394_uses_exact_registered_fresh_seed_block():
    assert m394.SEEDS == tuple(range(20266899, 20266939))


def test_m394_worker_has_separate_hard_timeout_kill_path(tmp_path):
    result = _run_bounded(
        [sys.executable, "-c", "import time; time.sleep(3)"],
        timeout_seconds=0.15,
        cwd=tmp_path,
        env=os.environ.copy(),
    )
    assert result["status"] == "timeout"
    assert result["reaped"] is True
    assert result["kill_reap_seconds"] < 5.0
