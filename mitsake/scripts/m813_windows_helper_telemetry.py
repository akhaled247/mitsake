"""M813 synthetic regression for the retained Windows helper telemetry path."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scrabble_engine.macondo_client import _run_traced_helper  # noqa: E402


def last_row(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8").splitlines()[-1])


def main() -> None:
    if os.name != "nt":
        raise SystemExit("M813 Windows regression requires Windows")
    results: dict[str, object] = {"experiment": "M813", "platform": sys.platform, "python": sys.version}
    with tempfile.TemporaryDirectory(prefix="m813-win-") as tmp_name:
        tmp = Path(tmp_name)
        trace = tmp / "ok.jsonl"
        command = [sys.executable, "-c", "import sys; print('ok'); print('diag',file=sys.stderr)"]
        ref = subprocess.run(command, cwd=ROOT, env=os.environ.copy(), text=True, capture_output=True, check=False)
        got = _run_traced_helper(command, cwd=ROOT, env=os.environ.copy(), timeout=3, trace_path=str(trace))
        row = last_row(trace)
        basic = got.returncode == ref.returncode == 0 and got.stdout == ref.stdout == "ok\n" and got.stderr == ref.stderr == "diag\n"
        basic = basic and row["exit_filetime_100ns"] >= row["create_filetime_100ns"] and row["returncode"] == 0
        results["success_child"] = {"pass": basic, "row": row}
        if not basic:
            raise AssertionError("Windows success telemetry/output parity failed")

        cpu_trace = tmp / "cpu.jsonl"
        spinner = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-775_cpu_watchdog.exe"
        if not spinner.is_file():
            raise RuntimeError(f"frozen synthetic spinner missing: {spinner}")
        cpu = _run_traced_helper(
            [str(spinner)], cwd=ROOT, env=os.environ.copy(), timeout=3,
            trace_path=str(cpu_trace), cpu_limit_seconds=0.20,
        )
        cpu_row = last_row(cpu_trace)
        cpu_value = float(cpu_row["kernel_cpu_seconds"]) + float(cpu_row["user_cpu_seconds"])
        cpu_pass = cpu_row["cpu_limit_fired"] is True and cpu.returncode != 0 and 0.15 <= cpu_value <= 0.60
        results["cpu_watchdog"] = {"pass": cpu_pass, "cpu_seconds": cpu_value, "row": cpu_row}
        if not cpu_pass:
            raise AssertionError("Windows CPU watchdog regression")

        timeout_trace = tmp / "timeout.jsonl"
        started = time.monotonic()
        try:
            _run_traced_helper(
                [sys.executable, "-c", "import time; time.sleep(10)"], cwd=ROOT, env=os.environ.copy(),
                timeout=0.20, trace_path=str(timeout_trace), cpu_limit_seconds=5,
            )
            raise AssertionError("Windows wall timeout child unexpectedly returned")
        except subprocess.TimeoutExpired:
            timeout_row = last_row(timeout_trace)
            timeout_pass = timeout_row["timed_out"] is True and time.monotonic() - started < 3
            results["wall_timeout"] = {"pass": timeout_pass, "row": timeout_row}
            if not timeout_pass:
                raise AssertionError("Windows wall timeout telemetry regression")

    results["status"] = "pass"
    result_path = ROOT.parent / "ai-vault-scrabble" / "AI_Vault" / "external_runs" / "M813" / "m813_windows_results.json"
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
