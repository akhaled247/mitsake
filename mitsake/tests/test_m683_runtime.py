import json
import sys

import psutil

from scrabble_engine.m683_runtime import run_bounded_worker


def test_m683_parent_deadline_kills_worker_tree_and_persists_timeout(tmp_path):
    child_pid_file = tmp_path / "child.pid"
    worker_script = tmp_path / "worker.py"
    worker_script.write_text(
        "import subprocess, sys, time\n"
        "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])\n"
        f"open({str(child_pid_file)!r}, 'w').write(str(child.pid))\n"
        "print('worker-started', flush=True)\n"
        "while True: pass\n",
        encoding="utf-8",
    )
    log_path = tmp_path / "worker.log"
    status_path = tmp_path / "worker.json"

    result = run_bounded_worker(
        [sys.executable, str(worker_script)],
        timeout_seconds=0.75,
        cwd=tmp_path,
        log_path=log_path,
        status_path=status_path,
    )

    persisted = json.loads(status_path.read_text(encoding="utf-8"))
    assert result["status"] == persisted["status"] == "TIMEOUT"
    assert result["worker_exited"] is True
    assert result["elapsed_seconds"] < 5
    assert "worker-started" in log_path.read_text(encoding="utf-8")
    child_pid = int(child_pid_file.read_text(encoding="utf-8"))
    assert not psutil.pid_exists(child_pid)
