from __future__ import annotations

import json
import hashlib
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SOURCE = EXP / "M1272_panel_raw_turns.jsonl"
M1280 = EXP / "M1280_external_view_root_error_diagnostic.json"
RESULT = EXP / "M1282_depth1_sampling_bias_decomposition.json"
OUTPUT = EXP / "M1282_depth1_sampling_bias_audit.json"


def ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed)
    draws = sorted(statistics.fmean(values[rng.randrange(len(values))] for _ in values)
                   for _ in range(20_000))
    return [draws[499], draws[19499]]


def main() -> int:
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    prior = json.loads(M1280.read_text(encoding="utf-8-sig"))
    if result["status"] != "COMPLETE_OUTCOME_BLIND_DIAGNOSTIC" or result["outcomes_read"] is not False:
        raise RuntimeError("M1282 status/outcome firewall mismatch")
    selected = list(map(int, result["selected_clusters"]))
    if len(selected) != 12 or len(set(selected)) != 12 or set(selected) & set(prior["selected_clusters"]):
        raise RuntimeError("M1282 source clusters are not disjoint from M1280")
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != result["source_sha256"]:
        raise RuntimeError("source hash mismatch")

    metrics = {key: [] for key in (
        "four_trial_sampling_regret_d1", "depth1_best_depth2_regret", "depth2_omission_delta",
        "depth1_depth2_action_gap_correlation", "raw_modal_d1_regret", "guarded_modal_d1_regret",
        "raw_modal_d2_regret", "guarded_modal_d2_regret")}
    override_changes = 0
    outside = 0
    for row in result["rows"]:
        ids = row["root_ids"]
        if len(row["depth1_values_by_world"]) != len(ids) or len(row["depth2_values_by_world"]) != len(ids):
            raise RuntimeError("root matrix width mismatch")
        if any(len(values) != 32 for values in row["depth1_values_by_world"] + row["depth2_values_by_world"]):
            raise RuntimeError("root matrix world count mismatch")
        if set(row["actual_root_counts"]) != {"raw", "guarded"} or any(
            sum(counts.values()) != 16 for counts in row["actual_root_counts"].values()
        ):
            raise RuntimeError("repeated choice count mismatch")
        d1_best, d2_best = row["depth1_best_index"], row["depth2_best_union_index"]
        d1, d2 = row["depth1_means"], row["depth2_means"]
        if len(d1) != len(ids) or len(d2) != len(ids):
            raise RuntimeError("root means width mismatch")
        d1_calc = [statistics.fmean(values) for values in row["depth1_values_by_world"]]
        d2_calc = [statistics.fmean(values) for values in row["depth2_values_by_world"]]
        if any(abs(a - b) > 1e-10 for a, b in zip(d1, d1_calc, strict=True)) or any(
            abs(a - b) > 1e-10 for a, b in zip(d2, d2_calc, strict=True)
        ):
            raise RuntimeError("root means do not match the saved world matrices")
        if max(range(6), key=lambda i: (d1[i], -i)) != d1_best:
            raise RuntimeError("depth1 best-root index mismatch")
        if max(range(len(ids)), key=lambda i: (d2[i], -i)) != d2_best:
            raise RuntimeError("depth2 best-root index mismatch")
        metrics["four_trial_sampling_regret_d1"].append(float(row["four_trial_sampling_regret_d1"]))
        metrics["depth1_best_depth2_regret"].append(float(row["depth1_best_depth2_regret"]))
        metrics["depth2_omission_delta"].append(float(row["depth2_omission_delta"]))
        metrics["depth1_depth2_action_gap_correlation"].append(float(row["depth1_depth2_action_gap_correlation"]))
        override_changes += int(bool(row["override_modal_changed"]))
        outside += int(d2_best >= 6)
        for variant, name in (("raw", "raw"), ("guarded", "guarded")):
            index = ids.index(row["actual_modal_roots"][variant]) if row["actual_modal_roots"][variant] in ids else None
            metrics[f"{name}_modal_d1_regret"].append(None if index is None else max(0.0, d1[d1_best] - d1[index]))
            metrics[f"{name}_modal_d2_regret"].append(None if index is None else max(0.0, d2[d2_best] - d2[index]))

    result_metrics = {
        "mean_four_trial_sampling_regret_d1": statistics.fmean(metrics["four_trial_sampling_regret_d1"]),
        "mean_depth1_best_depth2_regret": statistics.fmean(metrics["depth1_best_depth2_regret"]),
        "mean_depth2_omission_delta": statistics.fmean(metrics["depth2_omission_delta"]),
        "depth2_best_outside_equity6": outside,
        "mean_action_gap_correlation": statistics.fmean(metrics["depth1_depth2_action_gap_correlation"]),
        "override_modal_changes": override_changes,
    }
    for key, expected in result_metrics.items():
        if isinstance(expected, float):
            if abs(float(result[key]) - expected) > 1e-12:
                raise RuntimeError(f"aggregate mismatch: {key}")
        elif int(result[key]) != expected:
            raise RuntimeError(f"aggregate mismatch: {key}")
    for name in ("raw", "guarded"):
        key = f"{name}_modal_d1_regret"
        valid = [value for value in metrics[key] if value is not None]
        result_metrics[f"mean_{name}_modal_d1_regret"] = statistics.fmean(valid)
        key2 = f"{name}_modal_d2_regret"
        valid2 = [value for value in metrics[key2] if value is not None]
        result_metrics[f"mean_{name}_modal_d2_regret"] = statistics.fmean(valid2)
    differences = [guard - raw for raw, guard in zip(
        metrics["raw_modal_d2_regret"], metrics["guarded_modal_d2_regret"], strict=True)
        if raw is not None and guard is not None]
    result_metrics["guarded_minus_raw_modal_depth2_regret"] = statistics.fmean(differences)
    result_metrics["guarded_minus_raw_modal_depth2_regret_ci"] = ci(differences, 128209045)
    audit = {"experiment": "M1282", "status": "AUDIT_PASS", "clusters": selected,
             "root_world_pairing": "all roots evaluated on the same 32 generated racks",
             "metrics_reproduced": result_metrics,
             "source_outcome_rows_read": 0}
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(audit, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
