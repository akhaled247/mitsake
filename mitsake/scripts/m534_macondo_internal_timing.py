"""M534: split helper process wall from Macondo BestPlay time on fixed state."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
from scripts.m531_macondo_bot_inventory_audit import select_position

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-534_macondo_internal_timing.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-instrumented.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
BUDGETS = (50, 100, 200)
REPEATS = 3
TIMEOUT = 15.0
SEED = hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()
METRICS = re.compile(r"^METRICS: elapsed_ns=(\d+) ctx_err=(.*?) inferred=(-?\d+) details=(.*)$", re.M)


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    position = select_position()
    env = os.environ.copy()
    env.update({
        "MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0",
        "MACONDO_BOT_SIM_THREADS": "1",
        "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
        "MACONDO_ONNXRUNTIME_LIB": str(ORT.resolve()),
        "MACONDO_BOT_SEED": SEED,
    })
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    rows = []
    started = time.monotonic()
    for budget in BUDGETS:
        for repeat in range(REPEATS):
            one = dict(env, MACONDO_BOT_INFERENCE_BUDGET=str(budget))
            with tempfile.NamedTemporaryFile("w", suffix=".cgp", encoding="utf-8", delete=False) as f:
                f.write(position["cgp"])
                cgp_path = Path(f.name)
            t0 = time.monotonic()
            try:
                proc = subprocess.run(
                    [str(HELPER), str(cgp_path), "SIMMING_INFER_BOT"], cwd=MACONDO_DIR,
                    env=one, capture_output=True, text=True, timeout=TIMEOUT,
                )
                wall = time.monotonic() - t0
                match = METRICS.search(proc.stdout + "\n" + proc.stderr)
                play = next((line.split("PLAY:", 1)[1].strip() for line in proc.stdout.splitlines() if line.startswith("PLAY:")), None)
                row = {"budget": budget, "repeat": repeat, "return_code": proc.returncode,
                       "process_wall_seconds": wall, "play": play,
                       "stdout_tail": proc.stdout[-3000:], "stderr_tail": proc.stderr[-3000:]}
                if match:
                    row.update({"bestplay_seconds": int(match.group(1)) / 1e9,
                                "context_error": match.group(2), "inferred_racks": int(match.group(3)),
                                "bestplay_details": match.group(4)})
                else:
                    row["metrics_missing"] = True
                rows.append(row)
            except subprocess.TimeoutExpired as exc:
                rows.append({"budget": budget, "repeat": repeat, "timeout": True,
                             "process_wall_seconds": time.monotonic() - t0,
                             "stdout_tail": str(exc.stdout)[-3000:], "stderr_tail": str(exc.stderr)[-3000:]})
            finally:
                cgp_path.unlink(missing_ok=True)
        if time.monotonic() - started > 240:
            break
    result = {"experiment_id": "M-534", "classification": "fixed-state timing diagnostic only",
              "position": {k: v for k, v in position.items() if k != "cgp"},
              "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
              "budgets": BUDGETS, "repeats": REPEATS, "rows": rows,
              "elapsed_seconds": time.monotonic() - started}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-534", "calls": len(rows),
                      "median_wall": {str(b): sorted(r["process_wall_seconds"] for r in rows if r.get("budget") == b)[len([r for r in rows if r.get("budget") == b]) // 2] for b in BUDGETS if any(r.get("budget") == b for r in rows)},
                      "output": str(OUTPUT)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
