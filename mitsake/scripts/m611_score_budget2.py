"""Phase B for M611: score three frozen budget-2 inference repeats per state."""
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
FIX = EXP / "M-611_retry1_fixtures"
FREEZE = EXP / "M-611_retry1_scoring_freeze.json"
PREDICTIONS = EXP / "M-611_retry1_prediction_rows.json"
OUTPUT = EXP / "M-611_retry1_scoring_rows.json"
RESULTS = EXP / "M-611_retry1_results.json"
HELPER = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-context-bound.exe"
MACONDO = REPO / ".tools" / "macondo-v0.13.9"
ORT = REPO / ".tools" / "onnxruntime-v1.29.1" / "onnxruntime-win-x64-1.29.1" / "lib" / "onnxruntime.dll"
SEED = "2fa13e9be3008246a0f0a50758986be0721844adc317cb0313e69f549ae0f6be"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def percentile(values: list[float], p: float) -> float:
    at = (len(values) - 1) * p
    lo, hi = math.floor(at), math.ceil(at)
    return values[lo] if lo == hi else values[lo] * (hi - at) + values[hi] * (at - lo)


def inference_signature(metrics: dict | None):
    metrics = metrics or {}
    infer = metrics.get("inference") or {}
    return {
        "inference": {k: v for k, v in infer.items() if k != "infer_elapsed_nanos"},
        "inferred_racks": metrics.get("inferred_racks"),
    }


def main() -> int:
    if OUTPUT.exists() or RESULTS.exists():
        raise FileExistsError("refusing to overwrite M611 scoring outputs")
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    for relative, expected in frozen["sha256"].items():
        if digest(REPO / relative) != expected:
            raise RuntimeError(f"M611 scoring input changed: {relative}")
    predictions = json.loads(PREDICTIONS.read_text(encoding="utf-8"))
    if predictions.get("status") != "PREDICTIONS_FROZEN" or predictions.get("true_leave_labels_read") is not False:
        raise RuntimeError("M611 Phase A is not complete and label blind")
    manifest = json.loads((FIX / "fixture_manifest.json").read_text(encoding="utf-8"))
    truth = json.loads((FIX / "true_leaves.json").read_text(encoding="utf-8"))
    pred_map = {(r["game_index"], r["repeat"]): r for r in predictions["predictions"]}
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
    rows = []
    started = time.monotonic()
    for fixture in manifest:
        stem = f"seed{fixture['seed']}_game{fixture['game_index']}"
        cgp, gcg = FIX / f"{stem}.cgp", FIX / f"{stem}.gcg"
        expected = f"HISTORY_PARITY: PASS events={fixture['turn_index']} onturn=0 bag={fixture['bag_count'] + 7}"
        for repeat in range(3):
            pred = pred_map[(fixture["game_index"], repeat)]
            t0 = time.monotonic()
            try:
                proc = subprocess.run([str(HELPER), str(cgp), "SIMMING_INFER_BOT", str(gcg)], cwd=MACONDO,
                                     env=dict(env, MACONDO_BOT_TRUE_LEAVE=truth[stem]),
                                     capture_output=True, text=True, timeout=8)
                stdout, stderr, rc, timed_out = proc.stdout, proc.stderr, proc.returncode, False
            except subprocess.TimeoutExpired as exc:
                stdout = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                stderr = exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
                rc, timed_out = None, True
            parity = next((line for line in stdout.splitlines() if line.startswith("HISTORY_PARITY:")), None)
            raw = next((line[len("METRICS_JSON:"):] for line in stdout.splitlines()
                        if line.startswith("METRICS_JSON:")), None)
            metrics = json.loads(raw) if raw else None
            play = next((line.split("PLAY:", 1)[1].strip() for line in stdout.splitlines()
                         if line.startswith("PLAY:")), None)
            rows.append({
                "seed": fixture["seed"], "game_index": fixture["game_index"],
                "turn_index": fixture["turn_index"], "repeat": repeat,
                "return_code": rc, "timed_out": timed_out,
                "process_wall_seconds": time.monotonic() - t0,
                "history_parity": parity, "expected_history_parity": expected,
                "phase_a_inference_signature": inference_signature(pred.get("metrics")),
                "phase_b_inference_signature": inference_signature(metrics),
                "inference_parity": inference_signature(pred.get("metrics")) == inference_signature(metrics),
                "phase_a_move": pred.get("play"), "phase_b_move": play,
                "metrics": metrics, "stdout": stdout, "stderr": stderr,
            })
        if time.monotonic() - started > 900:
            break
    groups = []
    manifest_by_index = {r["game_index"]: r for r in manifest}
    for fixture in manifest:
        group = [r for r in rows if r["game_index"] == fixture["game_index"]]
        if len(group) != 3:
            continue
        scores = [(r.get("metrics") or {}).get("true_leave_score") for r in group]
        lifts = [s.get("lift_bits") if s else None for s in scores]
        phase_a_group = [r for r in pred_map.values() if r["game_index"] == fixture["game_index"]]
        signatures = [r["phase_b_inference_signature"] for r in group]
        all_six_signatures = [inference_signature(r.get("metrics")) for r in phase_a_group + group]
        times = [((r.get("metrics") or {}).get("inference") or {}).get("infer_elapsed_nanos", 0) / 1e9 for r in group]
        phase_a_times = [((r.get("metrics") or {}).get("inference") or {}).get("infer_elapsed_nanos", 0) / 1e9
                         for r in pred_map.values() if r["game_index"] == fixture["game_index"]]
        sim_counts = [((r.get("metrics") or {}).get("inference") or {}).get("sim_count") for r in group]
        phase_a_sims = [((r.get("metrics") or {}).get("inference") or {}).get("sim_count")
                        for r in pred_map.values() if r["game_index"] == fixture["game_index"]]
        history_ok = all(r["history_parity"] == r["expected_history_parity"] for r in group)
        call_integrity = all(r["return_code"] == 0 and not r["timed_out"] for r in group)
        group_integrity = (len(phase_a_group) == 3 and len(group) == 3 and call_integrity and history_ok
                           and all(r["inference_parity"] for r in group)
                           and all(signature == all_six_signatures[0] for signature in all_six_signatures)
                           and signatures.count(signatures[0]) == 3
                           and all(score is not None for score in scores)
                           and scores.count(scores[0]) == 3)
        compute_ok = (len(sim_counts) == 3 and len(phase_a_sims) == 3
                      and all(value == 2 for value in sim_counts + phase_a_sims)
                      and len(times) == 3 and len(phase_a_times) == 3
                      and statistics_median(times + phase_a_times) < 2.25)
        groups.append({
            "seed": fixture["seed"], "game_index": fixture["game_index"],
            "group_integrity_pass": group_integrity, "compute_pass": compute_ok,
            "phase_b_score_repeatability_pass": len(scores) == 3 and scores.count(scores[0]) == 3 and scores[0] is not None,
            "lift_bits_repeats": lifts,
            "mean_lift_bits": sum(float(x) for x in lifts) / 3 if len(lifts) == 3 and all(x is not None for x in lifts) else None,
            "phase_a_inference_seconds": phase_a_times, "phase_b_inference_seconds": times,
            "phase_a_sim_counts": phase_a_sims, "phase_b_sim_counts": sim_counts,
        })
    n = len(manifest)
    all_rows_complete = len(rows) == 3 * n and len(groups) == n
    integrity_pass = all_rows_complete and all(g["group_integrity_pass"] for g in groups)
    cost_passes = sum(g["compute_pass"] for g in groups)
    group_lifts = [g["mean_lift_bits"] for g in groups]
    valid_lifts = [float(x) for x in group_lifts if x is not None]
    mean_lift = sum(valid_lifts) / len(valid_lifts) if len(valid_lifts) == n else None
    rng = random.Random(611)
    boots = sorted(sum(valid_lifts[rng.randrange(n)] for _ in range(n)) / n for _ in range(20_000)) if len(valid_lifts) == n else []
    ci = [percentile(boots, .025), percentile(boots, .975)] if boots else [None, None]
    gate = n >= 15 and integrity_pass and cost_passes >= math.ceil(.8 * n) and ci[0] is not None and ci[0] > 0
    result = {
        "experiment_id": "M-611", "attempt": "retry1",
        "classification": "fresh_held_out_rack_prediction_not_strength_evidence",
        "scoring_freeze_sha256": digest(FREEZE), "prediction_rows_sha256": digest(PREDICTIONS),
        "scoring_rows_sha256": None, "groups": n, "calls": len(rows),
        "integrity_pass": integrity_pass, "compute_feasible_groups": cost_passes,
        "compute_feasibility_required": math.ceil(.8 * n), "mean_group_lift_bits": mean_lift,
        "game_cluster_bootstrap_ci95": ci, "bootstrap_replicates": len(boots), "bootstrap_seed": 611,
        "predictive_gate_pass": gate, "strength_inference": False,
        "default_or_champion_change": False, "group_rows": groups,
        "elapsed_seconds": time.monotonic() - started,
    }
    OUTPUT.write_text(json.dumps({"experiment_id": "M-611", "attempt": "retry1", "rows": rows}, indent=2) + "\n", encoding="utf-8")
    result["scoring_rows_sha256"] = digest(OUTPUT)
    RESULTS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity_pass": integrity_pass, "groups": n, "calls": len(rows),
                      "compute_feasible_groups": cost_passes, "mean_group_lift_bits": mean_lift,
                      "ci95": ci, "predictive_gate_pass": gate,
                      "result": str(RESULTS)}))
    return 0


def statistics_median(values: list[float]) -> float:
    values = sorted(values)
    if not values:
        return math.inf
    middle = len(values) // 2
    return values[middle] if len(values) % 2 else (values[middle - 1] + values[middle]) / 2


if __name__ == "__main__":
    raise SystemExit(main())
