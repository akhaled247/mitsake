"""Deterministic synthetic rank/value regimes for M747 Tier 1."""
from __future__ import annotations

import numpy as np


REGIMES = ("stable_ranks", "moderate_rank_noise", "rank_reversal")


def make_case(case_index: int) -> tuple[str, np.ndarray, np.ndarray, np.ndarray]:
    if not 0 <= case_index < 240:
        raise ValueError("M747 case index must be in [0, 239]")
    regime_index = case_index // 80
    regime = REGIMES[regime_index]
    latent_rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([74701, case_index, 0])))
    pilot_rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([74701, case_index, 1])))
    deep_rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([74701, case_index, 2])))
    equity_rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([74701, case_index, 3])))
    action_means = latent_rng.standard_normal(64, dtype=np.float64)
    effects = latent_rng.normal(0.0, 0.7, size=(64, 16))
    type_probabilities = latent_rng.dirichlet(np.ones(16, dtype=np.float64))
    conditional_values = action_means[:, None] + effects
    pilot_types = pilot_rng.choice(16, size=16, p=type_probabilities)
    deep_types = deep_rng.choice(16, size=128, p=type_probabilities)
    if regime == "stable_ranks":
        pilot = conditional_values[:, pilot_types] + pilot_rng.normal(0.0, 0.25, size=(64, 16))
    elif regime == "moderate_rank_noise":
        pilot = conditional_values[:, pilot_types] + pilot_rng.normal(0.0, 1.0, size=(64, 16))
    else:
        pilot = -conditional_values[:, pilot_types] + pilot_rng.normal(0.0, 0.5, size=(64, 16))
    deep = conditional_values[:, deep_types] + deep_rng.normal(0.0, 0.15, size=(64, 128))
    static_equity = action_means + equity_rng.normal(0.0, 0.75, size=64)
    return regime, pilot, deep, static_equity
