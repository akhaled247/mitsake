"""M791 preregistered variance-adaptive paired-CS synthetic calibration."""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path

OUT = Path(__file__).with_name("M-791_prpl_eb_calibration.json")
K = 12
ALPHA_FAMILY = 0.01
ALPHA_PAIR = ALPHA_FAMILY / (K * (K - 1) // 2)
MAX_SCENARIOS = 64
REPLICATES = 5_000
SEED = 79101


def family(name: str) -> list[float]:
    if name == "separated":
        return [0.90, 0.70, 0.64, 0.60, 0.56, 0.52, 0.48, 0.44, 0.40, 0.36, 0.32, 0.28]
    if name == "near_tie":
        return [0.70, 0.69, 0.66, 0.62, 0.58, 0.54, 0.50, 0.46, 0.42, 0.38, 0.34, 0.30]
    if name == "exact_tie":
        return [0.70, 0.70, 0.62, 0.58, 0.54, 0.50, 0.46, 0.42, 0.38, 0.34, 0.30, 0.26]
    raise ValueError(name)


def reward(u: float, mean: float) -> float:
    draw = 0.10
    win = mean - draw / 2.0
    return 1.0 if u < win else (0.5 if u < win + draw else 0.0)


@dataclass
class PairCS:
    """PrPl-EB confidence sequence state for X=(reward_i-reward_j+1)/2."""

    n: int = 0
    sum_x: float = 0.0
    sum_sq_dev: float = 0.0
    sum_lam: float = 0.0
    sum_lam_x: float = 0.0
    sum_penalty: float = 0.0
    lower: float = 0.0
    upper: float = 1.0

    def update(self, x: float) -> tuple[float, float]:
        assert 0.0 <= x <= 1.0
        t = self.n + 1
        # Predictable regularized mean and variance use observations through t-1.
        mu_prev = (0.5 + self.sum_x) / t
        var_prev = (0.25 + self.sum_sq_dev) / t
        lam = min(0.5, math.sqrt(2.0 * math.log(2.0 / ALPHA_PAIR)
                                 / (var_prev * t * math.log1p(t))))
        assert 0.0 < lam <= 0.5
        v = 4.0 * (x - mu_prev) ** 2
        psi = (-math.log1p(-lam) - lam) / 4.0
        self.n = t
        self.sum_lam += lam
        self.sum_lam_x += lam * x
        self.sum_penalty += v * psi
        weighted_mean = self.sum_lam_x / self.sum_lam
        radius = (math.log(2.0 / ALPHA_PAIR) + self.sum_penalty) / self.sum_lam
        raw_low = max(0.0, weighted_mean - radius)
        raw_high = min(1.0, weighted_mean + radius)
        assert raw_low <= raw_high
        self.lower = max(self.lower, raw_low)
        self.upper = min(self.upper, raw_high)
        # Running intersections of valid CSs must remain nonempty at all tested looks.
        assert self.lower <= self.upper + 1e-14
        self.sum_x += x
        # The theorem's regularized sample variance uses residuals against mu_hat_i.
        mu_now = (0.5 + self.sum_x) / (self.n + 1)
        self.sum_sq_dev += (x - mu_now) ** 2
        return self.lower, self.upper


def one_replicate(means: list[float], rng: random.Random) -> dict:
    active = list(range(K))
    sums = [0.0] * K
    counts = [0] * K
    pairs = {(i, j): PairCS() for i in range(K) for j in range(i + 1, K)}
    work = 0
    false_elimination = False
    optimal = {i for i, m in enumerate(means) if m == max(means)}

    for _ in range(MAX_SCENARIOS):
        u = rng.random()
        vals = {i: reward(u, means[i]) for i in active}
        work += len(active)
        for i, value in vals.items():
            sums[i] += value
            counts[i] += 1

        pair_bounds: dict[tuple[int, int], tuple[float, float]] = {}
        for pos, i in enumerate(active):
            for j in active[pos + 1:]:
                key = (min(i, j), max(i, j))
                diff = vals[key[0]] - vals[key[1]]
                low_x, high_x = pairs[key].update((diff + 1.0) / 2.0)
                pair_bounds[key] = (2.0 * low_x - 1.0, 2.0 * high_x - 1.0)

        removed: set[int] = set()
        for j in active:
            for i in active:
                if i == j:
                    continue
                lo, _ = pair_bounds[(min(i, j), max(i, j))]
                if i > j:
                    lo = -pair_bounds[(j, i)][1]
                if lo > 0.0:
                    removed.add(j)
                    break
        # Prevent numerical or implementation anomalies from removing every arm.
        if len(removed) == len(active):
            leader = max(active, key=lambda i: sums[i] / counts[i])
            removed.remove(leader)
        if removed & optimal:
            false_elimination = True
        active = [i for i in active if i not in removed]
        if len(active) == 1:
            break

    selected = max(active, key=lambda i: sums[i] / counts[i])
    return {
        "candidate_evaluations": work,
        "scenarios": max(counts),
        "survivors": len(active),
        "certified": len(active) == 1,
        "false_best_elimination": false_elimination,
        "selected_index": selected,
        "simple_regret": max(means) - means[selected],
        "optimal_survivor": bool(optimal.intersection(active)),
    }


def cp_upper(errors: int, n: int) -> float:
    if errors == n:
        return 1.0
    from scipy.stats import beta
    return float(beta.ppf(0.95, errors + 1, n - errors))


def run_family(name: str, means: list[float], rng: random.Random) -> dict:
    rows = [one_replicate(means, rng) for _ in range(REPLICATES)]
    errors = sum(row["false_best_elimination"] for row in rows)
    return {
        "name": name,
        "means": means,
        "replicates": REPLICATES,
        "mean_candidate_evaluations": sum(r["candidate_evaluations"] for r in rows) / REPLICATES,
        "fixed_candidate_evaluations": K * MAX_SCENARIOS,
        "mean_scenarios": sum(r["scenarios"] for r in rows) / REPLICATES,
        "certification_rate": sum(r["certified"] for r in rows) / REPLICATES,
        "false_best_eliminations": errors,
        "false_best_elimination_rate": errors / REPLICATES,
        "false_best_elimination_one_sided_95_upper": cp_upper(errors, REPLICATES),
        "mean_simple_regret": sum(r["simple_regret"] for r in rows) / REPLICATES,
        "mean_survivors": sum(r["survivors"] for r in rows) / REPLICATES,
        "replicates_with_no_optimal_survivor": sum(not r["optimal_survivor"] for r in rows),
    }


def correctness_fixtures() -> None:
    for stream in ([0.5] * 64, [0.0, 1.0] * 32, [0.1, 0.4, 0.9, 0.6] * 16):
        state = PairCS()
        assert 0.0 <= state.lower <= state.upper <= 1.0
        for x in stream:
            lo, hi = state.update(x)
            assert 0.0 <= lo <= hi <= 1.0
            assert state.n > 0
    # Opposite pair orientation transforms every observation as X' = 1-X.
    left, right = PairCS(), PairCS()
    for x in (0.1, 0.9, 0.4, 0.4, 0.8, 0.2):
        left.update(x)
        right.update(1.0 - x)
    assert left.n == right.n == 6
    assert left.lower <= left.upper and right.lower <= right.upper


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite preregistered artifact: {OUT}")
    correctness_fixtures()
    rng = random.Random(SEED)
    results = [run_family(name, family(name), rng)
               for name in ("separated", "near_tie", "exact_tie")]
    separated, near_tie, exact_tie = results
    safe = (
        separated["false_best_eliminations"] == 0
        and near_tie["false_best_eliminations"] == 0
        and separated["false_best_elimination_one_sided_95_upper"] <= 0.001
        and near_tie["false_best_elimination_one_sided_95_upper"] <= 0.001
        and exact_tie["replicates_with_no_optimal_survivor"] == 0
    )
    practical = (
        separated["mean_candidate_evaluations"] <= 0.85 * K * MAX_SCENARIOS
        and separated["mean_simple_regret"] <= 0.005
    )
    artifact = {
        "experiment_id": "M-791-prpl-eb-calibration",
        "preregistration": "M-791_prpl_eb_preregistration.md",
        "source": {
            "title": "Estimating means of bounded random variables by betting",
            "authors": "Waudby-Smith and Ramdas",
            "journal": "JRSSB 86(1), 2024",
            "doi": "10.1093/jrsssb/qkad009",
            "mechanism": "Theorem 2 predictable plug-in empirical-Bernstein confidence sequence",
        },
        "seed": SEED,
        "arms": K,
        "max_scenarios": MAX_SCENARIOS,
        "familywise_alpha": ALPHA_FAMILY,
        "pairwise_alpha": ALPHA_PAIR,
        "correctness_fixtures_passed": True,
        "safety_gate_passed": safe,
        "practical_gate_passed": practical,
        "advancement_gate_passed": safe and practical,
        "families": results,
        "scope": "synthetic mechanism evidence only; no Scrabble-strength claim",
    }
    OUT.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment_id": artifact["experiment_id"],
        "safety_gate_passed": safe,
        "practical_gate_passed": practical,
        "families": [{k: row[k] for k in (
            "name", "mean_candidate_evaluations", "mean_scenarios",
            "certification_rate", "false_best_eliminations",
            "false_best_elimination_one_sided_95_upper", "mean_simple_regret",
            "mean_survivors",
        )} for row in results],
        "artifact": str(OUT),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
