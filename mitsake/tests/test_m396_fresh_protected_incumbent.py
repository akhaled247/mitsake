import os
import sys

from scripts import m396_fresh_protected_incumbent as m396
from scripts.m391_execution_watchdog import _run_bounded


def test_m396_uses_exact_registered_fresh_seed_block():
    assert m396.SEEDS == tuple(range(20266940, 20266980))


def test_m396_worker_has_separate_hard_timeout_kill_path(tmp_path):
    result = _run_bounded(
        [sys.executable, "-c", "import time; time.sleep(3)"],
        timeout_seconds=0.15,
        cwd=tmp_path,
        env=os.environ.copy(),
    )
    assert result["status"] == "timeout"
    assert result["reaped"] is True
    assert result["kill_reap_seconds"] < 5.0



def test_m396_uses_registered_trace_and_bootstrap_namespace():
    assert m396.EXPECTED_TRACE == "M-396-observation"
    assert "3960001" in __import__("inspect").getsource(m396.run)
