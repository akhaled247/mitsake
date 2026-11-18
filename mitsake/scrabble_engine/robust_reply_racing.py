"""M674 research-only regret-bound racing selector.

This module is isolated from production search. It consumes a fixed utility
tensor indexed by action, reply model, and shared rack-world index.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass
from collections.abc import Callable, Sequence


@dataclass(frozen=True)
class RacingResult:
    selected_action: int
    allocation_by_action: tuple[int, ...]
    evaluator_calls: int
    estimated_regret_by_action: tuple[float, ...]
    uncertainty_by_action: tuple[float, ...]


def regret_bound_racing(
    utilities: Sequence[Sequence[Sequence[float]]],
    *,
    evaluator_calls: int,
    pilot_worlds: int = 8,
) -> RacingResult:
    """Allocate paired action-world blocks toward uncertain regret contenders.

    ``utilities[action][model][world]`` is the utility for one root action,
    reply model, and position-specific shared rack world. A block evaluates
    one action on one world under every model, so its cost is the model count.
    Samples are revealed in common-world prefix order for every action.
    """
    action_count = len(utilities)
    if action_count < 2:
        raise ValueError("racing needs at least two root actions")
    model_count = len(utilities[0])
    if model_count < 1 or any(len(row) != model_count for row in utilities):
        raise ValueError("utility tensor must have a nonempty, rectangular model axis")
    world_count = len(utilities[0][0])
    if world_count < 1 or any(
        len(values) != world_count for action in utilities for values in action
    ):
        raise ValueError("utility tensor must have a nonempty, rectangular world axis")
    if not all(math.isfinite(float(value)) for action in utilities for model in action for value in model):
        raise ValueError("utilities must be finite")
    return regret_bound_racing_from_evaluator(
        action_count=action_count,
        model_count=model_count,
        world_count=world_count,
        evaluator_calls=evaluator_calls,
        evaluate_block=lambda action, world: tuple(
            float(utilities[action][model][world]) for model in range(model_count)
        ),
        pilot_worlds=pilot_worlds,
    )


def regret_bound_racing_from_evaluator(
    *,
    action_count: int,
    model_count: int,
    world_count: int,
    evaluator_calls: int,
    evaluate_block: Callable[[int, int], Sequence[float]],
    pilot_worlds: int = 8,
) -> RacingResult:
    """Run racing lazily; ``evaluate_block`` is called only for allocated blocks."""
    if action_count < 2 or model_count < 1 or world_count < 2:
        raise ValueError("racing requires >=2 actions and worlds and >=1 model")
    if pilot_worlds < 2 or pilot_worlds > world_count:
        raise ValueError("pilot_worlds must be in [2, world_count]")
    if evaluator_calls <= 0 or evaluator_calls % model_count:
        raise ValueError("evaluator_calls must be a positive multiple of model_count")
    block_budget = evaluator_calls // model_count
    pilot_blocks = action_count * pilot_worlds
    if block_budget < pilot_blocks:
        raise ValueError("call budget cannot fund the full-action pilot")
    if block_budget > action_count * world_count:
        raise ValueError("call budget exceeds available shared-world blocks")

    counts = [0] * action_count
    observations: list[list[list[float]]] = [
        [[] for _ in range(model_count)] for _ in range(action_count)
    ]

    def sample(action: int) -> None:
        world = counts[action]
        row = tuple(float(value) for value in evaluate_block(action, world))
        if len(row) != model_count or not all(math.isfinite(value) for value in row):
            raise ValueError("evaluate_block must return one finite value per model")
        for model, value in enumerate(row):
            observations[action][model].append(value)
        counts[action] += 1

    for action in range(action_count):
        for _ in range(pilot_worlds):
            sample(action)

    def estimates() -> tuple[list[float], list[float]]:
        means = [
            [
                math.fsum(observations[action][model])
                / counts[action]
                for model in range(model_count)
            ]
            for action in range(action_count)
        ]
        regrets = [
            max(
                max(means[other][model] for other in range(action_count))
                - means[action][model]
                for model in range(model_count)
            )
            for action in range(action_count)
        ]
        uncertainty = [
            max(
                statistics.stdev(
                    observations[action][model]
                )
                / math.sqrt(counts[action])
                for model in range(model_count)
            )
            for action in range(action_count)
        ]
        return regrets, uncertainty

    while sum(counts) < block_budget:
        regrets, uncertainty = estimates()
        minimum = min(regrets)
        largest_uncertainty = max(uncertainty)
        if largest_uncertainty == 0.0:
            target = min(range(action_count), key=lambda i: (regrets[i], i))
        else:
            contenders = [
                i
                for i in range(action_count)
                if regrets[i] <= minimum + 2.0 * uncertainty[i] + 2.0 * largest_uncertainty
            ]
            target = min(contenders, key=lambda i: (-uncertainty[i], i))
        if counts[target] >= world_count:
            eligible = [i for i in range(action_count) if counts[i] < world_count]
            if not eligible:
                raise RuntimeError("all action-world blocks exhausted before budget")
            target = min(eligible, key=lambda i: (-uncertainty[i], regrets[i], i))
        sample(target)

    regrets, uncertainty = estimates()
    selected = min(range(action_count), key=lambda i: (regrets[i], i))
    return RacingResult(
        selected_action=selected,
        allocation_by_action=tuple(counts),
        evaluator_calls=sum(counts) * model_count,
        estimated_regret_by_action=tuple(regrets),
        uncertainty_by_action=tuple(uncertainty),
    )
