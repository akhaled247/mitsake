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
RESULT = EXP / "M1283_depth1_common_random_numbers.json"
AUDIT = EXP / "M1283_depth1_common_random_numbers_audit.json"


def bootstrap(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19499]]


def main() -> int:
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    prior0 = json.loads(M1280.read_text(encoding="utf-8-sig"))
    prior1 = json.loads(M1282.read_text(encoding="utf-8-sig"))
    if result["status"] != "COMPLETE_DEVELOPMENT_SCREEN" or result["outcomes_read"] is not False:
        raise RuntimeError("M1283 status/outcome firewall mismatch")
    clusters = list(map(int, result["selected_clusters"]))
    if len(clusters) != 12 or len(set(clusters)) != 12:
        raise RuntimeError("M1283 selected cluster count mismatch")
    if set(clusters) & set(prior0["selected_clusters"]) or set(clusters) & set(prior1["selected_clusters"]):
        raise RuntimeError("M1283 clusters overlap a prior screen")
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != result["source_sha256"]:
        raise RuntimeError("M1283 source hash mismatch")
    independent_reduction, actual_reduction, change_rates = [], [], []
    for row in result["rows"]:
        ids = row["root_ids"]
        if len(ids) != 6 or len(row["d1_values_by_world"]) != 6:
            raise RuntimeError("M1283 root pool mismatch")
        if any(len(values) != 32 for values in row["d1_values_by_world"]):
            raise RuntimeError("M1283 world matrix width mismatch")
        calculated = [statistics.fmean(values) for values in row["d1_values_by_world"]]
        if any(abs(a - b) > 1e-10 for a, b in zip(calculated, row["d1_means"], strict=True)):
            raise RuntimeError("M1283 reference means mismatch")
        best = max(range(6), key=lambda i: (calculated[i], -i))
        if best != int(row["d1_best_index"]):
            raise RuntimeError("M1283 reference best index mismatch")
        counts = row["actual_root_counts"]
        if set(counts) != {"independent", "paired"} or any(sum(v.values()) != 16 for v in counts.values()):
            raise RuntimeError("M1283 actual arm counts mismatch")
        if any(root not in ids for values in counts.values() for root in values):
            raise RuntimeError("M1283 actual choice fell outside equity-six")
        independent_reduction.append(float(row["simulated_independent_regret"])
                                     - float(row["simulated_paired_regret"]))
        actual = row["actual_mean_d1_regret"]
        if actual["independent"] is None or actual["paired"] is None:
            raise RuntimeError("M1283 actual reference regret missing")
        actual_reduction.append(float(actual["independent"]) - float(actual["paired"]))
        change_rates.append(float(row["paired_action_change_rate"]))
    sim_mean = statistics.fmean(independent_reduction)
    sim_ci = bootstrap(independent_reduction, 128309042)
    actual_mean = statistics.fmean(actual_reduction)
    actual_ci = bootstrap(actual_reduction, 128309043)
    if abs(sim_mean - float(result["independent_minus_paired_regret_reduction"])) > 1e-12:
        raise RuntimeError("M1283 simulated mean mismatch")
    if any(abs(a - b) > 1e-12 for a, b in zip(sim_ci, result["simulated_reduction_cluster_bootstrap_95_ci"], strict=True)):
        raise RuntimeError("M1283 simulated CI mismatch")
    if abs(actual_mean - float(result["actual_independent_minus_paired_d1_regret"])) > 1e-12:
        raise RuntimeError("M1283 actual mean mismatch")
    if any(abs(a - b) > 1e-12 for a, b in zip(actual_ci, result["actual_regret_reduction_cluster_bootstrap_95_ci"], strict=True)):
        raise RuntimeError("M1283 actual CI mismatch")
    audit = {
        "experiment": "M1283", "status": "AUDIT_PASS", "clusters": clusters,
        "all_roots_covered": 6, "worlds_per_root": 32,
        "simulated_independent_minus_paired_regret": sim_mean,
        "simulated_cluster_bootstrap_95_ci": sim_ci,
        "actual_independent_minus_paired_regret": actual_mean,
        "actual_cluster_bootstrap_95_ci": actual_ci,
        "mean_action_change_rate": statistics.fmean(change_rates),
        "outcome_rows_read": 0,
    }
    with AUDIT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2)
        stream.write("\n")
    print(json.dumps(audit, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
