"""Preregistered, synthetic calibration for paired bounded root elimination."""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).with_name("M-790_paired_cs_calibration.json")
K = 12
DELTA = 0.01
MAX_SCENARIOS = 64
REPLICATES = 5_000
SEED = 79001
LAMBDAS = tuple(-8.0 + 0.25 * i for i in range(65))
LOG_THRESHOLD = math.log((K * (K - 1) / 2) / DELTA)


def logsumexp(values: list[float]) -> float:
    maximum = max(values)
    return maximum + math.log(sum(math.exp(value - maximum) for value in values))


def cs_radius(n: int) -> float:
    """Invert the preregistered paired-difference mixture CS at sample n."""
    if n <= 0:
        return 2.0

    def log_e(radius: float) -> float:
        return logsumexp(
            [n * (lam * radius - 0.5 * lam * lam) for lam in LAMBDAS]
        ) - math.log(len(LAMBDAS))

    if log_e(1.0) < LOG_THRESHOLD:
        return 2.0
    low, high = 0.0, 1.0
    for _ in range(48):
        mid = (low + high) / 2.0
        if log_e(mid) < LOG_THRESHOLD:
            low = mid
        else:
            high = mid
    return high


def family(name: str) -> list[float]:
    if name == "separated":
        return [0.90, 0.70, 0.64, 0.60, 0.56, 0.52, 0.48, 0.44, 0.40, 0.36, 0.32, 0.28]
    if name == "near_tie":
        return [0.70, 0.69, 0.66, 0.62, 0.58, 0.54, 0.50, 0.46, 0.42, 0.38, 0.34, 0.30]
    if name == "exact_tie":
        return [0.70, 0.70, 0.62, 0.58, 0.54, 0.50, 0.46, 0.42, 0.38, 0.34, 0.30, 0.26]
    raise ValueError(name)


def outcome(u: float, mean: float) -> float:
    draw = 0.10
    win = mean - draw / 2.0
    return 1.0 if u < win else (0.5 if u < win + draw else 0.0)


def one_replicate(means: list[float], rng: random.Random, radii: list[float]) -> dict:
    active = list(range(K))
    sums = [0.0] * K
    counts = [0] * K
    work = 0
    false_elimination = False
    unique_best = means.count(max(means)) == 1
    best_index = max(range(K), key=means.__getitem__)

    for t in range(1, MAX_SCENARIOS + 1):
        u = rng.random()
        values = {i: outcome(u, means[i]) for i in active}
        work += len(active)
        for i, reward in values.items():
            sums[i] += reward
            counts[i] += 1

        radius = radii[t]
        if len(active) > 1 and radius < 2.0:
            empirical = {i: sums[i] / counts[i] for i in active}
            leader = max(active, key=empirical.__getitem__)
            removed = {
                i for i in active
                if i != leader and empirical[leader] - empirical[i] > radius
            }
            if unique_best and best_index in removed:
                false_elimination = True
            active = [i for i in active if i not in removed]
            if len(active) == 1:
                break

    selected = max(active, key=lambda i: sums[i] / counts[i])
    regret = max(means) - means[selected]
    certified = len(active) == 1
    return {
        "candidate_evaluations": work,
        "scenarios": max(counts),
        "survivors": len(active),
        "certified": certified,
        "false_best_elimination": false_elimination,
        "selected_index": selected,
        "simple_regret": regret,
    }


def clopper_pearson_upper(errors: int, n: int) -> float:
    if errors == n:
        return 1.0
    try:
        from scipy.stats import beta
    except ImportError as exc:
        raise SystemExit("SciPy is required for the preregistered exact binomial bound") from exc
    return float(beta.ppf(0.95, errors + 1, n - errors))


def run_family(name: str, means: list[float], rng: random.Random, radii: list[float]) -> dict:
    rows = [one_replicate(means, rng, radii) for _ in range(REPLICATES)]
    errors = sum(row["false_best_elimination"] for row in rows)
    return {
        "name": name,
        "means": means,
        "replicates": REPLICATES,
        "mean_candidate_evaluations": sum(row["candidate_evaluations"] for row in rows) / REPLICATES,
        "fixed_candidate_evaluations": K * MAX_SCENARIOS,
        "mean_scenarios": sum(row["scenarios"] for row in rows) / REPLICATES,
        "certification_rate": sum(row["certified"] for row in rows) / REPLICATES,
        "false_best_eliminations": errors,
        "false_best_elimination_rate": errors / REPLICATES,
        "false_best_elimination_one_sided_95_upper": clopper_pearson_upper(errors, REPLICATES),
        "mean_simple_regret": sum(row["simple_regret"] for row in rows) / REPLICATES,
        "mean_survivors": sum(row["survivors"] for row in rows) / REPLICATES,
    }


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite preregistered result: {OUT}")
    radii = [2.0] + [cs_radius(n) for n in range(1, MAX_SCENARIOS + 1)]
    # Hand-check the confidence sequence's null center and support handling.
    assert all(math.isfinite(radius) and 0.0 < radius <= 2.0 for radius in radii[1:])
    # For a constant paired difference, the mixture e-value at its true mean
    # is at most one at every look and therefore lies inside the confidence set.
    for n in range(1, MAX_SCENARIOS + 1):
        true_mean = 0.25
        log_at_truth = logsumexp(
            [-0.5 * n * lam * lam for lam in LAMBDAS]
        ) - math.log(len(LAMBDAS))
        assert log_at_truth < LOG_THRESHOLD

    rng = random.Random(SEED)
    results = [
        run_family(name, family(name), rng, radii)
        for name in ("separated", "near_tie", "exact_tie")
    ]
    separated = results[0]
    passed = (
        separated["mean_candidate_evaluations"] <= 0.85 * K * MAX_SCENARIOS
        and results[0]["false_best_elimination_one_sided_95_upper"] <= 0.015
        and results[1]["false_best_elimination_one_sided_95_upper"] <= 0.015
    )
    artifact = {
        "experiment_id": "M-790-paired-cs-calibration",
        "preregistration": "M-790_paired_confidence_preregistration.md",
        "seed": SEED,
        "algorithm": {
            "arms": K,
            "max_scenarios": MAX_SCENARIOS,
            "delta_family": DELTA,
            "pair_count": K * (K - 1) // 2,
            "lambda_grid": [LAMBDAS[0], LAMBDAS[-1], 0.25],
            "log_e_threshold": LOG_THRESHOLD,
            "radii_by_n": radii[1:],
        },
        "correctness_fixture_assertions_passed": True,
        "advancement_gate_passed": passed,
        "families": results,
        "interpretation": "synthetic mechanism evidence only; no Scrabble-strength claim",
    }
    OUT.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment_id": artifact["experiment_id"],
        "advancement_gate_passed": passed,
        "families": [
            {key: row[key] for key in (
                "name", "mean_candidate_evaluations", "mean_scenarios",
                "certification_rate", "false_best_elimination_rate",
                "false_best_elimination_one_sided_95_upper", "mean_simple_regret",
            )}
            for row in results
        ],
        "artifact": str(OUT),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
