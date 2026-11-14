"""M536: expose pinned Macondo RangeFinder outcome on two frozen states."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
sys.path.insert(0, str(ROOT))
from scripts.m531_macondo_bot_inventory_audit import select_position as select_early
from scripts.m535_later_state_inference_budget_feasibility import select_position as select_later

EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-536_rangefinder_direct_telemetry.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-rangefinder-telemetry.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
BUDGETS = (50, 100, 200)
REPEATS = 2
TIMEOUT = 15.0
CAP = 240.0
SEED = hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()


def call(cgp: str, label: str, budget: int, repeat: int, env: dict[str, str]) -> dict:
    call_env = dict(env, MACONDO_BOT_INFERENCE_BUDGET=str(budget))
    with tempfile.NamedTemporaryFile("w", suffix=".cgp", encoding="utf-8", delete=False) as handle:
        handle.write(cgp)
        path = Path(handle.name)
    started = time.monotonic()
    try:
        proc = subprocess.run([str(HELPER), str(path), "SIMMING_INFER_BOT"], cwd=MACONDO_DIR,
                              env=call_env, capture_output=True, text=True, timeout=TIMEOUT)
        combined = proc.stdout + "\n" + proc.stderr
        metric = next((line[len("METRICS_JSON:"):] for line in combined.splitlines()
                       if line.startswith("METRICS_JSON:")), None)
        move = next((line.split("PLAY:", 1)[1].strip() for line in proc.stdout.splitlines()
                     if line.startswith("PLAY:")), None)
        row = {"state": label, "budget": budget, "repeat": repeat, "return_code": proc.returncode,
               "process_wall_seconds": time.monotonic() - started, "move": move,
               "stdout_tail": proc.stdout[-2000:], "stderr_tail": proc.stderr[-2000:]}
        if metric is not None:
            row["metrics"] = json.loads(metric)
        else:
            row["metrics_missing"] = True
        return row
    except subprocess.TimeoutExpired as exc:
        return {"state": label, "budget": budget, "repeat": repeat, "timeout": True,
                "process_wall_seconds": time.monotonic() - started,
                "stdout_tail": str(exc.stdout)[-2000:], "stderr_tail": str(exc.stderr)[-2000:]}
    finally:
        path.unlink(missing_ok=True)


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    early, later = select_early(), select_later()
    env = os.environ.copy()
    env.update({"MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0", "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
                "MACONDO_ONNXRUNTIME_LIB": str(ORT.resolve()), "MACONDO_BOT_SEED": SEED})
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    states = [("early_M532", early), ("later_M535", later)]
    rows = []
    started = time.monotonic()
    for label, position in states:
        for budget in BUDGETS:
            for repeat in range(REPEATS):
                if time.monotonic() - started > CAP:
                    break
                rows.append(call(position["cgp"], label, budget, repeat, env))
    result = {"experiment_id": "M-536", "classification": "isolated RangeFinder instrumentation; no strength inference",
              "positions": {label: {k: v for k, v in pos.items() if k != "cgp"} for label, pos in states},
              "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
              "budgets": BUDGETS, "repeats_per_state_budget": REPEATS, "fixed_seed": SEED,
              "rows": rows, "elapsed_seconds": time.monotonic() - started}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    concise = []
    for row in rows:
        diag = row.get("metrics", {}).get("inference", {})
        concise.append({"state": row["state"], "budget": row["budget"], "repeat": row["repeat"],
                        "prepare_attempted": diag.get("prepare_attempted"),
                        "prepare_error": diag.get("prepare_error"), "infer_attempted": diag.get("infer_attempted"),
                        "infer_error": diag.get("infer_error"), "infer_elapsed_nanos": diag.get("infer_elapsed_nanos"),
                        "sim_count": diag.get("sim_count"), "posterior_racks": diag.get("posterior_racks")})
    print(json.dumps({"experiment_id": "M-536", "calls": len(rows), "summary": concise,
                      "output": str(OUTPUT)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
