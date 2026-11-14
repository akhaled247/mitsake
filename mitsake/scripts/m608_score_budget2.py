"""Phase B: score frozen M608 predictions against hidden true leaves."""

from __future__ import annotations

import hashlib
import json
import math
import os
import random
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FIX = EXP / "M-608_retry1_fixtures_clean"
FREEZE = EXP / "M-608_retry1_scoring_freeze.json"
PREDICTIONS = EXP / "M-608_retry1_prediction_rows.json"
OUTPUT = EXP / "M-608_retry1_scoring_rows.json"
RESULTS = EXP / "M-608_retry1_results.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
SEED = "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def percentile(sorted_values: list[float], p: float) -> float:
    index = (len(sorted_values) - 1) * p
    lo, hi = math.floor(index), math.ceil(index)
    if lo == hi:
        return sorted_values[lo]
    weight = index - lo
    return sorted_values[lo] * (1 - weight) + sorted_values[hi] * weight


def main() -> int:
    if OUTPUT.exists() or RESULTS.exists():
        raise FileExistsError("refusing to overwrite M608 scoring artifacts")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in freeze["sha256"].items():
        if digest(REPO / relative) != expected:
            raise RuntimeError(f"M608 scoring input changed: {relative}")
    predictions = json.loads(PREDICTIONS.read_text(encoding="utf-8"))
    if predictions.get("status") != "PREDICTIONS_FROZEN" or predictions.get("true_leave_labels_read") is not False:
        raise RuntimeError("M608 Phase A predictions are not fully frozen and label-blind")
    manifest = json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8"))
    truth = json.loads((FIX / "true_leaves.json").read_text(encoding="utf-8"))
    pred_by_game = {row["game_index"]: row for row in predictions["predictions"]}
    env = os.environ.copy()
    env.update({
        "MACONDO_DIR": str(MACONDO), "MACONDO_DEFAULT_LEXICON": "NWL23",
        "MACONDO_DATA_PATH": str(MACONDO / "data"), "MACONDO_ONNXRUNTIME_LIB": str(ORT),
        "MACONDO_BOT_TIMEOUT_SEC": "12", "MACONDO_BOT_DECISION_TIMEOUT_SEC": "3",
        "MACONDO_BOT_SIM_THREADS": "1", "MACONDO_BOT_SEED": SEED,
        "MACONDO_BOT_INFERENCE_BUDGET": "2", "MACONDO_BOT_INFERENCE_SIM_ITERS": "200",
        "MACONDO_BOT_INFERENCE_TAU": "0.05",
    })
    env.pop("MACONDO_BOT_MASTER_SEED", None)
    env.pop("MACONDO_BOT_TRUE_LEAVE", None)
    rows = []
    started = time.monotonic()
    for fixture in manifest:
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIX / f"{stem}.cgp", FIX / f"{stem}.gcg"
        true_leave = truth[stem]
        call_env = dict(env, MACONDO_BOT_TRUE_LEAVE=true_leave)
        call_started = time.monotonic()
        try:
            proc = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)], cwd=MACONDO,
                                  env=call_env, capture_output=True, text=True, timeout=8)
            stdout, stderr, rc, timed_out = proc.stdout, proc.stderr, proc.returncode, False
        except subprocess.TimeoutExpired as exc:
            stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
            stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
            rc, timed_out = None, True
        parity = next((line for line in stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
        telemetry = next((json.loads(line[len("METRICS_JSON:"):]) for line in stdout.splitlines()
                          if line.startswith("METRICS_JSON:")), None)
        play = next((line.split("PLAY:", 1)[1].strip() for line in stdout.splitlines()
                     if line.startswith("PLAY:")), None)
        pred = pred_by_game.get(fixture["game_index"], {})
        pred_t = pred.get("telemetry") or {}
        score = (telemetry or {}).get("true_leave_score") or {}
        infer = (telemetry or {}).get("inference") or {}
        pred_infer = pred_t.get("inference") or {}
        deterministic_parity = {
            "history": parity == pred.get("history_parity"), "play": play == pred.get("play"),
            "inferred_racks": (telemetry or {}).get("inferred_racks") == pred_t.get("inferred_racks"),
            "sim_count": infer.get("sim_count") == pred_infer.get("sim_count"),
            "posterior_racks": infer.get("posterior_racks") == pred_infer.get("posterior_racks"),
            "posterior_complete": infer.get("posterior_complete") == pred_infer.get("posterior_complete"),
            "details": telemetry and pred_t and telemetry.get("details") == pred_t.get("details"),
        }
        rows.append({
            "seed": fixture["seed"], "game_index": fixture["game_index"], "turn_index": fixture["turn_index"],
            "return_code": rc, "timed_out": timed_out, "process_wall_seconds": time.monotonic() - call_started,
            "history_parity": parity, "play": play, "telemetry": telemetry,
            "deterministic_parity": deterministic_parity,
            "true_leave": true_leave, "true_leave_score": score,
            "lift_bits": score.get("lift_bits"),
            "infer_elapsed_seconds": infer.get("infer_elapsed_nanos", 0) / 1e9,
            "sim_count": infer.get("sim_count"), "posterior_racks": infer.get("posterior_racks"),
            "context_error": (telemetry or {}).get("context_error"),
            "stdout": stdout, "stderr": stderr,
        })
        if time.monotonic() - started > 600:
            break
    n = len(rows)
    integrity_ok = n == len(manifest) and all(
        row["return_code"] == 0 and not row["timed_out"] and row["lift_bits"] is not None
        and row["history_parity"] is not None and all(row["deterministic_parity"].values())
        for row in rows
    )
    lifts = [float(row["lift_bits"]) for row in rows if row["lift_bits"] is not None]
    mean_lift = sum(lifts) / len(lifts) if lifts else None
    rng = random.Random(608)
    bootstrap = []
    if len(lifts) == n and n:
        for _ in range(20_000):
            bootstrap.append(sum(lifts[rng.randrange(n)] for _ in range(n)) / n)
    bootstrap.sort()
    ci = [percentile(bootstrap, 0.025), percentile(bootstrap, 0.975)] if bootstrap else [None, None]
    cost_passes = sum(1 for row in rows if row["sim_count"] == 2 and row["infer_elapsed_seconds"] < 2.25)
    total_gate = (n >= 15 and integrity_ok and cost_passes >= math.ceil(0.8 * n))
    primary_pass = total_gate and ci[0] is not None and ci[0] > 0
    result = {
        "experiment_id": "M-608", "attempt": "retry1",
        "classification": "held_out_rack_predictive_confirmation_not_strength_evidence",
        "freeze_sha256": digest(FREEZE), "prediction_rows_sha256": digest(PREDICTIONS),
        "scoring_rows_sha256": None, "groups": n, "integrity_and_determinism_pass": integrity_ok,
        "compute_feasibility_rows": cost_passes, "compute_feasibility_required": math.ceil(0.8 * n),
        "mean_lift_bits": mean_lift, "bootstrap_ci95": ci, "bootstrap_replicates": len(bootstrap),
        "bootstrap_seed": 608, "primary_predictive_gate_pass": primary_pass,
        "strength_inference": False, "default_or_champion_change": False,
        "rows": rows, "elapsed_seconds": time.monotonic() - started,
    }
    OUTPUT.write_text(json.dumps({"experiment_id": "M-608", "attempt": "retry1", "rows": rows}, indent=2) + "\n",
                      encoding="utf-8")
    result["scoring_rows_sha256"] = digest(OUTPUT)
    RESULTS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "INTEGRITY_AND_PREDICTIVE_GATE_PASS" if primary_pass else "GATE_NOT_PASSED",
                      "groups": n, "integrity_and_determinism_pass": integrity_ok,
                      "compute_feasibility_rows": cost_passes, "mean_lift_bits": mean_lift,
                      "bootstrap_ci95": ci, "primary_predictive_gate_pass": primary_pass,
                      "output": str(RESULTS)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
