"""Parent-bounded one-shot runner for the frozen M745 synthetic suite."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import psutil


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-745_tier1_results.json"
WORKER = Path(__file__).with_name("m745_run_case.py")


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    started = time.perf_counter()
    rows = []
    failure = None
    peak_rss = 0
    for index in range(120):
        proc = subprocess.Popen(
            [sys.executable, str(WORKER), str(index)],
            cwd=ROOT / "mitsake", stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True,
        )
        worker_started = time.perf_counter()
        worker_peak = 0
        while proc.poll() is None:
            try:
                worker_peak = max(worker_peak, psutil.Process(proc.pid).memory_info().rss)
            except psutil.Error:
                pass
            peak_rss = max(peak_rss, worker_peak)
            if time.perf_counter() - worker_started > 20:
                proc.kill()
                stdout, stderr = proc.communicate()
                failure = {"index": index, "kind": "per_case_timeout", "stderr": stderr[-2000:]}
                break
            if time.perf_counter() - started > 600:
                proc.kill()
                stdout, stderr = proc.communicate()
                failure = {"index": index, "kind": "total_wall_timeout", "stderr": stderr[-2000:]}
                break
            time.sleep(0.05)
        if failure:
            break
        stdout, stderr = proc.communicate()
        peak_rss = max(peak_rss, worker_peak)
        if proc.returncode != 0:
            failure = {"index": index, "kind": "worker_exit", "code": proc.returncode,
                       "stderr": stderr[-4000:]}
            break
        if worker_peak > 1024 ** 3:
            failure = {"index": index, "kind": "rss_cap", "bytes": worker_peak}
            break
        row = json.loads(stdout.strip().splitlines()[-1])
        row["peak_rss_bytes"] = worker_peak
        rows.append(row)

    status = "PASS" if failure is None and len(rows) == 120 else "INCOMPLETE"
    result = {
        "experiment_id": "M-745",
        "status": status,
        "registered_cases": 120,
        "completed_cases": len(rows),
        "failure": failure,
        "elapsed_seconds": time.perf_counter() - started,
        "peak_worker_rss_bytes": peak_rss,
        "rows": rows,
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, sort_keys=True))
    if status != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
