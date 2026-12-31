"""Frozen A106 future-points decomposition model (default-off).

Separate own/rival future-gross ridge weights trained on fresh randomized
guarded-policy games and frozen before holdout in
A106_MODEL_FREEZE_2026-12-28.json
(weights sha256 01137e0bb4565e8eb69312519c3c8bc72be5156692d452174eb0d710724448ff).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .value_conversion_model import CANDIDATE_FEATURE_NAMES

WEIGHTS_PATH = Path(__file__).with_name("a106_decomp_weights.json")
SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4245000001

_CACHED: tuple[np.ndarray, np.ndarray] | None = None


def load_candidate_weights() -> tuple[np.ndarray, np.ndarray]:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    own = np.asarray(data["own_candidate"], dtype=np.float64)
    rival = np.asarray(data["rival_candidate"], dtype=np.float64)
    expected = len(CANDIDATE_FEATURE_NAMES) + 1
    if own.shape != (expected,) or rival.shape != (expected,):
        raise ValueError("unexpected A106 candidate weight shapes")
    _CACHED = (own, rival)
    return _CACHED


def future_value(
    weights: tuple[np.ndarray, np.ndarray], candidate_features
) -> float:
    """Predicted future own gross minus predicted future rival gross."""
    own, rival = weights
    x = np.concatenate(([1.0], np.asarray(candidate_features, dtype=np.float64)))
    return float(own @ x - rival @ x)
