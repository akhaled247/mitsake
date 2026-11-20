"""Frozen synthetic payoff-matrix generation for M746 Tier 1."""
from __future__ import annotations

import numpy as np


STRATA = ("smooth", "mixed", "rare_catastrophe")


def make_case(case_index: int) -> tuple[str, np.ndarray, np.ndarray]:
    if not 0 <= case_index < 240:
        raise ValueError("M746 case index must be in [0, 239]")
    stratum_index = case_index // 80
    stratum = STRATA[stratum_index]
    proxy_rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([74601, case_index, 0])))
    residual_rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([74601, case_index, 2])))
    proxy = proxy_rng.standard_normal((128, 12), dtype=np.float64)
    noise_scale = 1.0 if stratum == "mixed" else 0.25
    exact = proxy + residual_rng.normal(0.0, noise_scale, size=(128, 12))
    if stratum == "rare_catastrophe":
        catastrophe_rng = np.random.Generator(
            np.random.PCG64(np.random.SeedSequence([74601, case_index, 3]))
        )
        catastrophic_worlds = np.flatnonzero(catastrophe_rng.random(128) < 0.02)
        for world in catastrophic_worlds:
            action = int(catastrophe_rng.integers(0, 12))
            exact[world, action] -= 25.0
    return stratum, proxy, exact


def control_worlds(case_index: int, k: int = 16) -> np.ndarray:
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([74601, case_index, 1])))
    return np.sort(rng.choice(128, size=k, replace=False)).astype(np.int64)
