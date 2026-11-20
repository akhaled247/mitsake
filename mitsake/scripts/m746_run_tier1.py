"""One-shot Tier 1 analysis for M746 synthetic scenario compression."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import psutil

from scrabble_engine.m746_fixtures import STRATA, control_worlds, make_case
from scrabble_engine.m746_scenario_compression import (
    cost_space_medoids, select_action,
)


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-746_tier1_results.json"


def case_result(case_index: int) -> dict:
    case_started = time.perf_counter()
    stratum, proxy, exact = make_case(case_index)
    medoid_indices, assignments, weights, proxy_ops, distance_ops = cost_space_medoids(proxy, 16)
    medoids = np.asarray(medoid_indices, dtype=np.int64)
    treatment_values = weights @ exact[medoids]
    treat_choice = select_action(treatment_values)
    representative_values = exact[medoids]
    control_indices = control_worlds(case_index)
    control_choice = select_action(exact[control_indices].mean(axis=0))
    full_means = exact.mean(axis=0)
    oracle_value = float(full_means.max())
    treat_regret = oracle_value - float(full_means[treat_choice])
    control_regret = oracle_value - float(full_means[control_choice])
    elapsed = time.perf_counter() - case_started
    rss = psutil.Process().memory_info().rss
    if elapsed > 20.0:
        raise TimeoutError(f"case {case_index} exceeded 20 seconds ({elapsed:.3f}s)")
    if rss > 1024 ** 3:
        raise MemoryError(f"RSS cap exceeded: {rss}")
    return {
        "case_index": case_index,
        "stratum": stratum,
        "treatment_action": treat_choice,
        "control_action": control_choice,
        "treatment_regret": treat_regret,
        "control_regret": control_regret,
        "paired_regret_delta": treat_regret - control_regret,
        "medoids": medoids.tolist(),
        "assignments": assignments.tolist(),
        "cluster_weights": weights.tolist(),
        "exact_calls_each_arm": 16 * 12,
        "proxy_operations": proxy_ops,
        "distance_operations": distance_ops,
        "elapsed_seconds": elapsed,
        "rss_bytes": rss,
        "full_population_action_means": full_means.tolist(),
        "oracle_action": int(np.argmax(full_means)),
    }


def summarize(rows: list[dict]) -> dict:
    summary = {}
    for stratum_index, stratum in enumerate(STRATA):
        group = [r for r in rows if r["stratum"] == stratum]
        delta = np.asarray([r["paired_regret_delta"] for r in group], dtype=np.float64)
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([7460101, stratum_index])))
        bootstrap = delta[rng.integers(0, len(delta), size=(10000, len(delta)))].mean(axis=1)
        summary[stratum] = {
            "n": len(group),
            "treatment_mean_regret": float(np.mean([r["treatment_regret"] for r in group])),
            "control_mean_regret": float(np.mean([r["control_regret"] for r in group])),
            "mean_paired_regret_delta": float(delta.mean()),
            "paired_bootstrap_95": [float(np.quantile(bootstrap, 0.025)),
                                    float(np.quantile(bootstrap, 0.975))],
            "treatment_better_cases": int(np.sum(delta < 0.0)),
            "median_elapsed_seconds": float(np.median([r["elapsed_seconds"] for r in group])),
            "max_rss_bytes": max(r["rss_bytes"] for r in group),
            "mean_proxy_operations": float(np.mean([r["proxy_operations"] for r in group])),
            "mean_distance_operations": float(np.mean([r["distance_operations"] for r in group])),
        }
    smooth = summary["smooth"]
    mixed = summary["mixed"]
    passes = all(
        summary[name]["mean_paired_regret_delta"] <= -0.25
        and summary[name]["paired_bootstrap_95"][1] < 0.0
        for name in ("smooth", "mixed")
    )
    catastrophe_harm = (
        summary["rare_catastrophe"]["mean_paired_regret_delta"] >= 0.5
        and summary["rare_catastrophe"]["paired_bootstrap_95"][0] > 0.0
    )
    return {"strata": summary, "smooth_mixed_advancement": passes,
            "rare_catastrophe_harm_gate": catastrophe_harm}


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    started = time.perf_counter()
    rows = []
    for i in range(240):
        rows.append(case_result(i))
        if time.perf_counter() - started > 600.0:
            raise TimeoutError("M746 Tier 1 exceeded 600 seconds")
    summary = summarize(rows)
    status = ("FAIL_RARE_TAIL" if summary["rare_catastrophe_harm_gate"]
              else "PASS_ADVANCEMENT" if summary["smooth_mixed_advancement"]
              else "GATE_FAILED")
    result = {
        "experiment_id": "M-746",
        "status": status,
        "case_count": len(rows),
        "suite_elapsed_seconds": time.perf_counter() - started,
        "summary": summary,
        "rows": rows,
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, sort_keys=True))


if __name__ == "__main__":
    main()
