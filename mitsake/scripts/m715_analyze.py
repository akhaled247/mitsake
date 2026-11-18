"""One-shot integrity audit and registered M715 root-regret analysis."""
from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-715_target_cohort.json"
RESULTS = EXP / "M-715_target_results.json"
OUT = EXP / "M-715_target_analysis.json"
MODEL = EXP / "M-714_model_freeze.json"
QUOTA, ACTIONS, CALLS = 20, 12, 1536


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def audit() -> tuple[dict, dict]:
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    cb = dict(cohort); ch = cb.pop("cohort_sha256", None)
    rb = dict(results); rh = rb.pop("results_sha256", None)
    if cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != QUOTA or ch != canonical_sha(cb):
        raise ValueError("M715 cohort quota/status/checksum invalid")
    if results.get("status") != "COMPLETE" or results.get("roots_complete") != QUOTA or rh != canonical_sha(rb):
        raise ValueError("M715 result status/quota/checksum invalid")
    if results.get("cohort_sha256") != ch or results.get("m714_model_file_sha256") != sha(MODEL):
        raise ValueError("M715 result/cohort/model file linkage invalid")
    model = json.loads(MODEL.read_text(encoding="utf-8")); mb = dict(model)
    embedded = mb.pop("model_sha256", None)
    if embedded != canonical_sha(mb) or embedded != results.get("m714_model_embedded_sha256"):
        raise ValueError("M715 embedded M714 model digest invalid")
    if len(results.get("roots", [])) != QUOTA or len(cohort.get("roots", [])) != QUOTA:
        raise ValueError("M715 root count mismatch")
    seen_seeds = set(); all_worlds, all_eval_ids = set(), set()
    frame_lo, frame_hi = cohort["seed_frame"]
    for index, (src, row) in enumerate(zip(cohort["roots"], results["roots"], strict=True)):
        seed, turn = int(src["source_seed"]), int(src["turn_index"])
        if seed != int(row["source_seed"]) or turn != int(row["turn_index"]):
            raise ValueError(f"M715 source/result ordering mismatch at root {index}")
        if not frame_lo <= seed <= frame_hi or seed in seen_seeds:
            raise ValueError("M715 source seed outside frame or duplicated")
        seen_seeds.add(seed)
        if row["evaluations"] != CALLS or row["per_action_counts"] != [128] * ACTIONS:
            raise ValueError("M715 root action budgets are unequal or incomplete")
        if (len(row["predictions"]) != ACTIONS or len(row["reference_candidate_means"]) != ACTIONS
                or not np.isfinite(row["predictions"]).all()
                or not np.isfinite(row["reference_candidate_means"]).all()
                or not np.isfinite([row["model_regret"], row["equity_regret"], row["inference_ms"]]).all()):
            raise ValueError("M715 root contains malformed or nonfinite values")
        if len(row["world_ids"]) != 128 or len(set(row["world_ids"])) != 128:
            raise ValueError("M715 root world identifiers are incomplete/duplicated")
        if len(row["evaluator_ids"]) != 128 or len(set(row["evaluator_ids"])) != 128:
            raise ValueError("M715 root evaluator identifiers are incomplete/duplicated")
        if len(row["world_digests"]) != 128:
            raise ValueError("M715 root world digest coverage incomplete")
        if all_worlds.intersection(row["world_ids"]) or all_eval_ids.intersection(row["evaluator_ids"]):
            raise ValueError("M715 world/evaluator IDs collide across roots")
        all_worlds.update(row["world_ids"]); all_eval_ids.update(row["evaluator_ids"])
        if row["model_choice"] not in range(ACTIONS) or row["equity_choice"] not in range(ACTIONS):
            raise ValueError("M715 selected action index out of support")
        if row["model_regret"] < -1e-9 or row["equity_regret"] < -1e-9:
            raise ValueError("M715 simple regret cannot be negative")
    return cohort, results


def bootstrap(values: list[float]) -> list[float]:
    data = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(7150001)
    means = np.mean(rng.choice(data, size=(10_000, len(data)), replace=True), axis=1)
    return [float(np.quantile(means, .025)), float(np.quantile(means, .975))]


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M715 one-shot analysis")
    cohort, results = audit()
    rows = results["roots"]
    delta = [float(r["model_regret"] - r["equity_regret"]) for r in rows]
    ci = bootstrap(delta)
    n = len(rows)
    inference = [float(r["inference_ms"]) for r in rows]
    runtime_pass = float(np.quantile(inference, .95)) <= 100.0
    advance = n >= 16 and statistics.fmean(delta) <= -1.0 and ci[1] < 0 and runtime_pass
    against = n >= 16 and ci[0] > 0
    if n < 16:
        gate = "INSUFFICIENT_ROOTS"
    elif advance:
        gate = "ADVANCE"
    elif against:
        gate = "EVIDENCE_AGAINST"
    else:
        gate = "INCONCLUSIVE"
    report = {"experiment": "M715", "status": "ANALYZED", "integrity": "PASS",
              "target_roots": n,
              "primary_contrast": "frozen_M714_model_minus_static_equity_simple_regret",
              "mean_regret_delta": statistics.fmean(delta),
              "root_bootstrap_95": ci, "bootstrap_seed": 7150001,
              "bootstrap_replicates": 10_000,
              "model_mean_regret": statistics.fmean(float(r["model_regret"]) for r in rows),
              "equity_mean_regret": statistics.fmean(float(r["equity_regret"]) for r in rows),
              "model_oracle_match_rate": statistics.fmean(float(r["model_choice"] == r["oracle_choice"]) for r in rows),
              "equity_oracle_match_rate": statistics.fmean(float(r["equity_choice"] == r["oracle_choice"]) for r in rows),
              "model_inference_p95_ms": float(np.quantile(inference, .95)),
              "mean_inference_ms": statistics.fmean(inference),
              "runtime_guard": "PASS" if runtime_pass else "FAIL",
              "advance_gate": gate,
              "opponent_profile_mean_delta": {
                  profile: statistics.fmean(float(r["model_regret"]-r["equity_regret"])
                                            for r in rows if r["opponent_profile"] == profile)
                  for profile in sorted({r["opponent_profile"] for r in rows})},
              "search_seat_mean_delta": {
                  str(seat): statistics.fmean(float(r["model_regret"]-r["equity_regret"])
                                              for r in rows if r["search_seat"] == seat)
                  for seat in sorted({r["search_seat"] for r in rows})},
              "m714_model_file_sha256": results["m714_model_file_sha256"],
              "interpretation_limit": "frozen model transfer to one SearchAgent-generated root cohort; not strength evidence"}
    report["analysis_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
