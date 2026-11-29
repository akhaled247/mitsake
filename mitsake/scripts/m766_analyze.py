"""Apply M766's frozen integrity rules to the preserved collector output."""
from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

ARMS = ("parallel_uniform_fixed12", "parallel_paired_sequential_halving")
EXPECTED = {
    ARMS[0]: [8] * 12,
    ARMS[1]: [2] * 6 + [6] * 3 + [14] + [26] * 2,
}


def validate(pair):
    reasons = []
    for arm in ARMS:
        result = pair["arms"][arm]
        if (len(result["root_ids"]) != 12 or not result["active"]
                or result["requested_calls"] != 96 or result["full"] != 96
                or result["fallback"] != 0 or result["cap_hit"]):
            reasons.append(f"{arm}:root_or_full_evaluation_accounting")
        if (sorted(result["visits"]) != sorted(EXPECTED[arm])
                or sorted(result["root_visits"]) != sorted(EXPECTED[arm])):
            reasons.append(f"{arm}:visit_schedule")
        if len(result["worker_jobs"]) != 16 or sum(result["worker_jobs"]) != 96:
            reasons.append(f"{arm}:worker_accounting")
        traces = result["root_task_elapsed_ns"]
        if (len(traces) != 12 or len(result["visits"]) != 12
                or any(len(samples) != visits or not all(value > 0 for value in samples)
                       for visits, samples in zip(result["visits"], traces))):
            reasons.append(f"{arm}:root_trace_visit_mapping")
    if pair["arms"][ARMS[0]]["root_ids"] != pair["arms"][ARMS[1]]["root_ids"]:
        reasons.append("ordered_root_ids_mismatch")
    return reasons


def geometric_mean(values):
    return math.exp(statistics.mean(math.log(value) for value in values)) if values else None


def main():
    vault = Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault" / "experiments"
    raw_path = vault / "M-766_collector_output.json"
    output_path = vault / "M-766_measurements.json"
    data = json.loads(raw_path.read_text(encoding="utf-8"))
    for pair in data["pairs"]:
        pair["invalid_reasons"] = validate(pair)
        pair["valid"] = not pair["invalid_reasons"]
    valid = [pair for pair in data["pairs"] if pair["valid"]]
    deltas = [pair["estimated_paired_minus_uniform_ns"] for pair in valid
              if pair["estimated_paired_minus_uniform_ns"] is not None]
    correlations = [pair["root_cost_visit_correlation"] for pair in valid
                    if pair["root_cost_visit_correlation"] is not None]
    cvs = [pair["root_cost_coefficient_of_variation"] for pair in valid
           if pair["root_cost_coefficient_of_variation"] is not None]
    data.update({
        "status": "DIAGNOSTIC_COMPLETE" if len(valid) >= 16 else "INCONCLUSIVE_FEASIBILITY",
        "valid_states": len(valid),
        "invalid_states": len(data["pairs"]) - len(valid),
        "estimated_workload_increase_states": sum(delta > 0 for delta in deltas),
        "mean_estimated_paired_minus_uniform_ns": statistics.mean(deltas) if deltas else None,
        "median_estimated_paired_minus_uniform_ns": statistics.median(deltas) if deltas else None,
        "median_root_cost_visit_correlation": statistics.median(correlations) if correlations else None,
        "median_root_cost_coefficient_of_variation": statistics.median(cvs) if cvs else None,
        "validation_correction": {
            "reason": "The collector compared paired visits in candidate order against a sorted-count schedule. The preregistered integrity rule specifies the sorted multiset; this analysis applies that rule to unchanged raw observations.",
            "criterion_changed": False,
            "raw_collector_output": raw_path.name,
        },
    })
    for metric in ("observed_total_task_elapsed_ns", "wall_seconds", "process_cpu_seconds",
                   "estimated_total_task_elapsed_ns"):
        ratios = [pair[metric][ARMS[1]] / pair[metric][ARMS[0]] for pair in valid]
        data.setdefault("descriptive_arm_ratios", {})[metric] = {
            "geometric_mean_paired_over_uniform": geometric_mean(ratios),
            "median_paired_over_uniform": statistics.median(ratios) if ratios else None,
            "paired_larger_states": sum(value > 1 for value in ratios),
            "valid_states": len(ratios),
        }
    output_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": data["status"],
        "valid_states": data["valid_states"],
        "invalid_states": data["invalid_states"],
        "estimated_workload_increase_states": data["estimated_workload_increase_states"],
        "mean_estimated_paired_minus_uniform_ns": data["mean_estimated_paired_minus_uniform_ns"],
        "ratios": data["descriptive_arm_ratios"],
    }, indent=2))


if __name__ == "__main__":
    main()
