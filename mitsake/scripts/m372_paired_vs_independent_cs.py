"""Held-out synthetic comparison of paired and independent action CS."""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

try:
    from m371_paired_cs_audit import DELTA, K, MAX_WORLDS, eb_cs_radius, wilson
except ModuleNotFoundError:
    from scripts.m371_paired_cs_audit import DELTA, K, MAX_WORLDS, eb_cs_radius, wilson


SEED = 3720001
BOOTSTRAP_SEED = 3720002
REPS = 500
PAIRS = [(i, j) for i in range(K) for j in range(i + 1, K)]
LEFT = np.array([p[0] for p in PAIRS], dtype=np.int64)
RIGHT = np.array([p[1] for p in PAIRS], dtype=np.int64)
PAIR_INDEX = {pair: q for q, pair in enumerate(PAIRS)}


def boundary(residual_ss: np.ndarray, n: int, alpha: float) -> np.ndarray:
    v = np.maximum(residual_ss, 1.0)
    epoch = np.floor(np.log2(v))
    ell = 1.4*np.log(epoch + 1.0) + math.log(3.105547277977581) + math.log(1.0/alpha)
    k1 = (2.0**0.25 + 2.0**-0.25) / math.sqrt(2.0)
    k2 = (math.sqrt(2.0) + 1.0) / 2.0
    return (np.sqrt(k1*k1*v*ell + k2*k2*ell*ell) + k2*ell) / n


def draw_world(rng: np.random.Generator, means: np.ndarray, common_amp: float,
               own_amp: float, signs: np.ndarray) -> np.ndarray:
    z = 1.0 if rng.integers(2) else -1.0
    eps = rng.choice(np.array([-1.0, 1.0]), size=K)
    return means + common_amp*signs*z + own_amp*eps


def paired_cs(rng: np.random.Generator, means: np.ndarray, common_amp: float,
              own_amp: float, signs: np.ndarray) -> dict:
    alpha = DELTA/(2*len(PAIRS))
    pair_sum = np.zeros(len(PAIRS))
    residual = np.zeros(len(PAIRS))
    arm_sum = np.zeros(K)
    active = list(range(K))
    evaluations = 0
    false_best = False
    for t in range(1, MAX_WORLDS+1):
        values = draw_world(rng, means, common_amp, own_amp, signs)
        evaluations += len(active)
        x = (values[LEFT]-values[RIGHT]+1.0)/2.0
        forecast = pair_sum/(t-1) if t > 1 else 0.5
        residual += (x-forecast)**2
        pair_sum += x
        arm_sum += values
        arm_mean = arm_sum/t
        leader = max(active, key=lambda i: (arm_mean[i], -i))
        radius = boundary(residual, t, alpha)
        advantage = 2.0*pair_sum/t-1.0
        advantage = np.where(LEFT == leader, advantage, -advantage)
        removed = []
        for i in active:
            if i == leader:
                continue
            q = PAIR_INDEX[(min(i, leader), max(i, leader))]
            if advantage[q]-2.0*radius[q] > 0.0:
                removed.append(i)
        if 0 in removed:
            false_best = True
        if removed:
            active = [i for i in active if i not in removed]
        if len(active) == 1:
            break
    choice = max(active, key=lambda i: (arm_sum[i]/t, -i))
    return {"choice": choice, "false_best_elimination": false_best,
            "evaluations": evaluations, "worlds": t}


def independent_cs(rng: np.random.Generator, means: np.ndarray, common_amp: float,
                   own_amp: float, signs: np.ndarray) -> dict:
    # Bonferroni over K two-sided arm sequences; each arm sample is independent.
    alpha = DELTA/(2*K)
    total = np.zeros(K)
    residual = np.zeros(K)
    counts = np.zeros(K, dtype=np.int64)
    active = list(range(K))
    evaluations = 0
    false_best = False
    for _ in range(MAX_WORLDS):
        for i in active:
            # Independent world draw for each arm; marginal return is unchanged.
            value = means[i] + common_amp*signs[i]*(1.0 if rng.integers(2) else -1.0)
            value += own_amp*(1.0 if rng.integers(2) else -1.0)
            forecast = total[i]/counts[i] if counts[i] else 0.5
            residual[i] += (value-forecast)**2
            total[i] += value
            counts[i] += 1
            evaluations += 1
        sample_means = total/np.maximum(counts, 1)
        radii = np.array([eb_cs_radius(int(counts[i]), float(residual[i]), alpha, 1.0)
                          for i in range(K)])
        leader = max(active, key=lambda i: (sample_means[i], -i))
        lower = sample_means[leader]-radii[leader]
        removed = [i for i in active if i != leader and lower > sample_means[i]+radii[i]]
        if 0 in removed:
            false_best = True
        if removed:
            active = [i for i in active if i not in removed]
        if len(active) == 1:
            break
    choice = max(active, key=lambda i: (total[i]/max(counts[i], 1), -i))
    return {"choice": choice, "false_best_elimination": false_best,
            "evaluations": evaluations, "worlds": int(counts.max())}


def uniform(rng: np.random.Generator, means: np.ndarray, common_amp: float,
            own_amp: float, signs: np.ndarray) -> dict:
    total = np.zeros(K)
    for _ in range(MAX_WORLDS):
        total += draw_world(rng, means, common_amp, own_amp, signs)
    return {"choice": int(np.argmax(total)), "false_best_elimination": False,
            "evaluations": K*MAX_WORLDS, "worlds": MAX_WORLDS}


def bootstrap_ci(differences: np.ndarray, rng: np.random.Generator) -> list[float]:
    indices = rng.integers(0, len(differences), size=(10_000, len(differences)))
    means = differences[indices].mean(axis=1)
    return [float(np.quantile(means, .025)), float(np.quantile(means, .975))]


def audit() -> dict:
    start = time.perf_counter()
    root_rng = np.random.default_rng(SEED)
    bootstrap_rng = np.random.default_rng(BOOTSTRAP_SEED)
    cells = []
    for gap in (.02, .06):
        means = np.full(K, .5-gap)
        means[0] = .5
        for fraction in (.5, .9):
            common_amp = .12*math.sqrt(fraction)
            own_amp = .12*math.sqrt(1.0-fraction)
            for structure in ("same_sign", "mixed_sign"):
                signs = np.ones(K)
                if structure == "mixed_sign":
                    signs[4:] = -1.0
                records = {name: [] for name in ("paired_cs", "independent_cs", "uniform")}
                for _ in range(REPS):
                    for name, fn in (("paired_cs", paired_cs), ("independent_cs", independent_cs),
                                     ("uniform", uniform)):
                        stream = np.random.default_rng(int(root_rng.integers(0, 2**63-1)))
                        records[name].append(fn(stream, means, common_amp, own_amp, signs))
                results = {}
                for name, rows in records.items():
                    regrets = np.array([gap if row["choice"] != 0 else 0.0 for row in rows])
                    errors = sum(row["false_best_elimination"] for row in rows)
                    results[name] = {
                        "false_best_eliminations": errors,
                        "false_best_rate": errors/REPS,
                        "false_best_wilson_95": wilson(errors, REPS),
                        "simple_regret_mean": float(regrets.mean()),
                        "best_selection_rate": float(np.mean([row["choice"] == 0 for row in rows])),
                        "mean_action_evaluations": float(np.mean([row["evaluations"] for row in rows])),
                        "mean_worlds": float(np.mean([row["worlds"] for row in rows])),
                    }
                delta = np.array([records["paired_cs"][i]["choice"] != 0 for i in range(REPS)], dtype=float)*gap
                delta -= np.array([records["independent_cs"][i]["choice"] != 0 for i in range(REPS)], dtype=float)*gap
                results["paired_minus_independent_regret"] = {
                    "mean": float(delta.mean()), "bootstrap_95": bootstrap_ci(delta, bootstrap_rng)
                }
                cells.append({"gap": gap, "common_noise_variance_fraction": fraction,
                              "loading_structure": structure, "replicates": REPS, "methods": results})
    return {"experiment": "M-372", "seed": SEED, "bootstrap_seed": BOOTSTRAP_SEED,
            "replicates_per_cell": REPS, "arms": K, "max_worlds": MAX_WORLDS,
            "max_action_evaluations": K*MAX_WORLDS, "familywise_alpha": DELTA,
            "cells": cells, "wall_seconds": time.perf_counter()-start,
            "interpretation_limit": "Held-out bounded synthetic comparison only; no Scrabble simulator or strength inference."}


if __name__ == "__main__":
    output = Path(__file__).resolve().parents[2] / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-372_paired_vs_independent_cs.json"
    result = audit()
    output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "wall_seconds": result["wall_seconds"], "cells": len(result["cells"])}, indent=2))
