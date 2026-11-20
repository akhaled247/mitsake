"""M749 synthetic response generator and fixed-budget root allocation."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


ACTION_COUNT = 12
WORLD_COUNT = 52
EVALUATION_BUDGET = 192
STAGE_WORLD_COUNTS = (4, 8, 16, 24)


@dataclass(frozen=True)
class SyntheticCase:
    stratum: str
    rewards: np.ndarray  # worlds x actions; stage allocation consumes 52 rows
    true_means: np.ndarray
    action_sigmas: np.ndarray


def make_case(index: int) -> SyntheticCase:
    if not isinstance(index, int) or not 0 <= index < 240:
        raise ValueError("case index must be in [0, 239]")
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([7490001, index])))
    gaps = rng.exponential(scale=0.35, size=ACTION_COUNT - 1)
    means = np.concatenate(([0.0], -np.cumsum(gaps))).astype(np.float64)
    common = rng.standard_normal(WORLD_COUNT)
    action_noise = rng.standard_normal((WORLD_COUNT, ACTION_COUNT))

    if index < 80:
        stratum = "correlated_gaussian"
        sigmas = np.ones(ACTION_COUNT, dtype=np.float64)
        noise = np.sqrt(0.8) * common[:, None] + np.sqrt(0.2) * action_noise
        rewards = means[None, :] + noise
        true_means = means
    elif index < 160:
        stratum = "heteroscedastic_gaussian"
        sigmas = rng.lognormal(mean=-0.25, sigma=0.65, size=ACTION_COUNT)
        noise = np.sqrt(0.4) * common[:, None] + np.sqrt(0.6) * action_noise
        rewards = means[None, :] + noise * sigmas[None, :]
        true_means = means
    else:
        stratum = "rare_catastrophe"
        sigmas = np.full(ACTION_COUNT, 0.7, dtype=np.float64)
        catastrophe = rng.random((WORLD_COUNT, ACTION_COUNT)) < 0.02
        rewards = (means[None, :] + rng.normal(0.0, 0.7, size=(WORLD_COUNT, ACTION_COUNT))
                   - 15.0 * catastrophe)
        true_means = means - 0.3
    if rewards.shape != (WORLD_COUNT, ACTION_COUNT) or not np.isfinite(rewards).all():
        raise RuntimeError("synthetic reward tensor invalid")
    return SyntheticCase(stratum, rewards.astype(np.float64), true_means, sigmas)


def uniform_select(rewards: np.ndarray) -> tuple[int, dict]:
    values = np.asarray(rewards, dtype=np.float64)
    if values.shape[0] < 16 or values.shape[1] != ACTION_COUNT or not np.isfinite(values[:16]).all():
        raise ValueError("uniform control needs at least 16 finite worlds for 12 actions")
    means = values[:16].mean(axis=0)
    return int(np.argmax(means)), {"evaluations": int(ACTION_COUNT * 16), "worlds_per_action": 16}


def sequential_halving(rewards: np.ndarray) -> tuple[int, dict]:
    values = np.asarray(rewards, dtype=np.float64)
    if values.shape != (WORLD_COUNT, ACTION_COUNT) or not np.isfinite(values).all():
        raise ValueError("treatment needs a finite 52-by-12 reward tensor")
    active = list(range(ACTION_COUNT))
    stage_traces: list[dict] = []
    world_start = 0
    total = 0
    for stage, new_worlds in enumerate(STAGE_WORLD_COUNTS):
        world_end = world_start + new_worlds
        # All active actions see the same new worlds; ranking uses cumulative data.
        observed = values[:world_end, active]
        estimates = observed.mean(axis=0)
        total += len(active) * new_worlds
        stage_traces.append({
            "stage": stage,
            "active_actions": list(active),
            "new_world_indices": list(range(world_start, world_end)),
            "new_world_count": new_worlds,
            "cumulative_world_count": world_end,
            "stage_evaluations": len(active) * new_worlds,
        })
        if len(active) > 1:
            keep = (len(active) + 1) // 2
            active = [action for _, action in sorted(
                zip(estimates, active), key=lambda pair: (-float(pair[0]), pair[1])
            )[:keep]]
        world_start = world_end
    if total != EVALUATION_BUDGET or len(active) != 1 or world_start != WORLD_COUNT:
        raise RuntimeError("sequential-halving budget invariant failed")
    return active[0], {
        "evaluations": total,
        "stages": stage_traces,
        "world_indices_unique": len(set(range(WORLD_COUNT))) == WORLD_COUNT,
    }
