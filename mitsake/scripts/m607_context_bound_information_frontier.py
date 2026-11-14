"""M607 fixed development-fixture budget frontier under a context-bound clock."""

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
FREEZE = EXP / "M-607_implementation_freeze.json"
OUTPUT = EXP / "M-607_context_bound_information_frontier.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
SEED = "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in freeze["sha256"].items():
        if digest(REPO / relative) != expected:
            raise RuntimeError(f"frozen input hash mismatch: {relative}")
    if digest(HELPER) != freeze["helper_sha256"]:
        raise RuntimeError("context-bound helper binary hash mismatch")
    manifest = json.loads((FIXTURES / "fixture_manifest.json").read_text(encoding="utf-8"))
    leaves = json.loads((FIXTURES / "true_leaves.json").read_text(encoding="utf-8"))
    env = os.environ.copy()
    env.update({
        "MACONDO_BOT_SIM_THREADS": "1", "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str((MACONDO / "data").resolve()), "MACONDO_ONNXRUNTIME_LIB": str(ORT.resolve()),
        "MACONDO_BOT_SEED": SEED, "MACONDO_BOT_INFERENCE_SIM_ITERS": "200",
        "MACONDO_BOT_INFERENCE_TAU": "0.05",
    })
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    rows = []
    started = time.monotonic()
    stopped_by_cap = False
    for fixture in manifest:
        if time.monotonic() - started >= 120:
            stopped_by_cap = True
            break
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIXTURES / f"{stem}.cgp", FIXTURES / f"{stem}.gcg"
        true_leave = leaves[stem]
        expected = f"HISTORY_PARITY: PASS events={fixture['turn_index']} onturn=0 bag={fixture['bag_count'] + 7}"
        for budget in (2, 3, 4):
            preenv = dict(env, MACONDO_BOT_INFERENCE_BUDGET=str(budget),
                          MACONDO_BOT_DECISION_TIMEOUT_SEC="3", MACONDO_BOT_TRUE_LEAVE=true_leave,
                          MACONDO_BOT_VALIDATE_ONLY="true")
            try:
                pre = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)],
                                     cwd=MACONDO, env=preenv, capture_output=True, text=True, timeout=8)
                parity = next((line for line in pre.stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
                parity_ok = pre.returncode == 0 and parity == expected
            except subprocess.TimeoutExpired:
                pre, parity, parity_ok = None, None, False
            row = {"seed": fixture["seed"], "game_index": fixture["game_index"],
                   "turn_index": fixture["turn_index"], "budget": budget,
                   "preflight_parity": parity, "preflight_pass": parity_ok}
            if not parity_ok:
                row["status"] = "PREFLIGHT_FAILED"
                rows.append(row)
                result = {"experiment_id": "M-607", "rows": rows, "stopped_by_cap": stopped_by_cap,
                          "elapsed_seconds": time.monotonic() - started, "partial": True}
                OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
                print(json.dumps({"output": str(OUTPUT), "preflight_failure": row}))
                return 0
            callenv = dict(env, MACONDO_BOT_INFERENCE_BUDGET=str(budget),
                           MACONDO_BOT_DECISION_TIMEOUT_SEC="3", MACONDO_BOT_TRUE_LEAVE=true_leave)
            call_started = time.monotonic()
            try:
                proc = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)],
                                      cwd=MACONDO, env=callenv, capture_output=True, text=True, timeout=8)
                stdout, stderr, rc, timed_out = proc.stdout, proc.stderr, proc.returncode, False
            except subprocess.TimeoutExpired as exc:
                stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
                rc, timed_out = None, True
            metrics = next((json.loads(line[len("METRICS_JSON:"):]) for line in stdout.splitlines()
                            if line.startswith("METRICS_JSON:")), None)
            play = next((line.split("PLAY:", 1)[1].strip() for line in stdout.splitlines()
                         if line.startswith("PLAY:")), None)
            row.update({"status": "RETURNED" if rc == 0 and metrics is not None else "ERROR_OR_TIMEOUT",
                        "return_code": rc, "timed_out": timed_out,
                        "process_wall_seconds": time.monotonic() - call_started,
                        "telemetry": metrics, "play": play, "stdout": stdout, "stderr": stderr})
            rows.append(row)
        if stopped_by_cap:
            break
    result = {"experiment_id": "M-607", "classification": "opened_development_position_cost_information_frontier",
              "helper_sha256": digest(HELPER), "freeze_sha256": digest(FREEZE),
              "budgets": [2, 3, 4], "decision_context_seconds": 3, "per_call_timeout_seconds": 8,
              "total_cap_seconds": 120, "helper_seed": SEED, "rows": rows,
              "stopped_by_cap": stopped_by_cap, "elapsed_seconds": time.monotonic() - started,
              "partial": len(rows) != 15 or stopped_by_cap}
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    summary = []
    for budget in (2, 3, 4):
        selected = [row for row in rows if row["budget"] == budget and row.get("telemetry")]
        summary.append({"budget": budget, "calls": len(selected),
                        "positive_lift": sum(1 for row in selected
                            if (row["telemetry"].get("true_leave_score") or {}).get("lift_bits", -1) > 0),
                        "inference_seconds": [round(row["telemetry"]["inference"]["infer_elapsed_nanos"] / 1e9, 3)
                                              for row in selected],
                        "sim_counts": [row["telemetry"]["inference"]["sim_count"] for row in selected]})
    print(json.dumps({"output": str(OUTPUT), "calls": len(rows), "partial": result["partial"],
                      "elapsed_seconds": result["elapsed_seconds"], "summary": summary}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
