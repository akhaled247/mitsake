#!/usr/bin/env python3
"""Integrity-gated analysis of M950 repeated-search stability and ranking."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
from collections import Counter
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-950"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ci(values: list[float], *, one_sided_upper: bool = False) -> dict:
    n = len(values)
    mean = statistics.mean(values)
    se = stats.sem(values)
    q = stats.t.ppf(0.95 if one_sided_upper else 0.975, n - 1)
    result = {"n_seed_clusters": n, "mean": mean, "confidence": 0.95}
    if not one_sided_upper:
        result["lower_95"] = mean - q * se
    result["upper_95"] = mean + q * se
    return result


def rank_corr(values: list[float], reference: list[float]) -> tuple[float, bool]:
    if len(set(values)) < 2 or len(set(reference)) < 2:
        return 0.0, True
    return float(stats.spearmanr(values, reference).statistic), False


def main() -> None:
    frozen = json.loads((EXP / "source_freeze.json").read_text())
    raw = json.loads((EXP / "raw_stability.json").read_text())
    errors: list[str] = []
    if raw["positions_sha256"] != frozen["positions_sha256"]:
        errors.append("position hash mismatch")
    if raw["lexicon_sha256"] != frozen["lexicon_sha256"]:
        errors.append("lexicon hash mismatch")
    if raw["extension_sha256"] != frozen["extension_sha256"]:
        errors.append("extension hash mismatch")
    if any(frozen["source_sha256"].get(k) != v for k, v in raw["source_sha256"].items()):
        errors.append("runtime source hash mismatch")
    positions = raw["positions"]
    seeds = set(range(9501001, 9501021))
    if len(positions) != 20 or {int(x["seed"]) for x in positions} != seeds:
        errors.append("position seed panel mismatch")
    per_position = []
    constant_correlations = {"independent": 0, "common_world": 0}
    for pos in positions:
        reference = pos["reference_mean_by_root"]
        ref_values = pos["reference_world_values_by_root"]
        if set(reference) != set(ref_values) or any(len(v) != 64 for v in ref_values.values()):
            errors.append(f"seed {pos['seed']}: incomplete reference matrix")
        reps = pos["replicates"]
        if len(reps) != 24:
            errors.append(f"seed {pos['seed']}: missing search replicates")
        support = None
        mode_corrs = {"independent": [], "common_world": []}
        mode_selected = {"independent": [], "common_world": []}
        mode_elapsed = {"independent": [], "common_world": []}
        for rep in reps:
            if set(("independent", "common_world")) - set(rep):
                errors.append(f"seed {pos['seed']}: missing arm in replicate")
                continue
            for mode in ("independent", "common_world"):
                result = rep[mode]
                roots = result["roots"]
                ids = [x["root_id"] for x in roots]
                if support is None:
                    support = ids
                elif ids != support:
                    errors.append(f"seed {pos['seed']}: support order changed")
                if len(ids) != len(set(ids)) or any(rid not in reference for rid in ids):
                    errors.append(f"seed {pos['seed']}: invalid root identity")
                if any(int(x["observed_trials"] or 0) != 8 for x in roots):
                    errors.append(f"seed {pos['seed']}: incomplete root visits")
                means = [float(x["mean_utility"]) for x in roots]
                ref = [float(reference[rid]) for rid in ids]
                if any(not math.isfinite(x) for x in means + ref):
                    errors.append(f"seed {pos['seed']}: non-finite root value")
                corr, is_constant = rank_corr(means, ref)
                mode_corrs[mode].append(corr)
                constant_correlations[mode] += int(is_constant)
                selected = result["selected_root_id"]
                if selected not in reference:
                    errors.append(f"seed {pos['seed']}: selected root absent from reference")
                mode_selected[mode].append(selected)
                mode_elapsed[mode].append(int(result["elapsed_ns"]))
        if support is not None and len(support) != pos["production_root_count"]:
            errors.append(f"seed {pos['seed']}: support count mismatch")
        if any(len(mode_corrs[m]) != 24 or len(mode_selected[m]) != 24 for m in mode_corrs):
            errors.append(f"seed {pos['seed']}: incomplete paired replicate vectors")
        if errors:
            continue
        modal = {m: Counter(mode_selected[m]).most_common(1)[0][1] / 24 for m in mode_selected}
        action_utility = {
            m: statistics.mean(reference[move] for move in mode_selected[m])
            for m in mode_selected
        }
        elapsed_mean = {m: statistics.mean(mode_elapsed[m]) for m in mode_elapsed}
        per_position.append({
            "seed": int(pos["seed"]),
            "rank_correlation_mean": {m: statistics.mean(mode_corrs[m]) for m in mode_corrs},
            "rank_correlation_delta_common_minus_independent": statistics.mean(mode_corrs["common_world"]) - statistics.mean(mode_corrs["independent"]),
            "selected_holdout_utility_mean": action_utility,
            "selected_holdout_utility_delta_common_minus_independent": action_utility["common_world"] - action_utility["independent"],
            "modal_action_share": modal,
            "modal_share_delta_common_minus_independent": modal["common_world"] - modal["independent"],
            "paired_action_agreement_rate": sum(a == b for a, b in zip(mode_selected["independent"], mode_selected["common_world"])) / 24,
            "mean_elapsed_ms": {m: elapsed_mean[m] / 1e6 for m in elapsed_mean},
            "common_independent_time_ratio": elapsed_mean["common_world"] / elapsed_mean["independent"],
            "candidate_count": pos["production_root_count"],
        })
    if errors:
        out = {"experiment_id": "M-950", "status": "INVALID", "integrity_pass": False, "integrity_errors": sorted(set(errors))}
        (EXP / "analysis.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        print(json.dumps(out, indent=2))
        raise SystemExit(2)

    rank_gain = [p["rank_correlation_delta_common_minus_independent"] for p in per_position]
    holdout_gain = [p["selected_holdout_utility_delta_common_minus_independent"] for p in per_position]
    modal_gain = [p["modal_share_delta_common_minus_independent"] for p in per_position]
    log_time_ratios = [math.log(p["common_independent_time_ratio"]) for p in per_position]
    rank_summary = ci(rank_gain)
    utility_summary = ci(holdout_gain)
    modal_summary = ci(modal_gain)
    log_time_summary = ci(log_time_ratios)
    time_upper = ci(log_time_ratios, one_sided_upper=True)["upper_95"]
    time_ratio = math.exp(statistics.mean(log_time_ratios))
    time_upper_ratio = math.exp(time_upper)
    stable_rank_gate = bool(rank_summary["mean"] >= 0.05 and rank_summary["lower_95"] > 0)
    utility_gate = bool(utility_summary["lower_95"] > -1.0)
    time_gate = bool(time_upper_ratio <= 1.02)
    result = {
        "experiment_id": "M-950",
        "status": "COMPLETE_DIAGNOSTIC",
        "integrity_pass": True,
        "integrity_errors": [],
        "interpretation": "Sampling-variance and candidate-ranking diagnostic only; no competitive claim or promotion.",
        "primary_rank_correlation_gain_common_minus_independent": rank_summary,
        "holdout_selected_utility_gain_common_minus_independent": utility_summary,
        "modal_action_share_gain_common_minus_independent": modal_summary,
        "geometric_decision_time_ratio_common_over_independent": time_ratio,
        "decision_time_ratio_one_sided_95_upper": time_upper_ratio,
        "constant_rank_vector_replicates": constant_correlations,
        "gates": {
            "rank_gain_at_least_0_05_and_lower95_positive": stable_rank_gate,
            "holdout_utility_lower95_above_minus1": utility_gate,
            "time_one_sided_upper_at_most_1_02": time_gate,
            "overall_diagnostic_signal": stable_rank_gate and utility_gate and time_gate,
            "promotion_authorized": False,
        },
        "per_position": per_position,
        "positions_sha256": raw["positions_sha256"],
        "raw_diagnostic_sha256": sha(EXP / "raw_stability.json"),
        "source_freeze_sha256": sha(EXP / "source_freeze.json"),
        "analysis_script_sha256": sha(Path(__file__).resolve()),
    }
    (EXP / "analysis.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in (
        "integrity_pass", "primary_rank_correlation_gain_common_minus_independent",
        "holdout_selected_utility_gain_common_minus_independent",
        "geometric_decision_time_ratio_common_over_independent", "gates",
    )}, indent=2))


if __name__ == "__main__":
    main()
