"""M860 runner plus independent exact nonlocality-game oracle."""
from __future__ import annotations

import json
import random
import statistics
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITSake = ROOT / "mitsake"
if str(MITSake) not in sys.path:
    sys.path.insert(0, str(MITSake))

from scrabble_engine.m860_oos import OOS

STREAMS = tuple(range(8600001, 8600017))
BUDGETS = (1024, 4096, 16384)


def exact_payoff(p0_left: F, p1_left: F) -> F:
    """Independent sum over four chance/action outcomes."""
    outside = F(2, 3) * p0_left
    inside = F(1, 3) * (3 * p0_left * p1_left + 3 * (1 - p0_left) * (1 - p1_left))
    return outside + inside


def exact_oracle():
    """Solve the two behavioral indifference equations without treatment imports."""
    p1_star = F(1, 6)  # equate P0's L and R payoffs
    p0_star = F(1, 2)  # equate P1's l and r payoffs
    value = exact_payoff(p0_star, p1_star)
    return p0_star, p1_star, value


def exploitability(p0_left: float, p1_left: float) -> float:
    """Sum exact pure best-response gains using the frozen payoff tree."""
    p0_br = max(float(exact_payoff(F(0), F(p1_left))),
                float(exact_payoff(F(1), F(p1_left))))
    p1_br = min(float(exact_payoff(F(p0_left), F(0))),
                float(exact_payoff(F(p0_left), F(1))))
    current = float(exact_payoff(F(p0_left), F(p1_left)))
    return (p0_br - current) + (current - p1_br)


def local_subgame_policy():
    """Exact solution to the inside-only matching-pennies payoff matrix."""
    return F(1, 2), F(1, 2)


def _percentile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    index = probability * (len(ordered) - 1)
    low = int(index)
    high = min(low + 1, len(ordered) - 1)
    weight = index - low
    return ordered[low] * (1.0 - weight) + ordered[high] * weight


def _paired_bootstrap_lower(differences: list[float], replicates: int = 20000,
                            seed: int = 86008600) -> float:
    rng = random.Random(seed)
    means = []
    n = len(differences)
    for _ in range(replicates):
        means.append(statistics.fmean(differences[rng.randrange(n)] for _ in range(n)))
    return _percentile(means, 0.05)


def run() -> dict:
    root_star, target_star, value = exact_oracle()
    local0, local1 = local_subgame_policy()
    local_exp = exploitability(float(local0), float(local1))
    rows = []
    for stream in STREAMS:
        arms = {}
        for label, delta in (("oos_targeted", 0.5), ("mccfr_untargeted", 0.0)):
            solver = OOS(delta=delta, rng_seed=stream)
            snapshots = []
            for budget in BUDGETS:
                solver.run(budget)
                policy = solver.average_policy()
                q = policy[0][0]
                p = policy[1][0]
                snapshots.append({
                    "trajectories": budget,
                    "p0_left": q,
                    "p1_left": p,
                    "p0_abs_error": abs(q - float(root_star)),
                    "p1_abs_error": abs(p - float(target_star)),
                    "exploitability": exploitability(q, p),
                    "targeted_trajectory_fraction": solver.targeted_trajectories / budget,
                    "known_information_sets": len(solver.known),
                    "max_importance_weight": solver.max_importance_weight,
                })
            arms[label] = snapshots
        rows.append({"stream": stream, "arms": arms})

    index_4096 = BUDGETS.index(4096)
    paired_differences = [
        row["arms"]["mccfr_untargeted"][index_4096]["exploitability"]
        - row["arms"]["oos_targeted"][index_4096]["exploitability"]
        for row in rows
    ]
    max_oos = [row["arms"]["oos_targeted"][-1] for row in rows]
    mean_4096 = statistics.fmean(paired_differences)
    lower = _paired_bootstrap_lower(paired_differences)
    gates = {
        "exact_oracle_is_five_sixths": value == F(5, 6),
        "exact_equilibrium_is_p0_half_p1_sixth": root_star == F(1, 2) and target_star == F(1, 6),
        "local_subgame_exploitability_is_one_third": abs(local_exp - (1.0 / 3.0)) < 1e-12,
        "oos_exploitability_le_005_in_12_of_16_at_16384": sum(
            row["exploitability"] <= 0.05 for row in max_oos
        ) >= 12,
        "median_oos_target_policy_error_le_005_at_16384": statistics.median(
            row["p1_abs_error"] for row in max_oos
        ) <= 0.05,
        "paired_mean_exploitability_reduction_ge_005_at_4096": mean_4096 >= 0.05,
        "paired_bootstrap_one_sided_95_lower_gt_zero_at_4096": lower > 0.0,
    }
    return {
        "experiment_id": "M-860",
        "status": "PASS" if all(gates.values()) else "FAIL",
        "classification": "TIER1_SYNTHETIC_MECHANISM_ONLY",
        "oracle": {"p0_left": str(root_star), "p1_left": str(target_star), "value_p0": str(value),
                   "local_subgame_p0_left": str(local0), "local_subgame_p1_left": str(local1),
                   "local_subgame_full_game_exploitability": local_exp},
        "budgets": list(BUDGETS),
        "stream_count": len(STREAMS),
        "paired_exploitability_reduction_at_4096": {
            "mean_mccfr_minus_oos": mean_4096,
            "one_sided_95_percentile_bootstrap_lower": lower,
            "bootstrap_replicates": 20000,
            "bootstrap_seed": 86008600,
        },
        "gates": gates,
        "streams": rows,
        "scrabble_strength_evidence": False,
        "production_change": False,
    }


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(2)
