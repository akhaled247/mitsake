from __future__ import annotations

import hashlib
import json
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1272_panel_raw_turns.jsonl"
M1280 = EXP / "M1280_external_view_root_error_diagnostic.json"
M1282 = EXP / "M1282_depth1_sampling_bias_decomposition.json"
RESULT = EXP / "M1285_multifidelity_gap_feasibility.json"
AUDIT = EXP / "M1285_multifidelity_gap_feasibility_audit.json"
RUNNER = ROOT / "mitsake" / "scripts" / "m1285_multifidelity_gap_feasibility.py"
SEED = 128509041


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    ordered = sorted(values)
    draws = sorted(
        statistics.fmean(ordered[rng.randrange(len(ordered))] for _ in ordered)
        for _ in range(20_000)
    )
    return [draws[499], draws[19_499]]


def mean_regret(row: dict, estimator: str) -> float:
    d2 = row["depth2_values_by_world"]
    means = [statistics.fmean(values) for values in d2]
    best = max(range(6), key=lambda i: (means[i], -i))
    schedules = row["schedules"]
    losses = []
    for schedule in schedules:
        deep_ids = schedule["four_world_indices"]
        equal_ids = schedule["equal_cost_depth2_indices"]
        if estimator == "depth1_32":
            d1 = row["depth1_values_by_world"]
            values = [statistics.fmean(x) for x in d1]
        elif estimator == "depth2_equal_cost":
            values = [statistics.fmean(d2[i][j] for j in equal_ids) for i in range(6)]
        elif estimator == "depth2_4":
            values = [statistics.fmean(d2[i][j] for j in deep_ids) for i in range(6)]
        elif estimator == "multifidelity":
            d1 = row["depth1_values_by_world"]
            values = [
                statistics.fmean(d2[i][j] for j in deep_ids)
                + statistics.fmean(d1[i])
                - statistics.fmean(d1[i][j] for j in deep_ids)
                for i in range(6)
            ]
        else:
            raise ValueError(estimator)
        chosen = max(range(6), key=lambda i: (values[i], -i))
        losses.append(means[best] - means[chosen])
    return statistics.fmean(losses)


def main() -> int:
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    prior0 = json.loads(M1280.read_text(encoding="utf-8-sig"))
    prior1 = json.loads(M1282.read_text(encoding="utf-8-sig"))
    if result.get("status") != "COMPLETE_OUTCOME_BLIND_FEASIBILITY_SCREEN":
        raise RuntimeError("M1285 completion status mismatch")
    if result["source_sha256"] != sha(SOURCE) or result["runner_sha256"] != sha(RUNNER):
        raise RuntimeError("M1285 source or runner hash mismatch")
    clusters = list(map(int, result["selected_clusters"]))
    if len(clusters) != 12 or len(set(clusters)) != 12:
        raise RuntimeError("M1285 requires 12 unique clusters")
    if set(clusters) & set(map(int, prior0["selected_clusters"])):
        raise RuntimeError("M1285 overlaps M1280")
    if set(clusters) & set(map(int, prior1["selected_clusters"])):
        raise RuntimeError("M1285 overlaps M1282/M1283")
    if result["native_binary_sha256"] != sha(Path(result["native_binary_path"])):
        raise RuntimeError("M1285 native binary hash mismatch")

    estimator_names = ("depth1_32", "depth2_equal_cost", "depth2_4", "multifidelity")
    recomputed = {name: [] for name in estimator_names}
    correlations, affordable_counts, equal_cost_rates, true_best_change_rates = [], [], [], []
    gap_variances = {"depth2_equal_cost": [], "multifidelity": []}
    paired_differences = []
    for row in result["rows"]:
        if len(row["root_ids"]) != 6 or len(set(row["root_ids"])) != 6:
            raise RuntimeError("M1285 root support mismatch")
        d1, d2 = row["depth1_values_by_world"], row["depth2_values_by_world"]
        if len(d1) != 6 or len(d2) != 6 or any(len(v) != 32 for v in d1 + d2):
            raise RuntimeError("M1285 value matrix shape mismatch")
        schedules = row["schedules"]
        if len(schedules) != 64:
            raise RuntimeError("M1285 replicate count mismatch")
        c1, c2 = float(row["depth1_ms_per_root_world"]), float(row["depth2_ms_per_root_world"])
        budget = 32 * c1 + 4 * c2
        affordable = max(4, min(32, int(budget / c2)))
        if affordable != int(row["affordable_depth2_worlds"]):
            raise RuntimeError("M1285 equal-cost allocation mismatch")
        affordable_counts.append(affordable)
        means1 = [statistics.fmean(v) for v in d1]
        means2 = [statistics.fmean(v) for v in d2]
        gaps1 = [means1[a] - means1[b] for a in range(6) for b in range(a + 1, 6)]
        gaps2 = [means2[a] - means2[b] for a in range(6) for b in range(a + 1, 6)]
        corr = statistics.correlation(gaps1, gaps2)
        correlations.append(corr)
        if abs(corr - float(row["depth1_depth2_gap_correlation"])) > 1e-12:
            raise RuntimeError("M1285 pairwise gap correlation mismatch")

        full_best = max(range(6), key=lambda i: (means2[i], -i))
        mf_changes, old_metric_changes = 0, 0
        rep_gap_variances = {name: [] for name in gap_variances}
        for schedule in schedules:
            deep_ids = list(map(int, schedule["four_world_indices"]))
            equal_ids = list(map(int, schedule["equal_cost_depth2_indices"]))
            if len(deep_ids) != 4 or len(set(deep_ids)) != 4 or len(equal_ids) != affordable or len(set(equal_ids)) != affordable:
                raise RuntimeError("M1285 schedule shape mismatch")
            if any(i < 0 or i >= 32 for i in deep_ids + equal_ids):
                raise RuntimeError("M1285 schedule index out of range")
            estimates = {
                "depth1_32": means1,
                "depth2_equal_cost": [statistics.fmean(d2[i][j] for j in equal_ids) for i in range(6)],
                "depth2_4": [statistics.fmean(d2[i][j] for j in deep_ids) for i in range(6)],
                "multifidelity": [
                    statistics.fmean(d2[i][j] for j in deep_ids)
                    + means1[i]
                    - statistics.fmean(d1[i][j] for j in deep_ids)
                    for i in range(6)
                ],
            }
            choices = {name: max(range(6), key=lambda i: (est[i], -i)) for name, est in estimates.items()}
            for name, chosen in choices.items():
                recomputed[name].append(means2[full_best] - means2[chosen])
            equal_cost_rates.append(float(choices["depth2_equal_cost"] != full_best))
            old_metric_changes += int(choices["depth2_equal_cost"] != full_best)
            mf_changes += int(choices["multifidelity"] != choices["depth2_equal_cost"])
            for name in rep_gap_variances:
                est = estimates[name]
                errors = [
                    (est[a] - est[b]) - (means2[a] - means2[b])
                    for a in range(6) for b in range(a + 1, 6)
                ]
                rep_gap_variances[name].append(statistics.pvariance(errors))
        true_best_change_rates.append(mf_changes / len(schedules))
        for name in gap_variances:
            gap_variances[name].append(statistics.fmean(rep_gap_variances[name]))
        recomputed_row = {name: mean_regret(row, name) for name in estimator_names}
        for name in estimator_names:
            if abs(recomputed_row[name] - float(row["regret_by_estimator"][name])) > 1e-10:
                raise RuntimeError(f"M1285 regret mismatch for {name}")
            if abs(recomputed_row[name] - statistics.fmean(recomputed[name][-64:])) > 1e-10:
                raise RuntimeError(f"M1285 independent regret replay mismatch for {name}")
            recomputed[name].append(recomputed_row[name])
        paired_differences.append(
            recomputed_row["depth2_equal_cost"] - recomputed_row["multifidelity"]
        )

    top_regret = {name: statistics.fmean(recomputed[name]) for name in estimator_names}
    top_variance = {name: statistics.fmean(gap_variances[name]) for name in gap_variances}
    ci = bootstrap(paired_differences, SEED ^ 0x1285D)
    if any(abs(top_regret[name] - float(result["mean_regret_by_estimator"][name])) > 1e-10 for name in estimator_names):
        raise RuntimeError("M1285 aggregate regret mismatch")
    if any(abs(a - b) > 1e-10 for a, b in zip(ci, result["paired_minus_equal_cost_depth2_regret_ci"], strict=True)):
        raise RuntimeError("M1285 cluster bootstrap mismatch")
    if abs(statistics.fmean(correlations) - float(result["mean_gap_correlation"])) > 1e-12:
        raise RuntimeError("M1285 aggregate correlation mismatch")
    if any(abs(top_variance[name] - float(result["mean_gap_error_variance_by_estimator"][name])) > 1e-10 for name in gap_variances):
        raise RuntimeError("M1285 gap error variance mismatch")

    audit = {
        "experiment": "M1285",
        "status": "AUDIT_PASS_WITH_SECONDARY_METRIC_SEMANTIC_ISSUE",
        "source_hash_verified": True,
        "runner_hash_verified": True,
        "native_hash_verified": True,
        "clusters": clusters,
        "matrix_rows_verified": 12,
        "replicates_verified": 768,
        "mean_gap_correlation": statistics.fmean(correlations),
        "mean_affordable_depth2_worlds": statistics.fmean(affordable_counts),
        "mean_regret_by_estimator": top_regret,
        "pure_depth2_minus_multifidelity_regret_ci95": ci,
        "mean_gap_error_variance_by_estimator": top_variance,
        "multifidelity_vs_equal_cost_depth2_action_change_rate": statistics.fmean(true_best_change_rates),
        "runner_field_named_action_change_rate_vs_depth2_equal_cost": float(
            result["mean_action_change_rate_vs_depth2_equal_cost"]
        ),
        "runner_field_semantics": "This field actually reports the equal-cost depth2 sample's choice change against the full-32 depth2 reference; the name is incorrect.",
        "outcome_rows_read": 0,
    }
    with AUDIT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2)
        stream.write("\n")
    print(json.dumps(audit, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
