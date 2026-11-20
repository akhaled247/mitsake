"""One-shot Tier 1 evaluation for M747 conditional-rank support."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import psutil

from scrabble_engine.m747_fixtures import REGIMES, make_case
from scrabble_engine.m747_rank_coverage import (
    choose_best_from_support,
    conditional_rank_coverage,
    scalar_top_k,
    top_rank_pair_coverage,
)


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-747_tier1_results.json"


def evaluate_case(index: int) -> dict:
    started = time.perf_counter()
    regime, pilot, deep, equity = make_case(index)
    treatment = conditional_rank_coverage(pilot, equity, k=12, top_rank_count=3)
    control = scalar_top_k(pilot, equity, k=12)
    if len(treatment) != 12 or len(set(treatment)) != 12:
        raise AssertionError("treatment support width/uniqueness failure")
    if len(control) != 12 or len(set(control)) != 12:
        raise AssertionError("control support width/uniqueness failure")
    anchor = int(np.argmax(equity))
    if anchor not in treatment:
        raise AssertionError("treatment omitted static-equity anchor")

    reference_means = deep.mean(axis=1)
    reference_best = float(reference_means.max())
    treatment_choice = choose_best_from_support(deep, treatment)
    control_choice = choose_best_from_support(deep, control)
    treatment_regret = reference_best - float(reference_means[treatment_choice])
    control_regret = reference_best - float(reference_means[control_choice])
    elapsed = time.perf_counter() - started
    rss = psutil.Process().memory_info().rss
    if elapsed > 20.0:
        raise TimeoutError(f"M747 case {index} exceeded 20 seconds")
    if rss > 1024 ** 3:
        raise MemoryError(f"M747 RSS cap exceeded: {rss}")
    return {
        "case_index": index,
        "regime": regime,
        "treatment_support": list(treatment),
        "control_support": list(control),
        "support_overlap": len(set(treatment) & set(control)),
        "anchor_action": anchor,
        "treatment_anchor_included": True,
        "treatment_top3_pair_coverage": top_rank_pair_coverage(pilot, treatment),
        "control_top3_pair_coverage": top_rank_pair_coverage(pilot, control),
        "treatment_choice": treatment_choice,
        "control_choice": control_choice,
        "reference_action": int(np.argmax(reference_means)),
        "treatment_regret": treatment_regret,
        "control_regret": control_regret,
        "paired_regret_delta": treatment_regret - control_regret,
        "pilot_values": int(pilot.size),
        "deep_validation_values_each_arm": 12 * 128,
        "elapsed_seconds": elapsed,
        "rss_bytes": rss,
    }


def summarize(rows: list[dict]) -> dict:
    strata = {}
    for regime_index, regime in enumerate(REGIMES):
        group = [r for r in rows if r["regime"] == regime]
        delta = np.asarray([r["paired_regret_delta"] for r in group], dtype=np.float64)
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([7470101, regime_index])))
        bootstrap = delta[rng.integers(0, len(delta), size=(10000, len(delta)))].mean(axis=1)
        strata[regime] = {
            "n": len(group),
            "mean_treatment_regret": float(np.mean([r["treatment_regret"] for r in group])),
            "mean_control_regret": float(np.mean([r["control_regret"] for r in group])),
            "mean_paired_regret_delta": float(delta.mean()),
            "paired_bootstrap_95": [float(np.quantile(bootstrap, 0.025)),
                                    float(np.quantile(bootstrap, 0.975))],
            "treatment_better_cases": int(np.sum(delta < 0.0)),
            "mean_treatment_top3_coverage": float(np.mean([r["treatment_top3_pair_coverage"] for r in group])),
            "mean_control_top3_coverage": float(np.mean([r["control_top3_pair_coverage"] for r in group])),
            "mean_support_overlap": float(np.mean([r["support_overlap"] for r in group])),
            "max_rss_bytes": max(r["rss_bytes"] for r in group),
            "median_case_seconds": float(np.median([r["elapsed_seconds"] for r in group])),
        }
    advances = all(
        strata[name]["mean_paired_regret_delta"] <= -0.25
        and strata[name]["paired_bootstrap_95"][1] < 0.0
        for name in REGIMES[:2]
    )
    reversal_harm = (
        strata["rank_reversal"]["mean_paired_regret_delta"] >= 0.5
        and strata["rank_reversal"]["paired_bootstrap_95"][0] > 0.0
    )
    return {"strata": strata, "stable_moderate_advancement": advances,
            "rank_reversal_harm_gate": reversal_harm}


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUT}")
    started = time.perf_counter()
    rows = []
    for index in range(240):
        rows.append(evaluate_case(index))
        if time.perf_counter() - started > 600.0:
            raise TimeoutError("M747 Tier 1 exceeded 600 seconds")
    summary = summarize(rows)
    status = ("FAIL_RANK_REVERSAL_HARM" if summary["rank_reversal_harm_gate"]
              else "PASS_ADVANCEMENT" if summary["stable_moderate_advancement"]
              else "GATE_FAILED")
    result = {
        "experiment_id": "M-747",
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
