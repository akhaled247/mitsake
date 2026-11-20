"""Pure decision logic for M733 disagreement-directed position discovery.

This module is experimental and is not wired into production move selection.
"""
from __future__ import annotations

import hashlib
import random
import statistics
from collections.abc import Sequence
from typing import Any


def _finite_matrix(matrix: Sequence[Sequence[float]], *, rows: int, cols: int,
                   label: str) -> list[list[float]]:
    if len(matrix) != rows or any(len(row) != cols for row in matrix):
        raise ValueError(f"{label} must have shape ({rows}, {cols})")
    result = [[float(value) for value in row] for row in matrix]
    if any(not (value == value and abs(value) != float("inf"))
           for row in result for value in row):
        raise ValueError(f"{label} contains a nonfinite value")
    return result


def pilot_disagreement(candidate_world_values: Sequence[Sequence[float]]) -> dict[str, Any]:
    """Return pilot leader and its mean-value gap over candidate zero.

    Input is candidates x common worlds. Lower candidate index breaks ties.
    """
    if len(candidate_world_values) != 12:
        raise ValueError("M733 requires exactly 12 candidates")
    world_count = len(candidate_world_values[0]) if candidate_world_values else 0
    if world_count != 8:
        raise ValueError("M733 pilot requires exactly 8 common worlds")
    values = _finite_matrix(candidate_world_values, rows=12, cols=8,
                            label="pilot matrix")
    means = [statistics.fmean(row) for row in values]
    leader = max(range(12), key=lambda index: (means[index], -index))
    return {
        "pilot_choice": leader,
        "pilot_means": means,
        "disagreement_gap": means[leader] - means[0],
    }


def select_cohorts(rows: Sequence[dict[str, Any]], *, mined_count: int = 20,
                   random_count: int = 20, selection_seed: int = 7331900
                   ) -> dict[str, list[dict[str, Any]]]:
    """Select high-disagreement roots and a disjoint random control cohort."""
    if mined_count < 1 or random_count < 1 or len(rows) < mined_count + random_count:
        raise ValueError("insufficient roots for disjoint M733 cohorts")
    keys = [(int(row["seed"]), int(row["game_index"])) for row in rows]
    if len(set(keys)) != len(keys):
        raise ValueError("M733 requires one unique root per source game")
    if any("disagreement_gap" not in row for row in rows):
        raise ValueError("every root requires a frozen pilot disagreement score")
    ranked = sorted(rows, key=lambda row: (
        -float(row["disagreement_gap"]), int(row["seed"]),
        int(row["game_index"]), int(row.get("turn_index", 0)),
    ))
    mined = ranked[:mined_count]
    mined_keys = {(int(row["seed"]), int(row["game_index"])) for row in mined}
    remainder = [row for row in rows
                 if (int(row["seed"]), int(row["game_index"])) not in mined_keys]
    rng = random.Random(selection_seed)
    controls = rng.sample(remainder, random_count)
    return {"mined": mined, "random": controls}


def candidate0_holdout_regret(candidate_world_values: Sequence[Sequence[float]]) -> dict[str, Any]:
    """Measure candidate-zero regret against the frozen 12-action holdout mean."""
    if len(candidate_world_values) != 12:
        raise ValueError("M733 requires exactly 12 candidates")
    world_count = len(candidate_world_values[0]) if candidate_world_values else 0
    if world_count != 256:
        raise ValueError("M733 holdout requires exactly 256 common worlds")
    values = _finite_matrix(candidate_world_values, rows=12, cols=256,
                            label="holdout matrix")
    means = [statistics.fmean(row) for row in values]
    oracle = max(range(12), key=lambda index: (means[index], -index))
    return {
        "holdout_means": means,
        "holdout_oracle": oracle,
        "candidate0_regret": means[oracle] - means[0],
    }


def derive_world_seed(root_seed: int, world_index: int, stream: str) -> int:
    """Derive stable independent pilot/holdout seeds from public root identity."""
    if stream not in {"pilot", "holdout"}:
        raise ValueError("stream must be 'pilot' or 'holdout'")
    if world_index < 0:
        raise ValueError("world index must be nonnegative")
    payload = f"M733:{stream}:{int(root_seed)}:{world_index}".encode("ascii")
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], "little")
