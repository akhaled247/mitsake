#!/usr/bin/env python3
"""Integrity-gated analysis of preregistered M948 shared-state diagnostics."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-948"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mean_ci(values: list[float]) -> dict:
    n = len(values)
    mean = statistics.mean(values)
    se = stats.sem(values)
    q = stats.t.ppf(0.975, n - 1)
    return {
        "n_seed_clusters": n,
        "mean": mean,
        "lower_95": mean - q * se,
        "upper_95": mean + q * se,
    }


def wilson(successes: int, n: int) -> list[float]:
    z = stats.norm.ppf(0.975)
    p = successes / n
    denominator = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [center - half, center + half]


def main() -> None:
    freeze = json.loads((EXP / "source_freeze.json").read_text())
    raw = json.loads((EXP / "raw_diagnostic.json").read_text())
    errors = []
    if raw["positions_sha256"] != freeze["positions_sha256"]:
        errors.append("position hash mismatch")
    if raw["lexicon_sha256"] != freeze["lexicon_sha256"]:
        errors.append("lexicon hash mismatch")
    if raw["extension_sha256"] != freeze["extension_sha256"]:
        errors.append("extension hash mismatch")
    if any(freeze["source_sha256"].get(k) != v for k, v in raw["source_sha256"].items()):
        errors.append("source hash mismatch")
    rows = raw["results"]
    expected = set(range(9481001, 9481021))
    if {int(r["seed"]) for r in rows} != expected or len(rows) != 20:
        errors.append("seed panel mismatch")
    for row in rows:
        if row["candidate_union_count"] != len(row["candidate_rows"]):
            errors.append(f"seed {row['seed']}: candidate count mismatch")
        for cand in row["candidate_rows"]:
            if len(cand["world_values"]) != 48 or len(cand["world_reply_scores"]) != 48:
                errors.append(f"seed {row['seed']}: incomplete world row")
            if any(not math.isfinite(float(v)) for v in cand["world_values"] + cand["world_reply_scores"]):
                errors.append(f"seed {row['seed']}: non-finite diagnostic value")
    if errors:
        result = {"experiment_id": "M-948", "status": "INVALID", "integrity_errors": sorted(set(errors))}
        (EXP / "analysis.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(json.dumps(result, indent=2))
        raise SystemExit(2)

    diffs_ref_prod = []
    diffs_ref_static = []
    diffs_ref_score = []
    reply_ref_prod = []
    coverage = 0
    static_ranks = []
    production_static_ranks = []
    legal_counts = []
    support_counts = []
    for row in rows:
        v = row["holdout_mean_utility"]
        r = row["holdout_mean_max_score_reply"]
        diffs_ref_prod.append(v["discovery_best_union"] - v["production_selected"])
        diffs_ref_static.append(v["discovery_best_union"] - v["static_equity_rank1"])
        diffs_ref_score.append(v["discovery_best_union"] - v["score_rank1"])
        reply_ref_prod.append(r["production_selected"] - r["discovery_best_union"])
        coverage += bool(row["discovery_best_in_production_support"])
        static_ranks.append(float(row["discovery_best_union_static_rank"]))
        production_static_ranks.append(float(row["production_static_equity_rank"]))
        legal_counts.append(int(row["legal_root_count"]))
        support_counts.append(int(row["production_root_count"]))

    result = {
        "experiment_id": "M-948",
        "status": "COMPLETE_DIAGNOSTIC",
        "integrity_pass": True,
        "integrity_errors": [],
        "interpretation": "Position-level two-ply diagnostic only; no competitive-strength or promotion claim.",
        "primary_holdout_utility_gap_discovery_best_minus_production": mean_ci(diffs_ref_prod),
        "holdout_utility_gap_discovery_best_minus_static_equity_rank1": mean_ci(diffs_ref_static),
        "holdout_utility_gap_discovery_best_minus_score_rank1": mean_ci(diffs_ref_score),
        "holdout_reply_score_cost_production_minus_discovery_best": mean_ci(reply_ref_prod),
        "candidate_coverage": {
            "successes": coverage,
            "n": len(rows),
            "rate": coverage / len(rows),
            "wilson_95_ci": wilson(coverage, len(rows)),
        },
        "discovery_best_static_equity_rank_median": statistics.median(static_ranks),
        "production_selected_static_equity_rank_median": statistics.median(production_static_ranks),
        "legal_root_count_median": statistics.median(legal_counts),
        "production_support_count_median": statistics.median(support_counts),
        "positions_sha256": raw["positions_sha256"],
        "raw_diagnostic_sha256": sha(EXP / "raw_diagnostic.json"),
        "source_freeze_sha256": sha(EXP / "source_freeze.json"),
        "analysis_script_sha256": sha(Path(__file__).resolve()),
        "per_seed": [
            {
                "seed": r["seed"],
                "holdout_gap_ref_minus_production": r["holdout_mean_utility"]["discovery_best_union"] - r["holdout_mean_utility"]["production_selected"],
                "holdout_gap_ref_minus_static": r["holdout_mean_utility"]["discovery_best_union"] - r["holdout_mean_utility"]["static_equity_rank1"],
                "candidate_covered": r["discovery_best_in_production_support"],
                "reference_static_rank": r["discovery_best_union_static_rank"],
                "production_static_rank": r["production_static_equity_rank"],
                "legal_count": r["legal_root_count"],
                "support_count": r["production_root_count"],
            }
            for r in sorted(rows, key=lambda x: x["seed"])
        ],
    }
    (EXP / "analysis.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in (
        "integrity_pass", "primary_holdout_utility_gap_discovery_best_minus_production",
        "holdout_utility_gap_discovery_best_minus_static_equity_rank1", "candidate_coverage",
    )}, indent=2))


if __name__ == "__main__":
    main()
