"""One-shot M691 synthetic known-mean calibration and evaluation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "mitsake"
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
sys.path.insert(0, str(ENGINE))

from scrabble_engine.m691_voc import (  # noqa: E402
    MAX_SCENARIOS, paired_scenario_voc,
)

FAMILIES = ("clear_independent_gaussian", "close_correlated_gaussian",
            "high_variance_suboptimal", "skewed_bounded_discrete")
BOOTSTRAP_SEED = 691690
BOOTSTRAP_REPLICATES = 10_000


def _scenario_matrix(family_index: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    if family_index == 0:
        means = np.array([0.0, 2.0, 4.0, 6.0])
        rows = rng.normal(means, np.full(4, 6.0), size=(MAX_SCENARIOS, 4))
    elif family_index == 1:
        means = np.array([0.0, 0.2, 0.4, 0.6])
        common = rng.normal(0.0, 6.0, size=(MAX_SCENARIOS, 1))
        independent = rng.normal(0.0, 2.0, size=(MAX_SCENARIOS, 4))
        rows = means + common + independent
    elif family_index == 2:
        means = np.array([0.0, 1.0, 2.0, 3.0])
        rows = rng.normal(means, np.array([12.0, 2.0, 2.0, 2.0]),
                          size=(MAX_SCENARIOS, 4))
    elif family_index == 3:
        means = np.array([0.0, 0.5, 1.0, 1.5])
        common = np.where(rng.random(MAX_SCENARIOS) < 0.2, 3.0, -0.75)[:, None]
        offsets = np.where(rng.random((MAX_SCENARIOS, 4)) < 0.1, 1.8, -0.2)
        rows = means + common + offsets
    else:
        raise ValueError(f"unknown synthetic family index: {family_index}")
    return rows, means


def _regret(means: np.ndarray, arm: int) -> float:
    return float(means.max() - means[arm])


def _percentile_ci(values: np.ndarray, rng: np.random.Generator) -> list[float]:
    n = len(values)
    boot = np.empty(BOOTSTRAP_REPLICATES, dtype=float)
    chunk = 250
    for start in range(0, BOOTSTRAP_REPLICATES, chunk):
        count = min(chunk, BOOTSTRAP_REPLICATES - start)
        indices = rng.integers(0, n, size=(count, n))
        boot[start:start + count] = values[indices].mean(axis=1)
    return [float(v) for v in np.quantile(boot, [0.025, 0.975])]


def _posterior_best_brier(result, seed: int, true_best: int) -> float:
    mean = np.asarray(result.posterior_mean)
    covariance = np.asarray(result.posterior_covariance)
    draws = np.random.default_rng(seed ^ 0xB1E691).multivariate_normal(
        mean, covariance, size=4096,
    )
    probabilities = np.bincount(draws.argmax(axis=1), minlength=4) / len(draws)
    target = np.zeros(4)
    target[true_best] = 1.0
    return float(np.sum((probabilities - target) ** 2))


def _run_replicate(family: int, seed: int) -> dict:
    matrix, means = _scenario_matrix(family, seed)
    adaptive = paired_scenario_voc(
        lambda index: tuple(matrix[index]), seed=seed, max_scenarios=MAX_SCENARIOS,
    )
    uniform_mean = matrix.mean(axis=0)
    uniform_arm = int(np.argmax(uniform_mean))
    fixed24_arm = int(np.argmax(matrix[:24].mean(axis=0)))
    true_best = int(np.argmax(means))
    return {
        "seed": seed,
        "voc_regret": _regret(means, adaptive.selected_arm),
        "uniform128_regret": _regret(means, uniform_arm),
        "fixed24_regret": _regret(means, fixed24_arm),
        "voc_scenarios": adaptive.scenario_count,
        "voc_stop_value": adaptive.stop_voc,
        "voc_selected_arm": adaptive.selected_arm,
        "uniform128_selected_arm": uniform_arm,
        "posterior_best_brier": _posterior_best_brier(adaptive, seed, true_best),
    }


def _summarize(rows: list[dict], family: str, bootstrap_rng: np.random.Generator) -> dict:
    voc = np.asarray([row["voc_regret"] for row in rows])
    uniform = np.asarray([row["uniform128_regret"] for row in rows])
    reduction = MAX_SCENARIOS - np.asarray([row["voc_scenarios"] for row in rows])
    delta = voc - uniform
    return {
        "family": family,
        "replicates": len(rows),
        "voc_mean_regret": float(voc.mean()),
        "uniform128_mean_regret": float(uniform.mean()),
        "voc_minus_uniform_regret": float(delta.mean()),
        "voc_minus_uniform_regret_ci95": _percentile_ci(delta, bootstrap_rng),
        "mean_scenario_reduction": float(reduction.mean()),
        "scenario_reduction_ci95": _percentile_ci(reduction, bootstrap_rng),
        "mean_voc_scenarios": float(np.mean([row["voc_scenarios"] for row in rows])),
        "fixed24_mean_regret_descriptive": float(np.mean([row["fixed24_regret"] for row in rows])),
        "discrete_posterior_best_brier": (
            float(np.mean([row["posterior_best_brier"] for row in rows]))
            if family == "skewed_bounded_discrete" else None
        ),
    }


def run(split: str) -> dict:
    if split not in {"development", "heldout"}:
        raise ValueError("M691 split must be development or heldout")
    output = EXP / f"M-691_{split}_results.json"
    if output.exists():
        raise FileExistsError(f"refusing to overwrite one-shot M691 result: {output}")
    if split == "heldout":
        dev_path = EXP / "M-691_development_results.json"
        dev = json.loads(dev_path.read_text(encoding="utf-8"))
        if dev.get("status") != "PASS_DEV_GATE":
            raise RuntimeError("M691 heldout remains sealed unless development passes")
    replicates = 500 if split == "development" else 1000
    started = time.perf_counter()
    family_rows: dict[str, list[dict]] = {}
    family_summaries = []
    bootstrap_rng = np.random.default_rng(BOOTSTRAP_SEED + (0 if split == "development" else 1))
    for family_index, family in enumerate(FAMILIES):
        rows = []
        for replicate in range(replicates):
            seed = 69_100_000 + family_index * 100_000 + (0 if split == "development" else 50_000) + replicate
            rows.append(_run_replicate(family_index, seed))
        family_rows[family] = rows
        family_summaries.append(_summarize(rows, family, bootstrap_rng))

    pooled_rows = [row for family in family_rows.values() for row in family]
    pooled = _summarize(pooled_rows, "equal-weight pooled laws", bootstrap_rng)
    per_family_gates = [summary["voc_minus_uniform_regret"] <= 0.5
                        for summary in family_summaries]
    brier = family_summaries[-1]["discrete_posterior_best_brier"]
    passed = (
        pooled["voc_minus_uniform_regret"] <= 0.25
        and pooled["mean_scenario_reduction"] >= 0.20 * MAX_SCENARIOS
        and pooled["scenario_reduction_ci95"][0] > 0
        and all(per_family_gates)
        and brier is not None and brier <= 0.50
    )
    payload = {
        "experiment": "M691", "split": split,
        "status": ("PASS_DEV_GATE" if passed and split == "development"
                   else "PASS_SYNTHETIC_GATE" if passed else "FAIL"),
        "seed_rule": "69100000 + family_index*100000 + split_offset + replicate_index",
        "replicates_per_family": replicates,
        "families": family_summaries,
        "pooled": pooled,
        "gates": {
            "regret_noninferiority": pooled["voc_minus_uniform_regret"] <= 0.25,
            "scenario_savings_at_least_20_percent": pooled["mean_scenario_reduction"] >= 25.6,
            "scenario_savings_ci_excludes_zero": pooled["scenario_reduction_ci95"][0] > 0,
            "no_family_regret_delta_above_0_5": all(per_family_gates),
            "discrete_brier_at_most_0_50": brier is not None and brier <= 0.50,
        },
        "elapsed_seconds": time.perf_counter() - started,
        "raw_replicates": family_rows,
        "source_game_or_scrabble_positions_used": False,
    }
    payload["result_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items()
                      if key not in {"raw_replicates", "families"}}, indent=2))
    return payload


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python scripts/m691_synthetic.py development|heldout")
    result = run(sys.argv[1])
    if result["status"] == "FAIL":
        raise SystemExit("M691 synthetic preregistered gate failed")
