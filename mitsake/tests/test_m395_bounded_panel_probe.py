import os
import subprocess
import sys
from pathlib import Path
from scripts.m395_bounded_panel_probe import run_bounded_game

def test_bounded_game_kills_and_reaps_timeout(tmp_path: Path):
    progress=tmp_path/'progress.jsonl'; trace=tmp_path/'trace.jsonl'
    result=run_bounded_game([sys.executable,'-c','import time; time.sleep(10)'],cwd=tmp_path,
        env=os.environ.copy(),trace=trace,progress=progress,timeout_seconds=0.2,kill_reap_seconds=2)
    assert result['status']=='timeout'
    assert result['reaped'] is True
    assert result['kill_reap_seconds']<2
    assert progress.exists()

def test_bounded_game_records_completion_and_trace_growth(tmp_path: Path):
    progress=tmp_path/'progress.jsonl';trace=tmp_path/'trace.jsonl'
    code="from pathlib import Path; import time; Path('trace.jsonl').write_text('row\\n'); print('game 1/1 seed=7 spread=1 wall=0.1s',flush=True)"
    result=run_bounded_game([sys.executable,'-u','-c',code],cwd=tmp_path,env=os.environ.copy(),
        trace=trace,progress=progress,timeout_seconds=2)
    assert result['status']=='complete'
    assert result['completed_line'].startswith('game 1/1 ')
    assert result['trace_bytes']>0
    events=[__import__('json').loads(x) for x in progress.read_text(encoding='utf-8').splitlines()]
    assert any(x['kind']=='trace_growth' for x in events)
