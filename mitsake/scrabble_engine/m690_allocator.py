"""Fixed-budget root best-arm identification schedules for M690."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite, log, sqrt
from typing import Callable, Sequence

ARM_COUNT = 4
SAMPLE_BUDGET = 24
PSSH_INITIAL_PER_ARM = 2
PSSH_SURVIVORS = 2


@dataclass(frozen=True, slots=True)
class AllocationResult:
    selected_arm: int
    sample_counts: tuple[int, ...]
    sample_means: tuple[float, ...]
    schedule: tuple[int, ...]


def _observe(sample: Callable[[int, int], float], arm: int, scenario: int) -> float:
    value = float(sample(arm, scenario))
    if not isfinite(value):
        raise ValueError("M690 rollout reward must be finite")
    return value


def paired_successive_halving(sample: Callable[[int, int], float]) -> AllocationResult:
    """Allocate 2 evaluations/action, then 8 to each of 2 survivors.

    The callback receives only the action/scenario index being sampled. The
    allocator cannot inspect unrequested exploration values or references.
    """
    counts = [PSSH_INITIAL_PER_ARM] * ARM_COUNT
    observations: list[list[float]] = [[] for _ in range(ARM_COUNT)]
    schedule: list[int] = []
    for scenario in range(PSSH_INITIAL_PER_ARM):
        for arm in range(ARM_COUNT):
            observations[arm].append(_observe(sample, arm, scenario))
            schedule.append(arm)
    initial_means = [sum(observations[arm]) / PSSH_INITIAL_PER_ARM
                     for arm in range(ARM_COUNT)]
    survivors = sorted(range(ARM_COUNT), key=lambda arm: (-initial_means[arm], arm))[:PSSH_SURVIVORS]
    for arm in survivors:
        for scenario in range(PSSH_INITIAL_PER_ARM, 10):
            schedule.append(arm)
            observations[arm].append(_observe(sample, arm, scenario))
            counts[arm] += 1
    means = tuple(sum(observations[arm]) / counts[arm] if counts[arm] else 0.0
                  for arm in range(ARM_COUNT))
    selected = max(survivors, key=lambda arm: (means[arm], -arm))
    if len(schedule) != SAMPLE_BUDGET:
        raise AssertionError("M690 PSSH schedule violated its fixed evaluation budget")
    return AllocationResult(selected, tuple(counts), means, tuple(schedule))


def ucb1_allocation(sample: Callable[[int, int], float]) -> AllocationResult:
    """Allocate 24 callback evaluations with UCB1; ties use lowest arm index."""
    counts = [0] * ARM_COUNT
    sums = [0.0] * ARM_COUNT
    schedule: list[int] = []
    observations: list[list[float]] = [[] for _ in range(ARM_COUNT)]
    for arm in range(ARM_COUNT):
        schedule.append(arm)
        counts[arm] = 1
        sums[arm] = _observe(sample, arm, 0)
        observations[arm].append(sums[arm])
    while len(schedule) < SAMPLE_BUDGET:
        total = len(schedule)
        scores = [sums[arm] / counts[arm] + sqrt(2.0 * log(total) / counts[arm])
                  for arm in range(ARM_COUNT)]
        arm = max(range(ARM_COUNT), key=lambda index: (scores[index], -index))
        schedule.append(arm)
        outcome = _observe(sample, arm, counts[arm])
        observations[arm].append(outcome)
        sums[arm] += outcome
        counts[arm] += 1
    means = tuple(sums[arm] / counts[arm] for arm in range(ARM_COUNT))
    selected = max(range(ARM_COUNT), key=lambda arm: (means[arm], -arm))
    return AllocationResult(selected, tuple(counts), means, tuple(schedule))


def reference_means(outcomes: Sequence[Sequence[float]]) -> tuple[float, ...]:
    """Summarize an independent action-by-scenario reference matrix."""
    if len(outcomes) != ARM_COUNT or not outcomes or not outcomes[0]:
        raise ValueError("M690 reference requires four nonempty action rows")
    scenario_count = len(outcomes[0])
    if any(len(row) != scenario_count for row in outcomes):
        raise ValueError("M690 reference matrix must be rectangular")
    means = tuple(sum(map(float, row)) / scenario_count for row in outcomes)
    if any(not isfinite(value) for row in outcomes for value in row):
        raise ValueError("M690 reference rewards must be finite")
    return means


def reference_winner(outcomes: Sequence[Sequence[float]]) -> int:
    means = reference_means(outcomes)
    return max(range(ARM_COUNT), key=lambda arm: (means[arm], -arm))


def simple_regret(result: AllocationResult,
                  independent_reference: Sequence[Sequence[float]]) -> float:
    """Score a frozen recommendation only after its reference matrix exists."""
    means = reference_means(independent_reference)
    return max(means) - means[result.selected_arm]


def reference_action_stable(first: Sequence[Sequence[float]],
                            second: Sequence[Sequence[float]]) -> bool:
    return reference_winner(first) == reference_winner(second)
