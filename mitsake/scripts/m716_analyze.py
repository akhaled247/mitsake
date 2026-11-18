"""Integrity audit and preregistered regret analysis for M716."""
from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
COHORT = EXP / "M-716_target_cohort.json"
RESULTS = EXP / "M-716_target_results.json"
ROWS = EXP / "M-716_target_rows.jsonl"
OUT = EXP / "M-716_target_analysis.json"
MODEL_FREEZE = EXP / "M-716_contextual_model_freeze.json"
NROOTS, NACTIONS, CALLS = 20, 12, 1536


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def audit():
    cohort = json.loads(COHORT.read_text(encoding="utf-8")); result = json.loads(RESULTS.read_text(encoding="utf-8"))
    cb = dict(cohort); ch = cb.pop("cohort_sha256", None)
    rb = dict(result); rh = rb.pop("results_sha256", None)
    if (cohort.get("status") != "COHORT_FROZEN" or cohort.get("root_count") != NROOTS
            or ch != canonical_sha(cb)):
        raise ValueError("M716 target cohort integrity/quota failure")
    if (result.get("status") != "COMPLETE" or result.get("roots_complete") != NROOTS
            or rh != canonical_sha(rb) or result.get("cohort_sha256") != ch):
        raise ValueError("M716 result integrity/quota/cohort linkage failure")
    if result.get("root_rows_sha256") != sha(ROWS):
        raise ValueError("M716 durable root-row stream checksum mismatch")
    lines = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line.strip()]
    if lines != result.get("roots") or len(lines) != NROOTS:
        raise ValueError("M716 durable row stream differs from final result")
    model_doc = json.loads(MODEL_FREEZE.read_text(encoding="utf-8")); mb = dict(model_doc)
    mh = mb.pop("model_sha256", None)
    if mh != canonical_sha(mb) or mh != result.get("contextual_model_sha256"):
        raise ValueError("M716 interaction model linkage invalid")
    seeds, worlds, eval_ids = set(), set(), set()
    for i, (src, row) in enumerate(zip(cohort["roots"], lines, strict=True)):
        seed, turn = int(src["source_seed"]), int(src["turn_index"])
        if (seed, turn) != (int(row["source_seed"]), int(row["turn_index"])):
            raise ValueError(f"M716 root provenance mismatch at {i}")
        if seed in seeds or not 7160201 <= seed <= 7160500:
            raise ValueError("M716 source seed repeated/out of frame")
        seeds.add(seed)
        if row["evaluations"] != CALLS or row["per_action_counts"] != [128] * NACTIONS:
            raise ValueError("M716 unequal/incomplete reference calls")
        for field in ("context_prediction", "additive_prediction", "reference_candidate_means"):
            if len(row[field]) != NACTIONS or not np.isfinite(row[field]).all():
                raise ValueError(f"M716 invalid {field} at root {i}")
        vals = [row[k] for k in ("context_regret", "additive_regret", "equity_regret", "inference_ms")]
        if not np.isfinite(vals).all() or min(vals[:3]) < -1e-9:
            raise ValueError(f"M716 invalid regret or inference at root {i}")
        if (len(row["world_ids"]) != 128 or len(set(row["world_ids"])) != 128
                or len(row["evaluator_ids"]) != 128 or len(set(row["evaluator_ids"])) != 128
                or len(row["world_digests"]) != 128):
            raise ValueError(f"M716 world/evaluator identifiers incomplete at root {i}")
        if worlds.intersection(row["world_ids"]) or eval_ids.intersection(row["evaluator_ids"]):
            raise ValueError("M716 RNG identifiers collide across roots")
        worlds.update(row["world_ids"]); eval_ids.update(row["evaluator_ids"])
    return cohort, result, lines


def bootstrap(values: list[float]) -> list[float]:
    x = np.asarray(values, dtype=np.float64); rng = np.random.default_rng(7160001)
    draws = np.mean(rng.choice(x, size=(10_000, len(x)), replace=True), axis=1)
    return [float(np.quantile(draws, .025)), float(np.quantile(draws, .975))]


def main():
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M716 one-shot analysis")
    cohort, result, rows = audit()
    primary = [float(r["context_regret"] - r["equity_regret"]) for r in rows]
    mechanism = [float(r["context_regret"] - r["additive_regret"]) for r in rows]
    ci, mechanism_ci = bootstrap(primary), bootstrap(mechanism)
    infer = [float(r["inference_ms"]) for r in rows]
    runtime_pass = float(np.quantile(infer, .95)) <= 100.0
    mean = statistics.fmean(primary)
    advance = len(rows) >= 16 and mean <= -1.0 and ci[1] < 0 and runtime_pass
    against = len(rows) >= 16 and ci[0] > 0
    gate = "ADVANCE" if advance else "EVIDENCE_AGAINST" if against else "INCONCLUSIVE"
    report = {"experiment": "M716", "status": "ANALYZED", "integrity": "PASS",
              "roots_complete": len(rows), "primary_contrast": "contextual_ridge_minus_static_equity_simple_regret",
              "mean_regret_delta": mean, "root_bootstrap_95": ci,
              "contextual_minus_additive_mean_regret": statistics.fmean(mechanism),
              "contextual_minus_additive_bootstrap_95": mechanism_ci,
              "bootstrap_seed": 7160001, "bootstrap_replicates": 10_000,
              "contextual_mean_regret": statistics.fmean(float(r["context_regret"]) for r in rows),
              "additive_mean_regret": statistics.fmean(float(r["additive_regret"]) for r in rows),
              "equity_mean_regret": statistics.fmean(float(r["equity_regret"]) for r in rows),
              "contextual_oracle_match_rate": statistics.fmean(float(r["context_choice"] == r["oracle_choice"]) for r in rows),
              "additive_oracle_match_rate": statistics.fmean(float(r["additive_choice"] == r["oracle_choice"]) for r in rows),
              "equity_oracle_match_rate": statistics.fmean(float(r["equity_choice"] == r["oracle_choice"]) for r in rows),
              "inference_p95_ms": float(np.quantile(infer, .95)),
              "runtime_guard": "PASS" if runtime_pass else "FAIL",
              "advance_gate": gate,
              "generator_profile_mean_delta": {
                  p: statistics.fmean(float(r["context_regret"]-r["equity_regret"])
                                      for r in rows if r["generator_profile"] == p)
                  for p in sorted({r["generator_profile"] for r in rows})},
              "interpretation_limit": "local fixed-depth evaluator on fixed top-12 support; not game strength"}
    report["analysis_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
