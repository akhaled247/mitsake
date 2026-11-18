"""Pure pilot-covariance rule used by the M713 sampling diagnostic."""
from __future__ import annotations

import math
from collections.abc import Sequence


def pilot_leader_runner_covariance(values: Sequence[Sequence[float]]) -> tuple[int, int, float]:
    """Return pilot leaders and their unbiased sample covariance.

    Rows are shared worlds and columns are candidate actions. Ties go to the
    lowest candidate index, matching the registered action order.
    """
    matrix = tuple(tuple(float(value) for value in row) for row in values)
    if len(matrix) != 8 or not matrix[0] or any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError("M713 pilot requires exactly eight rows and a fixed nonempty action set")
    if len(matrix[0]) < 2 or any(not math.isfinite(value) for row in matrix for value in row):
        raise ValueError("M713 pilot needs at least two actions and finite returns")
    means = tuple(math.fsum(row[action] for row in matrix) / len(matrix)
                  for action in range(len(matrix[0])))
    leader, runner = sorted(range(len(means)), key=lambda action: (-means[action], action))[:2]
    mean_leader, mean_runner = means[leader], means[runner]
    covariance = math.fsum(
        (row[leader] - mean_leader) * (row[runner] - mean_runner) for row in matrix
    ) / (len(matrix) - 1)
    return leader, runner, covariance


def choose_shared_continuation(values: Sequence[Sequence[float]]) -> dict[str, int | float | bool]:
    leader, runner, covariance = pilot_leader_runner_covariance(values)
    return {"leader": leader, "runner_up": runner, "pilot_covariance": covariance,
            "use_shared_worlds": covariance > 0.0}
