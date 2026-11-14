import ctypes
import os
import subprocess
import sys
import time
from pathlib import Path
from scripts.m396_watchdog import run_bounded_panel

def _pid_exists(pid:int)->bool:
    if os.name=='nt':
        h=ctypes.windll.kernel32.OpenProcess(0x1000,False,pid)
        if h:
            ctypes.windll.kernel32.CloseHandle(h);return True
        return False
    try:os.kill(pid,0);return True
    except ProcessLookupError:return False

def test_multi_game_watchdog_accepts_sequential_completion_and_trace(tmp_path:Path):
 trace=tmp_path/'trace';progress=tmp_path/'progress'
 code="from pathlib import Path; import time; Path('trace').write_text('r\\n'); print('game 1/2 seed=1',flush=True); time.sleep(.15); print('game 2/2 seed=2',flush=True)"
 r=run_bounded_panel([sys.executable,'-u','-c',code],cwd=tmp_path,env=os.environ.copy(),trace=trace,progress=progress,games=2,per_game_timeout=1,whole_timeout=3)
 assert r['status']=='complete' and r['completed_games']==2 and r['reaped']

def test_multi_game_watchdog_kills_and_reaps_stalled_process(tmp_path:Path):
 trace=tmp_path/'trace';progress=tmp_path/'progress'
 r=run_bounded_panel([sys.executable,'-c','import time; time.sleep(10)'],cwd=tmp_path,env=os.environ.copy(),trace=trace,progress=progress,games=2,per_game_timeout=.2,whole_timeout=2,kill_reap=2)
 assert r['status']=='game_timeout' and r['reaped'] and r['completed_games']==0

def test_multi_game_watchdog_kills_descendant_tree(tmp_path:Path):
 pid_file=tmp_path/'childpid';trace=tmp_path/'trace';progress=tmp_path/'progress'
 code="import pathlib,subprocess,sys,time; p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)']); pathlib.Path('childpid').write_text(str(p.pid)); time.sleep(30)"
 r=run_bounded_panel([sys.executable,'-u','-c',code],cwd=tmp_path,env=os.environ.copy(),trace=trace,progress=progress,games=1,per_game_timeout=.4,whole_timeout=2,kill_reap=3)
 assert r['status']=='game_timeout' and r['reaped']
 pid=int(pid_file.read_text())
 deadline=time.monotonic()+2
 while _pid_exists(pid) and time.monotonic()<deadline:time.sleep(.05)
 assert not _pid_exists(pid)

def test_multi_game_watchdog_rejects_out_of_order_lines(tmp_path:Path):
 trace=tmp_path/'trace';progress=tmp_path/'progress'
 r=run_bounded_panel([sys.executable,'-u','-c',"print('game 2/2 seed=2',flush=True)"],cwd=tmp_path,env=os.environ.copy(),trace=trace,progress=progress,games=2,per_game_timeout=1,whole_timeout=2)
 assert r['status']=='completion_sequence_error'
