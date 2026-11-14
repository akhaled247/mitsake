"""Synthetic audit of anytime paired-action confidence-sequence elimination.

The simulator is deliberately a bounded potential-outcome model. It does not
claim to reproduce Scrabble rollout returns or without-replacement tile draws.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np


DELTA = 0.05
SEED = 3710001
REPS = 1000
K = 8
MAX_WORLDS = 1024
ETA = 2.0
STITCH_S = 1.4
ZETA_STITCH = 3.105547277977581


def eb_cs_radius(n: int, residual_ss: float, alpha: float, span: float) -> float:
    """Two-sided stitched empirical-Bernstein CS radius from Howard et al.

    residual_ss is sum (X_t - forecast_t)^2 for predictable forecasts in
    [a,b]. For the paired treatment below X is normalized to [0,1].
    """
    if n < 1:
        return math.inf
    v = max(residual_ss, 1.0)
    epoch = max(0, math.floor(math.log(v, ETA)))
    ell = STITCH_S * math.log(epoch + 1.0) + math.log(ZETA_STITCH) + math.log(1.0 / alpha)
    k1 = (ETA**0.25 + ETA**-0.25) / math.sqrt(2.0)
    k2 = (math.sqrt(ETA) + 1.0) / 2.0
    boundary = math.sqrt(k1*k1*v*ell + k2*k2*span*span*ell*ell) + k2*span*ell
    return boundary / n


def wilson(successes: int, n: int) -> list[float]:
    z = 1.959963984540054
    p = successes / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n))/den
    half = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return [center-half, center+half]


def one_trial(rng: np.random.Generator, gap: float, common_fraction: float) -> dict:
    means = np.full(K, 0.5 - gap, dtype=float)
    means[0] = 0.5
    # Bounded centered Rademacher noise gives exactly known marginal means.
    common_amp = 0.12 * math.sqrt(common_fraction)
    own_amp = 0.12 * math.sqrt(1.0 - common_fraction)
    pairs = [(i, j) for i in range(K) for j in range(i + 1, K)]
    pair_index = {pair: q for q, pair in enumerate(pairs)}
    family_alpha = DELTA / (2 * len(pairs))
    left = np.fromiter((p[0] for p in pairs), dtype=np.int64)
    right = np.fromiter((p[1] for p in pairs), dtype=np.int64)
    pair_sums = np.zeros(len(pairs), dtype=float)
    residual_ss = np.zeros(len(pairs), dtype=float)
    active = list(range(K))
    false_elimination = False
    first_elim = None
    used = 0
    for t in range(1, MAX_WORLDS + 1):
        z = 1.0 if rng.integers(2) else -1.0
        eps = rng.choice(np.array([-1.0, 1.0]), size=K)
        values = means + common_amp*z + own_amp*eps
        used += len(active)
        # Center/scale every paired Xi-Xj from [-1,1] into [0,1].
        pair_values = (values[left] - values[right] + 1.0) / 2.0
        forecasts = pair_sums / (t - 1) if t > 1 else 0.5
        residual_ss += (pair_values - forecasts) ** 2
        pair_sums += pair_values
        # Empirical paired ranking: average observed arm value over the same worlds.
        if t == 1:
            sums = values.copy()
        else:
            sums += values
        observed_means = sums / t
        leader = max(active, key=lambda i: (observed_means[i], -i))
        v = np.maximum(residual_ss, 1.0)
        epoch = np.floor(np.log(v) / math.log(ETA))
        ell = STITCH_S*np.log(epoch + 1.0) + math.log(ZETA_STITCH) + math.log(1.0/family_alpha)
        k1 = (ETA**0.25 + ETA**-0.25) / math.sqrt(2.0)
        k2 = (math.sqrt(ETA) + 1.0) / 2.0
        radii = (np.sqrt(k1*k1*v*ell + k2*k2*ell*ell) + k2*ell) / t
        raw_contrasts = 2.0*pair_sums/t - 1.0
        is_left_leader = left == leader
        leader_advantage = np.where(is_left_leader, raw_contrasts, -raw_contrasts)
        removed = []
        for i in active:
            if i == leader:
                continue
            q = pair_index[(min(i, leader), max(i, leader))]
            if leader_advantage[q] - 2.0*radii[q] > 0.0:
                removed.append(i)
        if removed:
            best_mean = means.max()
            if any(means[i] == best_mean for i in removed):
                false_elimination = True
                if first_elim is None:
                    first_elim = t
            active = [i for i in active if i not in removed]
        if len(active) == 1:
            break
    choice = max(active, key=lambda i: (observed_means[i], -i))
    return {"false_elimination": false_elimination, "worlds": t, "evaluations": used,
            "simple_regret": float(means.max() - means[choice]), "choice": choice,
            "first_false_elimination_world": first_elim}


def audit() -> dict:
    started = time.perf_counter()
    rng = np.random.default_rng(SEED)
    cells = []
    for gap in (0.0, 0.02, 0.06):
        for common_fraction in (0.0, 0.5, 0.9):
            rows = [one_trial(rng, gap, common_fraction) for _ in range(REPS)]
            false_n = sum(x["false_elimination"] for x in rows)
            cells.append({
                "gap": gap, "common_noise_variance_fraction": common_fraction,
                "replicates": REPS, "false_elimination_count": false_n,
                "false_elimination_rate": false_n / REPS,
                "false_elimination_wilson_95": wilson(false_n, REPS),
                "mean_simple_regret": float(np.mean([x["simple_regret"] for x in rows])),
                "mean_worlds": float(np.mean([x["worlds"] for x in rows])),
                "median_worlds": float(np.median([x["worlds"] for x in rows])),
                "best_choice_rate": sum(x["choice"] == 0 for x in rows) / REPS,
            })
    return {"experiment": "M-371", "seed": SEED, "replicates_per_cell": REPS,
            "arms": K, "max_worlds": MAX_WORLDS, "delta_familywise": DELTA,
            "method": "shared-world paired contrasts; two-sided anytime empirical-Bernstein CS; Bonferroni over all unordered pairs",
            "cells": cells, "wall_seconds": time.perf_counter() - started,
            "interpretation_limit": "Bounded synthetic potential outcomes only; not a Scrabble strength or tile-world validity result."}


if __name__ == "__main__":
    output = Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-371_paired_cs_audit.json"
    result = audit()
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "wall_seconds": result["wall_seconds"], "cells": len(result["cells"])}, indent=2))
