"""Integrity-first root-cluster analysis for the M720 fixed-support diagnostic."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-720_implementation_freeze.json"
COHORT = EXP / "M-720_target_cohort.json"
RESULTS = EXP / "M-720_target_results.json"
ROWS = EXP / "M-720_target_rows.jsonl"
OUT = EXP / "M-720_target_analysis.json"
BOOTSTRAPS, BOOTSTRAP_SEED = 10_000, 7200901


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checked(path: Path, status: str, field: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop(field, None)
    if doc.get("status") != status or claimed != canonical_sha(body):
        raise RuntimeError(f"M720 {path.name} checksum/status failure")
    return doc


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M720 analysis")
    freeze = checked(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    cohort = checked(COHORT, "COHORT_FROZEN", "cohort_sha256")
    results = checked(RESULTS, "COMPLETE", "results_sha256")
    if (results.get("root_count") != 20 or len(results.get("results", [])) != 20
            or cohort.get("root_count") != 20
            or results.get("implementation_freeze_sha256") != sha(FREEZE)
            or results.get("cohort_sha256") != cohort.get("cohort_sha256")
            or cohort.get("implementation_freeze_sha256") != sha(FREEZE)):
        raise RuntimeError("M720 result/cohort/freeze linkage failure")

    rows = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line]
    if len(rows) != 20 or rows != results["results"]:
        raise RuntimeError("M720 streamed rows mismatch finalized result object")
    roots = {int(row["source_seed"]): row for row in cohort["roots"]}
    deltas = []
    seen_world_ids, seen_eval_ids = set(), set()
    support_changed, overlaps, elites, union_sizes, calls_sum = 0, [], [], [], 0
    for row in results["results"]:
        seed = int(row["source_seed"])
        if seed not in roots:
            raise RuntimeError("M720 result references unknown root")
        if int(row["turn_index"]) != int(roots[seed]["turn_index"]):
            raise RuntimeError("M720 result/cohort root identity mismatch")
        treatment, control, union = row["treatment_keys"], row["control_keys"], row["union_keys"]
        means = list(map(float, row["union_means"]))
        n_union = len(union)
        if (len(treatment) != 12 or len(control) != 12 or not 12 <= n_union <= 20
                or len(set(json.dumps(x, sort_keys=True) for x in union)) != n_union
                or any(key not in union for key in treatment + control)
                or len(means) != n_union or any(not np.isfinite(x) for x in means)):
            raise RuntimeError("M720 support/value schema or legality-key mismatch")
        if (row["calls"] != 128 * n_union or row["per_action_counts"] != [128] * n_union
                or len(row["world_ids"]) != 128 or len(set(row["world_ids"])) != 128
                or len(row["evaluator_ids"]) != 128 or len(set(row["evaluator_ids"])) != 128
                or len(row["world_digests"]) != 128):
            raise RuntimeError("M720 per-root world/call integrity failure")
        if seen_world_ids.intersection(row["world_ids"]) or seen_eval_ids.intersection(row["evaluator_ids"]):
            raise RuntimeError("M720 world/evaluator streams overlap across roots")
        seen_world_ids.update(row["world_ids"]); seen_eval_ids.update(row["evaluator_ids"])
        keys = [json.dumps(x, sort_keys=True) for x in union]
        idx = {key: i for i, key in enumerate(keys)}
        t_indices = [idx[json.dumps(x, sort_keys=True)] for x in treatment]
        c_indices = [idx[json.dumps(x, sort_keys=True)] for x in control]
        oracle_idx = max(range(n_union), key=lambda i: (means[i], -i))
        t_idx = max(t_indices, key=lambda i: (means[i], -t_indices.index(i)))
        c_idx = max(c_indices, key=lambda i: (means[i], -c_indices.index(i)))
        if (oracle_idx != row["oracle_union_index"] or t_idx != row["treatment_choice_union_index"]
                or c_idx != row["control_choice_union_index"]):
            raise RuntimeError("M720 stored choices do not recompute from frozen means")
        t_regret, c_regret = means[oracle_idx] - means[t_idx], means[oracle_idx] - means[c_idx]
        if (abs(t_regret - row["treatment_regret"]) > 1e-9
                or abs(c_regret - row["control_regret"]) > 1e-9
                or abs((t_regret - c_regret) - row["treatment_minus_control_regret"]) > 1e-9):
            raise RuntimeError("M720 regret recomputation mismatch")
        deltas.append(t_regret - c_regret)
        support_changed += treatment != control
        overlaps.append(len(set(map(json.dumps, treatment)) & set(map(json.dumps, control))))
        elites.append(int(row["treatment_cell_elite_count"]))
        union_sizes.append(n_union); calls_sum += int(row["calls"])

    rng = random.Random(BOOTSTRAP_SEED)
    n = len(deltas)
    boot = [sum(deltas[rng.randrange(n)] for _ in range(n)) / n for _ in range(BOOTSTRAPS)]
    ci = np.quantile(np.asarray(boot), [0.025, 0.975], method="linear")
    mean_delta = float(np.mean(deltas))
    if mean_delta <= -1.0 and ci[1] < 0:
        disposition = "ADVANCE_DIAGNOSTIC"
    elif ci[0] > 0:
        disposition = "EVIDENCE_AGAINST"
    else:
        disposition = "INCONCLUSIVE"
    report = {
        "experiment": "M720", "status": "INTEGRITY_PASS", "disposition": disposition,
        "roots": n, "total_native_calls": calls_sum,
        "treatment_minus_control_regret_mean": mean_delta,
        "treatment_minus_control_regret_median": float(np.median(deltas)),
        "root_bootstrap_ci95": [float(ci[0]), float(ci[1])],
        "bootstrap_replicates": BOOTSTRAPS, "bootstrap_seed": BOOTSTRAP_SEED,
        "roots_with_different_support": support_changed,
        "mean_treatment_control_overlap": float(np.mean(overlaps)),
        "mean_cell_stage_elites": float(np.mean(elites)),
        "mean_union_support": float(np.mean(union_sizes)),
        "mean_treatment_regret": float(np.mean([r["treatment_regret"] for r in results["results"]])),
        "mean_control_regret": float(np.mean([r["control_regret"] for r in results["results"]])),
        "integrity": {"freeze_cohort_result_linkage": True, "row_stream_parity": True,
                      "unique_disjoint_world_and_eval_ids": True, "exact_call_counts": True,
                      "finite_values": True, "regrets_recomputed": True},
    }
    report["analysis_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
