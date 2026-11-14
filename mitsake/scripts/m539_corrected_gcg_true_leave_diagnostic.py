"""Score history-aware Macondo inference against known true leaves."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIXTURES = EXP / "M-539_fixtures"
OUTPUT = EXP / "M-539_corrected_gcg_true_leave_diagnostic.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-budget-score.exe"
MACONDO_DIR = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
BUDGETS = (1, 5, 10)
TIMEOUT = 20.0
CAP = 180.0
SEED = hashlib.sha256(b"M532-inference-leaf-budget-fixed-seed-v1").digest()[:32].hex()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(OUTPUT)
    manifest = json.loads((FIXTURES / "fixture_manifest.json").read_text(encoding="utf-8"))
    truths = json.loads((FIXTURES / "true_leaves.json").read_text(encoding="utf-8"))
    env = os.environ.copy()
    env.update({"MACONDO_BOT_DECISION_TIMEOUT_SEC": "3.0", "MACONDO_BOT_SIM_THREADS": "1",
                "MACONDO_DEFAULT_LEXICON": "NWL23", "MACONDO_DATA_PATH": str((MACONDO_DIR / "data").resolve()),
                "MACONDO_ONNXRUNTIME_LIB": str(ORT.resolve()), "MACONDO_BOT_SEED": SEED})
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    rows = []
    started = time.monotonic()
    stopped_by_cap = False
    for fixture in manifest:
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIXTURES / f"{stem}.cgp", FIXTURES / f"{stem}.gcg"
        for budget in BUDGETS:
            if time.monotonic() - started >= CAP:
                stopped_by_cap = True
                break
            call_env = dict(env, MACONDO_BOT_INFERENCE_BUDGET=str(budget),
                            MACONDO_BOT_TRUE_LEAVE=truths[stem])
            t0 = time.monotonic()
            try:
                proc = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)], cwd=MACONDO_DIR,
                                      env=call_env, capture_output=True, text=True, timeout=TIMEOUT)
                stdout, stderr, return_code, timed_out = proc.stdout, proc.stderr, proc.returncode, False
            except subprocess.TimeoutExpired as exc:
                stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
                return_code, timed_out = None, True
            elapsed = time.monotonic() - t0
            metrics = next((json.loads(line[len("METRICS_JSON:"):]) for line in stdout.splitlines()
                            if line.startswith("METRICS_JSON:")), None)
            parity_line = next((line for line in stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
            expected_parity = f"HISTORY_PARITY: PASS events={fixture['turn_index']} onturn=0 bag={fixture['bag_count'] + 7}"
            play = next((line.split("PLAY:", 1)[1].strip() for line in stdout.splitlines()
                         if line.startswith("PLAY:")), None)
            rows.append({"fixture": stem, "seed": fixture["seed"], "game_index": fixture["game_index"],
                         "turn_index": fixture["turn_index"], "budget": budget, "return_code": return_code,
                         "timed_out": timed_out, "process_wall_seconds": elapsed,
                         "history_parity": parity_line, "expected_parity": expected_parity,
                         "parity_exact": parity_line == expected_parity, "telemetry": metrics, "play": play,
                         "stdout": stdout, "stderr": stderr})
            if parity_line != expected_parity:
                break
        if stopped_by_cap:
            break
    result = {"experiment_id": "M-539", "classification": "opened-trace posterior mechanism diagnostic only",
              "helper_sha256": hashlib.sha256(HELPER.read_bytes()).hexdigest(),
              "budgets": BUDGETS, "timeout_seconds": TIMEOUT, "combined_cap_seconds": CAP,
              "fixed_seed": SEED, "rows": rows, "stopped_by_cap": stopped_by_cap,
              "elapsed_seconds": time.monotonic() - started}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-539", "calls": len(rows), "stopped_by_cap": stopped_by_cap,
                      "elapsed_seconds": result["elapsed_seconds"],
                      "summary": [{"fixture": r["fixture"], "budget": r["budget"],
                                   "parity": r["history_parity"], "timed_out": r["timed_out"],
                                   "lift_bits": (r["telemetry"] or {}).get("true_leave_score", {}).get("lift_bits"),
                                   "posterior_racks": (r["telemetry"] or {}).get("inference", {}).get("posterior_racks"),
                                   "infer_s": ((r["telemetry"] or {}).get("inference", {}).get("infer_elapsed_nanos", 0))/1e9}
                                  for r in rows]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
