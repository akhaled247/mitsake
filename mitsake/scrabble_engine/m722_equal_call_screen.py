"""Pure selection and accounting helpers for M722's equal-call screening test."""
from __future__ import annotations

import json
import math
from statistics import fmean
from collections.abc import Callable
from typing import Sequence

DISCOVERY_CALLS = 4_800
VALIDATION_WORLDS = 128
CONTROL_ACTIONS = 12
CONTROL_WORLDS = DISCOVERY_CALLS // CONTROL_ACTIONS
TOTAL_DISCOVERY_CALLS = 2 * DISCOVERY_CALLS
TOTAL_CALLS = TOTAL_DISCOVERY_CALLS + 2 * VALIDATION_WORLDS


def discovery_world_counts(action_count: int, budget: int = DISCOVERY_CALLS) -> tuple[int, ...]:
    """Allocate exactly `budget` evaluations across actions, with stable remainder order."""
    if action_count < CONTROL_ACTIONS:
        raise ValueError("M722 requires at least 12 unique legal actions")
    if budget < action_count:
        raise ValueError("M722 discovery budget must sample every legal action")
    base, remainder = divmod(budget, action_count)
    counts = tuple(base + int(index < remainder) for index in range(action_count))
    if sum(counts) != budget or min(counts) < 1 or max(counts) - min(counts) > 1:
        raise AssertionError("invalid M722 equal-call allocation")
    return counts


def stable_best(values: Sequence[float]) -> int:
    """Return the lowest index among tied finite action values."""
    if not values or any(not math.isfinite(float(value)) for value in values):
        raise ValueError("M722 action values must be a nonempty finite sequence")
    return max(range(len(values)), key=lambda index: (float(values[index]), -index))


def validate_paired_values(broad: Sequence[float], shortlist: Sequence[float]) -> dict:
    """Summarize independent validation samples of the two selected actions."""
    if len(broad) != VALIDATION_WORLDS or len(shortlist) != VALIDATION_WORLDS:
        raise ValueError("M722 validation must contain exactly 128 values per arm")
    if any(not math.isfinite(float(value)) for value in (*broad, *shortlist)):
        raise ValueError("M722 validation values must be finite")
    paired = [float(left) - float(right) for left, right in zip(broad, shortlist)]
    return {
        "broad_validation_values": [float(value) for value in broad],
        "shortlist_validation_values": [float(value) for value in shortlist],
        "paired_validation_differences": paired,
        "broad_validation_mean": fmean(map(float, broad)),
        "shortlist_validation_mean": fmean(map(float, shortlist)),
        "broad_minus_shortlist_validation_mean": fmean(paired),
    }


def screen_actions(broad_actions: Sequence, shortlist_actions: Sequence,
                   discovery_worlds: Sequence, validation_worlds: Sequence,
                   evaluate: Callable[[object, object], float]) -> dict:
    """Execute the preregistered equal-call screen and independent paired validation."""
    if len(shortlist_actions) != CONTROL_ACTIONS:
        raise ValueError("M722 shortlist must contain exactly 12 actions")
    if any(action not in broad_actions for action in shortlist_actions):
        raise ValueError("M722 shortlist actions must be drawn from all-legal support")
    if len(discovery_worlds) < CONTROL_WORLDS:
        raise ValueError("M722 needs 400 shared discovery worlds for the shortlist control")
    if len(validation_worlds) != VALIDATION_WORLDS:
        raise ValueError("M722 needs exactly 128 independent validation worlds")
    broad_counts = discovery_world_counts(len(broad_actions))
    control_counts = (CONTROL_WORLDS,) * CONTROL_ACTIONS
    broad_values: list[list[float]] = [[] for _ in broad_actions]
    control_values: list[list[float]] = [[] for _ in shortlist_actions]
    calls = 0
    for action_index, action in enumerate(broad_actions):
        for world in discovery_worlds[:broad_counts[action_index]]:
            value = float(evaluate(action, world)); calls += 1
            if not math.isfinite(value):
                raise ValueError("M722 broad discovery produced a nonfinite value")
            broad_values[action_index].append(value)
    for action_index, action in enumerate(shortlist_actions):
        for world in discovery_worlds[:CONTROL_WORLDS]:
            value = float(evaluate(action, world)); calls += 1
            if not math.isfinite(value):
                raise ValueError("M722 shortlist discovery produced a nonfinite value")
            control_values[action_index].append(value)
    if calls != 2 * DISCOVERY_CALLS:
        raise AssertionError("M722 discovery calls differ from registered equal budgets")
    broad_means = [fmean(values) for values in broad_values]
    control_means = [fmean(values) for values in control_values]
    broad_choice = stable_best(broad_means)
    control_choice = stable_best(control_means)
    broad_validation, control_validation = [], []
    for world in validation_worlds:
        broad_value = float(evaluate(broad_actions[broad_choice], world)); calls += 1
        control_value = float(evaluate(shortlist_actions[control_choice], world)); calls += 1
        if not math.isfinite(broad_value) or not math.isfinite(control_value):
            raise ValueError("M722 validation produced a nonfinite value")
        broad_validation.append(broad_value); control_validation.append(control_value)
    summary = validate_paired_values(broad_validation, control_validation)
    if calls != 2 * DISCOVERY_CALLS + 2 * VALIDATION_WORLDS:
        raise AssertionError("M722 total calls differ from registered budget")
    return {
        "broad_discovery_values": broad_means,
        "shortlist_discovery_values": control_means,
        "broad_choice": broad_choice,
        "shortlist_choice": control_choice,
        "broad_discovery_counts": list(broad_counts),
        "shortlist_discovery_counts": list(control_counts),
        **summary,
        "calls": calls,
    }


def make_result_shell(root: dict, candidate_keys: Sequence[Sequence], counts: Sequence[int],
                      control_keys: Sequence[Sequence], control_counts: Sequence[int]) -> dict:
    """Build and serialize-check the full row contract before native value calls."""
    if len(candidate_keys) < CONTROL_ACTIONS or len(counts) != len(candidate_keys):
        raise ValueError("M722 broad action/count shape mismatch")
    if len(control_keys) != CONTROL_ACTIONS or len(control_counts) != CONTROL_ACTIONS:
        raise ValueError("M722 shortlist action/count shape mismatch")
    if sum(counts) != DISCOVERY_CALLS or sum(control_counts) != DISCOVERY_CALLS:
        raise ValueError("M722 arms must receive exactly 4,800 discovery calls")
    if any(int(value) < 1 for value in (*counts, *control_counts)):
        raise ValueError("M722 every action must receive a discovery sample")
    if len({json.dumps(key, sort_keys=True) for key in candidate_keys}) != len(candidate_keys):
        raise ValueError("M722 broad support has duplicate action keys")
    if len({json.dumps(key, sort_keys=True) for key in control_keys}) != len(control_keys):
        raise ValueError("M722 shortlist has duplicate action keys")
    row = {
        "source_seed": int(root["source_seed"]),
        "turn_index": int(root["turn_index"]),
        "search_seat": int(root["search_seat"]),
        "opponent_profile": str(root["opponent_profile"]),
        "legal_count": len(candidate_keys),
        "broad_candidate_keys": candidate_keys,
        "shortlist_candidate_keys": control_keys,
        "broad_discovery_counts": [int(value) for value in counts],
        "shortlist_discovery_counts": [int(value) for value in control_counts],
        "broad_discovery_values": None,
        "shortlist_discovery_values": None,
        "broad_choice": None,
        "shortlist_choice": None,
        "broad_validation_values": None,
        "shortlist_validation_values": None,
        "paired_validation_differences": None,
        "broad_validation_mean": None,
        "shortlist_validation_mean": None,
        "broad_minus_shortlist_validation_mean": None,
        "discovery_world_ids": None,
        "validation_world_ids": None,
        "discovery_evaluator_ids": None,
        "validation_evaluator_ids": None,
        "discovery_calls_per_arm": DISCOVERY_CALLS,
        "total_discovery_calls": TOTAL_DISCOVERY_CALLS,
        "validation_calls": 2 * VALIDATION_WORLDS,
        "total_calls": TOTAL_CALLS,
        "elapsed_seconds": None,
    }
    json.dumps(row, allow_nan=False)
    return row
