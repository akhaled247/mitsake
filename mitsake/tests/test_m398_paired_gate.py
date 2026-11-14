import os
import sys
from pathlib import Path
from scripts import m398_reused_trace_analysis as runner
from scripts.m398_paired_gate_method import paired_lower_bound, select_finalist
from scripts import m398_protected_worker as worker
from scripts.m391_execution_watchdog import _run_bounded

def test_paired_gate_rejects_clear_noisy_or_losing_challenger():
    assert paired_lower_bound([10]*6,[0]*6)[0] > 0
    assert paired_lower_bound([0]*6,[0]*6)[0] == 0
    assert paired_lower_bound([1,0,1,0,1,0],[0,0,0,0,0,0])[0] < 0

def test_gate_preserves_incumbent_when_static_winner_is_not_supported():
    samples=[[0]*6,[1,0,1,0,1,0],[0]*6,[0]*6]
    static, gated, passed=select_finalist(samples)
    assert static==1 and gated==0 and passed==0

def test_gate_accepts_reliably_better_challenger():
    samples=[[0]*6,[10]*6,[2]*6,[1]*6]
    static, gated, passed=select_finalist(samples)
    assert static==1 and gated==1 and passed==3

def test_discovery_and_holdout_stream_labels_are_m398():
    source=__import__('inspect').getsource(worker._seed)
    assert 'M398:' in source and 'M397:' not in source

def test_runner_uses_audited_m396_trace_and_new_rng_namespace():
    assert runner.SEEDS == tuple(range(20266940,20266980))
    assert runner.EXPECTED_TRACE == 'M-396-observation'
    assert '3980001' in __import__('inspect').getsource(runner.run)
    assert runner.WORKER.name == 'm398_protected_worker.py'

def test_worker_has_hard_process_timeout(tmp_path:Path):
    r=_run_bounded([sys.executable,'-c','import time;time.sleep(3)'],timeout_seconds=.15,cwd=tmp_path,env=os.environ.copy())
    assert r['status']=='timeout' and r['reaped'] and r['kill_reap_seconds']<5
