"""One-shot M749 paired sequential-halving synthetic suite."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import psutil

from scrabble_engine.m749_sequential_halving import make_case, sequential_halving, uniform_select
from scrabble_engine.repo_layout import AI_VAULT_ROOT


OUT = AI_VAULT_ROOT / "experiments" / "M-749_tier1_results.json"
STRATA = ("correlated_gaussian", "heteroscedastic_gaussian", "rare_catastrophe")
WALL_CAP = 600.0
RSS_CAP = 1024**3


def summarize(rows: list[dict]) -> dict:
    output = {}
    for stratum_index, stratum in enumerate(STRATA):
        group = [row for row in rows if row["stratum"] == stratum]
        delta = np.asarray([row["paired_regret_delta"] for row in group], dtype=np.float64)
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([7490101, stratum_index])))
        bootstrap = delta[rng.integers(0, len(delta), size=(10000, len(delta)))].mean(axis=1)
        output[stratum] = {
            "n": len(group),
            "mean_treatment_regret": float(np.mean([row["treatment_regret"] for row in group])),
            "mean_control_regret": float(np.mean([row["control_regret"] for row in group])),
            "mean_paired_regret_delta": float(delta.mean()),
            "paired_bootstrap_95": [float(np.quantile(bootstrap, 0.025)),
                                    float(np.quantile(bootstrap, 0.975))],
            "treatment_better": int(np.sum(delta < 0.0)),
            "ties": int(np.sum(delta == 0.0)),
            "treatment_worse": int(np.sum(delta > 0.0)),
            "max_observed_rss_bytes": max(row["rss_bytes"] for row in group),
            "median_case_seconds": float(np.median([row["elapsed_seconds"] for row in group])),
        }
    advances = all(
        output[name]["mean_paired_regret_delta"] <= -0.05
        and output[name]["paired_bootstrap_95"][1] < 0.0
        for name in STRATA[:2]
    )
    rare_harm = (
        output["rare_catastrophe"]["mean_paired_regret_delta"] >= 0.10
        and output["rare_catastrophe"]["paired_bootstrap_95"][0] > 0.0
    )
    return {"strata": output, "advancement_gate": advances, "rare_catastrophe_harm_gate": rare_harm}


def main() -> int:
    if OUT.exists():
        raise FileExistsError(f"one-shot output already exists: {OUT}")
    suite_started = time.perf_counter()
    rows: list[dict] = []
    status = "INCOMPLETE"
    error = None
    try:
        for index in range(240):
            case_started = time.perf_counter()
            case = make_case(index)
            treatment_choice, treatment_trace = sequential_halving(case.rewards)
            control_choice, control_trace = uniform_select(case.rewards)
            if treatment_trace["evaluations"] != 192 or control_trace["evaluations"] != 192:
                raise AssertionError("treatment/control logical evaluation counts differ from 192")
            if len(treatment_trace["stages"]) != 4:
                raise AssertionError("treatment stage count mismatch")
            true_best = float(np.max(case.true_means))
            treatment_regret = true_best - float(case.true_means[treatment_choice])
            control_regret = true_best - float(case.true_means[control_choice])
            rows.append({
                "case_index": index, "stratum": case.stratum,
                "treatment_choice": treatment_choice, "control_choice": control_choice,
                "treatment_regret": treatment_regret, "control_regret": control_regret,
                "paired_regret_delta": treatment_regret - control_regret,
                "treatment_evaluations": treatment_trace["evaluations"],
                "control_evaluations": control_trace["evaluations"],
                "stage_active_counts": [len(stage["active_actions"])
                                        for stage in treatment_trace["stages"]],
                "stage_world_counts": [stage["new_world_count"]
                                       for stage in treatment_trace["stages"]],
                "stage_active_actions": [stage["active_actions"]
                                         for stage in treatment_trace["stages"]],
                "elapsed_seconds": time.perf_counter() - case_started,
                "rss_bytes": int(psutil.Process().memory_info().rss),
            })
            if time.perf_counter() - suite_started > WALL_CAP:
                raise TimeoutError("M749 suite exceeded 600-second cap")
            if max(row["rss_bytes"] for row in rows) > RSS_CAP:
                raise MemoryError("M749 suite exceeded 1-GiB RSS cap")
        status = "GATE_FAILED"
    except Exception as exc:
        error = {"type": type(exc).__name__, "message": str(exc)[:500]}
    elapsed = time.perf_counter() - suite_started
    result = {
        "experiment_id": "M-749", "primary_family": "Compute allocation, sampling, and metareasoning",
        "family_streak": 1, "case_count": len(rows), "suite_elapsed_seconds": elapsed,
        "suite_wall_cap_seconds": WALL_CAP, "rss_cap_bytes": RSS_CAP,
        "error": error, "rows": rows,
    }
    if len(rows) == 240:
        result["summary"] = summarize(rows)
        result["status"] = ("FAIL_RARE_CATASTROPHE_HARM" if result["summary"]["rare_catastrophe_harm_gate"]
                            else "PASS_ADVANCEMENT" if result["summary"]["advancement_gate"]
                            else "GATE_FAILED")
    else:
        result["status"] = "INCOMPLETE_RETIRED"
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"},
                     sort_keys=True))
    return 0 if result["status"] == "PASS_ADVANCEMENT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
