"""Frozen analysis helpers for the M738 descriptor-cell comparison."""
from __future__ import annotations

import random
from collections.abc import Sequence


def paired_cell_bootstrap(
    elite: Sequence[float], control: Sequence[float], *,
    resamples: int = 20_000, seed: int = 7_381_902,
) -> dict[str, float | int]:
    """Equal-weight paired cell bootstrap with a deterministic percentile interval."""
    if len(elite) != len(control) or not elite:
        raise ValueError("M738 bootstrap needs equally sized nonempty paired cells")
    if resamples < 1:
        raise ValueError("M738 bootstrap resamples must be positive")
    differences = [float(a) - float(b) for a, b in zip(elite, control)]
    rng = random.Random(int(seed))
    means = sorted(
        sum(differences[rng.randrange(len(differences))] for _ in differences)
        / len(differences)
        for _ in range(resamples)
    )
    # Linear interpolation matches the conventional empirical percentile definition.
    def percentile(probability: float) -> float:
        position = (len(means) - 1) * probability
        lower = int(position)
        upper = min(lower + 1, len(means) - 1)
        weight = position - lower
        return means[lower] * (1.0 - weight) + means[upper] * weight

    return {
        "cells": len(differences),
        "resamples": int(resamples),
        "seed": int(seed),
        "mean_delta": sum(differences) / len(differences),
        "ci95_low": percentile(0.025),
        "ci95_high": percentile(0.975),
    }
