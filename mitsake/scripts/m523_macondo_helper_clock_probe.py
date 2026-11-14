"""Probe whether the pinned Macondo helper honors its decision-time override."""

from __future__ import annotations

import hashlib
import json
import os
import random
import subprocess
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
HELPER = ROOT / ".tools" / "macondo-cgp-bot-v0.13.9-cgo-1p2.exe"
MACONDO_DATA = ROOT / ".tools" / "macondo-v0.13.9" / "data"
CGP = ROOT / ".tools" / "m485-opening.cgp"
OUTPUT = EXPERIMENTS / "M-523_clock_probe.json"
SEED = "4d3532332d70726f626500000000000000000000000000000000000000000000"


def run_one(deadline: float, repeat: int) -> dict:
    env = os.environ.copy()
    env.update({
        "CGP_FILE": str(CGP.resolve()),
        "MACONDO_DIR": str(MACONDO_DATA.resolve()),
        "MACONDO_BOT_CODE": "SIMMING_BOT",
        "MACONDO_BOT_TIMEOUT_SEC": "15",
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": str(deadline),
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_BOT_SEED": SEED,
        "MACONDO_DEFAULT_LEXICON": "NWL23",
    })
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            [str(HELPER.resolve())], cwd=MACONDO_DATA, env=env,
            capture_output=True, text=True, timeout=15, check=False,
        )
        elapsed = time.perf_counter() - started
        return {
            "repeat": repeat, "deadline_seconds": deadline,
            "elapsed_seconds": elapsed, "returncode": completed.returncode,
            "play_lines": [line for line in completed.stdout.splitlines() if line.startswith("PLAY:")],
            "stdout_tail": completed.stdout[-500:], "stderr_tail": completed.stderr[-500:],
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        return {"repeat": repeat, "deadline_seconds": deadline,
                "elapsed_seconds": time.perf_counter() - started,
                "returncode": None, "play_lines": [],
                "stdout_tail": str(exc.stdout)[-500:], "stderr_tail": str(exc.stderr)[-500:],
                "timed_out": True}


def main() -> int:
    existing = [p for p in (OUTPUT, EXPERIMENTS / "M-523_clock_probe_results.md") if p.exists()]
    if existing:
        raise FileExistsError(f"refusing to overwrite M523 outputs: {existing}")
    rng = random.Random(523_2026)
    rows = []
    for repeat in range(8):
        order = [1.2, 3.0]
        if rng.random() < 0.5:
            order.reverse()
        pair = {deadline: run_one(deadline, repeat) for deadline in order}
        rows.append({"repeat": repeat, "order": order,
                     "short": pair[1.2], "long": pair[3.0]})
    short = sorted(row["short"]["elapsed_seconds"] for row in rows)
    long = sorted(row["long"]["elapsed_seconds"] for row in rows)
    median = lambda values: (values[3] + values[4]) / 2
    all_ok = all(not row[key]["timed_out"] and row[key]["returncode"] == 0
                 and len(row[key]["play_lines"]) == 1
                 for row in rows for key in ("short", "long"))
    short_median, long_median = median(short), median(long)
    passed = all_ok and short_median <= 1.8 and long_median >= 2.2 and long_median - short_median >= 0.6
    result = {
        "experiment_id": "M-523", "status": "CLOCK_OVERRIDE_FEASIBILITY_PASS" if passed else "CLOCK_OVERRIDE_FEASIBILITY_FAIL",
        "fixed_cgp_sha256": hashlib.sha256(CGP.read_bytes()).hexdigest(),
        "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
        "short_context_median_seconds": short_median,
        "long_context_median_seconds": long_median,
        "median_gap_seconds": long_median - short_median,
        "all_calls_returned_play": all_ok,
        "rows": rows,
        "interpretation": "Harness feasibility only; no competitive strength inference.",
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (EXPERIMENTS / "M-523_clock_probe_results.md").write_text(
        "# M523 Macondo helper clock probe results\n\n"
        f"**Status:** `{result['status']}`.\n\n"
        f"- All 16 calls returned a PLAY: {all_ok}.\n"
        f"- 1.2-second context median end-to-end time: {short_median:.3f}s.\n"
        f"- 3.0-second context median end-to-end time: {long_median:.3f}s.\n"
        f"- Median difference: {long_median-short_median:.3f}s.\n\n"
        "Per-repeat times and helper output are recorded in `M-523_clock_probe.json`. This is a harness check, not a strength result.\n",
        encoding="utf-8",
    )
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
