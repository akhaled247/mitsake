"""Pure schedule and execution helpers for the M724 paired root race."""
from __future__ import annotations

import math
from statistics import fmean
from collections.abc import Callable, Sequence

ACTION_COUNT = 12
STAGE_ADDITIONS = (4, 8, 16, 24)
STAGE_RETAIN = (6, 3, 2, 1)
CONTROL_WORLDS = 16
VALIDATION_WORLDS = 128
DISCOVERY_CALLS_PER_ARM = ACTION_COUNT * CONTROL_WORLDS
TOTAL_CALLS = 2 * DISCOVERY_CALLS_PER_ARM + 2 * VALIDATION_WORLDS


def stable_best(values: Sequence[float]) -> int:
    if not values or any(not math.isfinite(float(value)) for value in values):
        raise ValueError("M724 values must be nonempty and finite")
    return max(range(len(values)), key=lambda i: (float(values[i]), -i))


def run_paired_race(actions: Sequence, treatment_stages: Sequence[Sequence],
                    control_worlds: Sequence, validation_worlds: Sequence,
                    evaluate: Callable[[object, object], float]) -> dict:
    """Race 12 actions at exactly 192 discovery calls, then validate independently."""
    if len(actions) != ACTION_COUNT or len(set(actions)) != ACTION_COUNT:
        raise ValueError("M724 requires 12 unique ordered actions")
    if len(treatment_stages) != len(STAGE_ADDITIONS):
        raise ValueError("M724 requires four disjoint treatment stages")
    if tuple(map(len, treatment_stages)) != STAGE_ADDITIONS:
        raise ValueError("M724 treatment stage sizes must be 4, 8, 16, 24")
    if len(control_worlds) != CONTROL_WORLDS or len(validation_worlds) != VALIDATION_WORLDS:
        raise ValueError("M724 requires 16 control and 128 validation worlds")
    all_worlds = [world for stage in treatment_stages for world in stage]
    if len(set(all_worlds + list(control_worlds) + list(validation_worlds))) != 4 + 8 + 16 + 24 + 16 + 128:
        raise ValueError("M724 world identities must be unique across all streams")

    treatment_values: list[list[float]] = [[] for _ in actions]
    active = list(range(ACTION_COUNT))
    stage_survivors = []
    calls = 0
    for stage_index, (worlds, retain_count) in enumerate(zip(treatment_stages, STAGE_RETAIN)):
        for action_index in active:
            for world in worlds:
                value = float(evaluate(actions[action_index], world)); calls += 1
                if not math.isfinite(value):
                    raise ValueError("M724 treatment returned a nonfinite value")
                treatment_values[action_index].append(value)
        ranked = sorted(active, key=lambda i: (-fmean(treatment_values[i]), i))
        active = ranked[:retain_count]
        stage_survivors.append(list(active))
    treatment_choice = active[0]

    control_values = [[] for _ in actions]
    for index, action in enumerate(actions):
        for world in control_worlds:
            value = float(evaluate(action, world)); calls += 1
            if not math.isfinite(value):
                raise ValueError("M724 control returned a nonfinite value")
            control_values[index].append(value)
    control_choice = stable_best([fmean(values) for values in control_values])

    treatment_validation, control_validation = [], []
    for world in validation_worlds:
        left = float(evaluate(actions[treatment_choice], world)); calls += 1
        right = float(evaluate(actions[control_choice], world)); calls += 1
        if not math.isfinite(left) or not math.isfinite(right):
            raise ValueError("M724 validation returned a nonfinite value")
        treatment_validation.append(left); control_validation.append(right)
    if calls != TOTAL_CALLS:
        raise AssertionError(f"M724 expected {TOTAL_CALLS} calls, got {calls}")
    paired = [left - right for left, right in zip(treatment_validation, control_validation)]
    return {
        "treatment_choice": treatment_choice,
        "control_choice": control_choice,
        "stage_survivors": stage_survivors,
        "treatment_world_counts": [len(values) for values in treatment_values],
        "treatment_discovery_means": [fmean(values) if values else None for values in treatment_values],
        "control_discovery_means": [fmean(values) for values in control_values],
        "treatment_validation_values": treatment_validation,
        "control_validation_values": control_validation,
        "paired_validation_differences": paired,
        "treatment_validation_mean": fmean(treatment_validation),
        "control_validation_mean": fmean(control_validation),
        "treatment_minus_control_validation_mean": fmean(paired),
        "calls": calls,
    }
