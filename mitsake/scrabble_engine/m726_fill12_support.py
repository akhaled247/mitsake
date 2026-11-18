"""Equal-call paired evaluation helpers for the M726 root-support comparison."""
from __future__ import annotations

import math
from statistics import fmean
from collections.abc import Callable, Sequence

ACTION_LIMIT = 12
DISCOVERY_BUDGET = 192
VALIDATION_WORLDS = 128
TOTAL_CALLS = 2 * DISCOVERY_BUDGET + 2 * VALIDATION_WORLDS


def balanced_counts(action_count: int, budget: int = DISCOVERY_BUDGET) -> tuple[int, ...]:
    if not 1 <= action_count <= ACTION_LIMIT:
        raise ValueError("M726 action support must contain 1-12 unique candidates")
    if budget < action_count:
        raise ValueError("M726 budget must sample every candidate")
    base, remainder = divmod(budget, action_count)
    result = tuple(base + int(i < remainder) for i in range(action_count))
    if sum(result) != budget or min(result) < 1 or max(result) - min(result) > 1:
        raise AssertionError("M726 balanced-call allocation invariant failed")
    return result


def stable_best(values: Sequence[float]) -> int:
    if not values or any(not math.isfinite(float(x)) for x in values):
        raise ValueError("M726 selection values must be nonempty and finite")
    return max(range(len(values)), key=lambda i: (float(values[i]), -i))


def requested_support(actions: Sequence, width: int = ACTION_LIMIT) -> tuple:
    """Apply SearchAgent's final width cap after its pool generator returns a union."""
    if width < 1 or len(set(actions)) != len(actions):
        raise ValueError("M726 ranked pool must be unique and width positive")
    return tuple(actions[:width])


def validate_support(python_legal, rust_legal, control_actions, treatment_actions,
                     expected_treatment: int = 12) -> dict:
    py, legal = list(python_legal), list(rust_legal)
    control, treatment = list(control_actions), list(treatment_actions)
    result = {
        "python_legal_unique": len(set(py)) == len(py),
        "rust_legal_unique": len(set(legal)) == len(legal),
        "python_rust_legal_sets_equal": set(py) == set(legal),
        "control_unique": len(set(control)) == len(control),
        "treatment_unique": len(set(treatment)) == len(treatment),
        "control_is_legal": set(control).issubset(set(legal)),
        "treatment_is_legal": set(treatment).issubset(set(legal)),
        "control_count_in_range": 1 <= len(control) <= ACTION_LIMIT,
        "treatment_count_expected": len(treatment) == expected_treatment,
    }
    result["passed"] = all(result.values())
    if not result["passed"]:
        raise ValueError(f"M726 candidate support integrity failure: {result}")
    result["control_action_count"] = len(control)
    result["treatment_action_count"] = len(treatment)
    result["overlap_count"] = len(set(control) & set(treatment))
    return result


def compare_supports(control_actions: Sequence, treatment_actions: Sequence,
                     discovery_worlds: Sequence, validation_worlds: Sequence,
                     evaluate: Callable[[object, object], float]) -> dict:
    if not control_actions or not treatment_actions:
        raise ValueError("M726 both candidate supports must be nonempty")
    if len(set(control_actions)) != len(control_actions) or len(set(treatment_actions)) != len(treatment_actions):
        raise ValueError("M726 candidate actions must be unique within each arm")
    if len(control_actions) > ACTION_LIMIT or len(treatment_actions) != ACTION_LIMIT:
        raise ValueError("M726 support sizes must be <=12 control and exactly 12 treatment")
    if len(validation_worlds) != VALIDATION_WORLDS:
        raise ValueError("M726 requires exactly 128 independent validation worlds")
    cc, tc = balanced_counts(len(control_actions)), balanced_counts(len(treatment_actions))
    max_discovery = max(max(cc), max(tc))
    if len(discovery_worlds) < max_discovery:
        raise ValueError("M726 does not have enough shared discovery worlds")
    world_ids = [world[0] if isinstance(world, tuple) else world for world in discovery_worlds[:max_discovery]]
    valid_ids = [world[0] if isinstance(world, tuple) else world for world in validation_worlds]
    if len(set(world_ids + valid_ids)) != len(world_ids) + len(valid_ids):
        raise ValueError("M726 discovery and validation world IDs must be disjoint and unique")

    calls = 0

    def values(actions, counts):
        nonlocal calls
        output = []
        for action, count in zip(actions, counts):
            samples = []
            for world in discovery_worlds[:count]:
                value = float(evaluate(action, world)); calls += 1
                if not math.isfinite(value):
                    raise ValueError("M726 discovery value is nonfinite")
                samples.append(value)
            output.append(fmean(samples))
        return output

    control_means = values(control_actions, cc)
    treatment_means = values(treatment_actions, tc)
    control_choice, treatment_choice = stable_best(control_means), stable_best(treatment_means)
    control_validation, treatment_validation = [], []
    for world in validation_worlds:
        control_value = float(evaluate(control_actions[control_choice], world)); calls += 1
        treatment_value = float(evaluate(treatment_actions[treatment_choice], world)); calls += 1
        if not math.isfinite(control_value) or not math.isfinite(treatment_value):
            raise ValueError("M726 validation value is nonfinite")
        control_validation.append(control_value)
        treatment_validation.append(treatment_value)
    if calls != TOTAL_CALLS:
        raise AssertionError(f"M726 expected {TOTAL_CALLS} calls, observed {calls}")
    paired = [t - c for t, c in zip(treatment_validation, control_validation)]
    return {
        "control_counts": list(cc), "treatment_counts": list(tc),
        "control_discovery_means": control_means, "treatment_discovery_means": treatment_means,
        "control_choice": control_choice, "treatment_choice": treatment_choice,
        "control_validation_values": control_validation,
        "treatment_validation_values": treatment_validation,
        "paired_validation_differences": paired,
        "treatment_minus_control_validation_mean": fmean(paired), "calls": calls,
    }
