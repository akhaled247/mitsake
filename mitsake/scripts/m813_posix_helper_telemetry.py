"""M813 synthetic validation of Linux per-child helper telemetry; no game/assets."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scrabble_engine.macondo_client import _run_traced_helper  # noqa: E402


def trace_row(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8").splitlines()[-1])


def main() -> None:
    if os.name == "nt" or not hasattr(os, "wait4") or not Path("/proc/self/stat").exists():
        raise SystemExit("M813 requires Linux wait4 and procfs")
    results: dict[str, object] = {"experiment": "M813", "platform": sys.platform, "python": sys.version}
    with tempfile.TemporaryDirectory(prefix="m813-") as temp:
        tmp = Path(temp)
        trace = tmp / "success.jsonl"
        code = "import sys; print('success'); print('diagnostic',file=sys.stderr)"
        reference = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=os.environ.copy(), text=True, capture_output=True, check=False)
        tracked = _run_traced_helper(
            [sys.executable, "-c", code], cwd=ROOT, env=os.environ.copy(), timeout=3.0, trace_path=str(trace)
        )
        row = trace_row(trace)
        tracked_cpu = float(row["user_cpu_seconds"]) + float(row["kernel_cpu_seconds"])
        basic = (
            tracked.returncode == reference.returncode == 0
            and tracked.stdout == reference.stdout == "success\n"
            and tracked.stderr == reference.stderr == "diagnostic\n"
            and row["stdout_sha256"] == hashlib.sha256(tracked.stdout.encode()).hexdigest()
            and row["stderr_sha256"] == hashlib.sha256(tracked.stderr.encode()).hexdigest()
            and row["exit_filetime_100ns"] >= row["create_filetime_100ns"]
            and float(row["wall_seconds"]) >= 0
            and tracked_cpu >= 0
        )
        results["success_child"] = {"pass": basic, "trace_cpu": tracked_cpu, "row": row}
        if not basic:
            raise AssertionError("successful child output or lifecycle telemetry mismatch")

        cpu_trace = tmp / "cpu_reference.jsonl"
        cpu_code = "import time; end=time.process_time()+0.35\nwhile time.process_time()<end: pass\nprint('spin complete')"
        reference = subprocess.run(
            ["/usr/bin/time", "-f", "M813_TIME=%U,%S", sys.executable, "-c", cpu_code],
            cwd=ROOT,
            env=os.environ.copy(),
            text=True,
            capture_output=True,
            check=False,
        )
        if reference.returncode != 0:
            raise RuntimeError(f"/usr/bin/time reference failed: {reference.stderr}")
        timing = next(line for line in reference.stderr.splitlines() if line.startswith("M813_TIME="))
        ref_user, ref_system = map(float, timing.split("=", 1)[1].split(","))
        tracked = _run_traced_helper(
            [sys.executable, "-c", cpu_code], cwd=ROOT, env=os.environ.copy(), timeout=3.0, trace_path=str(cpu_trace)
        )
        row = trace_row(cpu_trace)
        tracked_cpu = float(row["user_cpu_seconds"]) + float(row["kernel_cpu_seconds"])
        cpu_match = abs(tracked_cpu - ref_user - ref_system) <= 0.03
        cpu_accounting = tracked.returncode == 0 and tracked.stdout == "spin complete\n" and cpu_match
        results["cpu_accounting"] = {"pass": cpu_accounting, "trace_cpu": tracked_cpu, "time_user": ref_user, "time_system": ref_system, "row": row}
        if not cpu_accounting:
            raise AssertionError("wait4 child CPU differs from /usr/bin/time")

        cpu_trace = tmp / "cpu.jsonl"
        busy = _run_traced_helper(
            [sys.executable, "-c", "exec('while True: pass')"],
            cwd=ROOT,
            env=os.environ.copy(),
            timeout=3.0,
            trace_path=str(cpu_trace),
            cpu_limit_seconds=0.20,
        )
        cpu_row = trace_row(cpu_trace)
        cpu_used = float(cpu_row["user_cpu_seconds"]) + float(cpu_row["kernel_cpu_seconds"])
        cpu_pass = cpu_row["cpu_limit_fired"] is True and busy.returncode != 0 and 0.15 <= cpu_used <= 0.60
        cpu_pass = cpu_pass and not Path(f"/proc/{cpu_row['pid']}").exists()
        results["cpu_watchdog"] = {"pass": cpu_pass, "cpu_seconds": cpu_used, "returncode": busy.returncode, "row": cpu_row}
        if not cpu_pass:
            raise AssertionError("CPU watchdog did not kill/reap within the registered range")

        def bounded_sibling(index: int) -> tuple[int, int, float, bool]:
            path = tmp / f"sibling-{index}.jsonl"
            child = _run_traced_helper(
                [sys.executable, "-c", "exec('while True: pass')"],
                cwd=ROOT,
                env=os.environ.copy(),
                timeout=3.0,
                trace_path=str(path),
                cpu_limit_seconds=0.20,
            )
            sibling_row = trace_row(path)
            used = float(sibling_row["user_cpu_seconds"]) + float(sibling_row["kernel_cpu_seconds"])
            return int(sibling_row["pid"]), int(child.returncode), used, bool(sibling_row["cpu_limit_fired"])

        with ThreadPoolExecutor(max_workers=2) as pool:
            siblings = list(pool.map(bounded_sibling, (1, 2)))
        sibling_pass = len({row[0] for row in siblings}) == 2 and all(
            row[1] != 0 and row[2] >= 0.15 and row[2] <= 0.60 and row[3] for row in siblings
        )
        results["concurrent_siblings"] = {"pass": sibling_pass, "children": siblings}
        if not sibling_pass:
            raise AssertionError("wait4 CPU accounting/watchdogs were not isolated per child")

        wall_trace = tmp / "wall.jsonl"
        started = time.monotonic()
        try:
            _run_traced_helper(
                [sys.executable, "-c", "import time; time.sleep(10)"],
                cwd=ROOT,
                env=os.environ.copy(),
                timeout=0.20,
                trace_path=str(wall_trace),
                cpu_limit_seconds=5.0,
            )
            raise AssertionError("wall timeout child unexpectedly returned")
        except subprocess.TimeoutExpired as exc:
            elapsed = time.monotonic() - started
            wall_row = trace_row(wall_trace)
            wall_pass = wall_row["timed_out"] is True and elapsed < 3.0 and exc.cmd[0] == sys.executable
            wall_pass = wall_pass and not Path(f"/proc/{wall_row['pid']}").exists()
            results["wall_timeout"] = {"pass": wall_pass, "elapsed_seconds": elapsed, "row": wall_row}
            if not wall_pass:
                raise AssertionError("wall timeout was not traced/reaped")

        nonzero_trace = tmp / "nonzero.jsonl"
        nonzero = _run_traced_helper(
            [sys.executable, "-c", "import sys; print('out'); print('err',file=sys.stderr); sys.exit(7)"],
            cwd=ROOT,
            env=os.environ.copy(),
            timeout=3.0,
            trace_path=str(nonzero_trace),
        )
        nonzero_row = trace_row(nonzero_trace)
        nonzero_pass = nonzero.returncode == nonzero_row["returncode"] == 7 and nonzero.stdout == "out\n" and nonzero.stderr == "err\n"
        results["nonzero_exit"] = {"pass": nonzero_pass, "returncode": nonzero.returncode, "row": nonzero_row}
        if not nonzero_pass:
            raise AssertionError("nonzero exit telemetry mismatch")

    results["status"] = "pass"
    result_path = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "external_runs" / "M813" / "m813_posix_results.json"
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
