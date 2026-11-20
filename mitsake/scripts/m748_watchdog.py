"""Run the one-shot M748 diagnostic with an OS-enforced wall timeout."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

from scrabble_engine.repo_layout import AI_VAULT_ROOT


OUT = AI_VAULT_ROOT / "experiments" / "M-748_tier2_results.json"
TIMEOUT = 180.0


def main() -> int:
    if OUT.exists():
        raise FileExistsError(f"one-shot output already exists: {OUT}")
    started = time.perf_counter()
    try:
        result = subprocess.run(
            [sys.executable, "-m", "scripts.m748_run_tier2"],
            capture_output=True, text=True, timeout=TIMEOUT, check=False,
        )
    except subprocess.TimeoutExpired as exc:
        if not OUT.exists():
            OUT.write_text(json.dumps({
                "experiment_id": "M-748", "status": "FEASIBILITY_FAIL_RETIRED",
                "fixture_seed": 7480001, "primary_family": "Root candidate generation and action support",
                "family_streak": 2, "strength_claim": False,
                "error": "OS-enforced 180-second timeout", "timeout_seconds": TIMEOUT,
                "elapsed_seconds": time.perf_counter() - started,
                "stdout_tail": (exc.stdout or "")[-2000:] if isinstance(exc.stdout, str) else "",
                "stderr_tail": (exc.stderr or "")[-2000:] if isinstance(exc.stderr, str) else "",
            }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(OUT.read_text(encoding="utf-8"))
        return 1
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, file=sys.stderr, end="")
    if not OUT.exists():
        OUT.write_text(json.dumps({
            "experiment_id": "M-748", "status": "FEASIBILITY_FAIL_RETIRED",
            "fixture_seed": 7480001, "primary_family": "Root candidate generation and action support",
            "family_streak": 2, "strength_claim": False,
            "error": f"runner exited {result.returncode} without a result artifact",
            "stdout_tail": result.stdout[-2000:], "stderr_tail": result.stderr[-2000:],
        }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return 1
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
