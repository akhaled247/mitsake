import inspect
import os
import sys
from pathlib import Path

from scripts import m401_fresh_trace_analysis as runner
from scripts import m401_protected_worker as worker
from scripts.m401_variable_pool_method import holdout_call_count, paired_lower_bound, select_finalist
from scripts.m391_execution_watchdog import _run_bounded


def test_paired_gate_requires_twelve_shared_worlds():
    assert paired_lower_bound([10] * 12, [0] * 12)[0] > 0
    assert paired_lower_bound([0] * 12, [0] * 12)[0] == 0
    try:
        paired_lower_bound([1] * 6, [0] * 6)
    except ValueError:
        pass
    else:
        raise AssertionError("six-world comparison must be rejected")


def test_gate_rejects_noisy_static_winner_and_accepts_clear_winner():
    noisy = [[0] * 12, [10] + [0] * 11]
    static, gated, count = select_finalist(noisy)
    assert static == 1 and gated == 0 and count == 0
    clear = [[0] * 12, [10] * 12]
    static, gated, count = select_finalist(clear)
    assert static == 1 and gated == 1 and count == 1


def test_variable_candidate_pool_has_exact_shared_holdout_budget():
    assert holdout_call_count(20) == 1280
    assert holdout_call_count(32) == 2048
    assert holdout_call_count(48) == 3072
    try:
        holdout_call_count(19)
    except ValueError:
        pass
    else:
        raise AssertionError("under-20 pool must be marked ineligible")


def test_runner_uses_fresh_m401_data_and_worker():
    assert runner.SEEDS == tuple(range(20267060, 20267100))
    assert runner.EXPECTED_TRACE == "M-401-observation"
    assert runner.WORKER.name == "m401_protected_worker.py"
    assert worker._seed("holdout", {"seed": 1, "game_index": 0, "turn_index": 1}) != 0
    assert "M401:" in inspect.getsource(worker._seed)
    assert "m401_variable_pool_method" in inspect.getsource(worker)


def test_worker_process_timeout_reaps(tmp_path: Path):
    r = _run_bounded([sys.executable, "-c", "import time;time.sleep(3)"],
                     timeout_seconds=.15, cwd=tmp_path, env=os.environ.copy())
    assert r["status"] == "timeout" and r["reaped"] and r["kill_reap_seconds"] < 5
