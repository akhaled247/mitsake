"""Frozen A104 TD afterstate model (default-off).

Linear TD weights trained on fresh randomized guarded-policy games and
frozen before holdout in A104_MODEL_FREEZE_2026-12-28.json
(weights sha256 0c475fb29f69b35849746f1e977a20119d9359ba5d2df1cf3d0ee40f30fe7b90).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .value_conversion_model import BASE_FEATURE_NAMES, CANDIDATE_FEATURE_NAMES

WEIGHTS_PATH = Path(__file__).with_name("a104_td_weights.json")
SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4243000001

_CACHED: np.ndarray | None = None


def load_candidate_weights() -> np.ndarray:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    if data.get("feature_names") != list(CANDIDATE_FEATURE_NAMES):
        raise ValueError("unexpected A104 candidate features")
    if data.get("base_feature_names") != list(BASE_FEATURE_NAMES):
        raise ValueError("unexpected A104 base features")
    weights = np.asarray(data["td_candidate_weights"], dtype=np.float64)
    if weights.shape != (len(CANDIDATE_FEATURE_NAMES),):
        raise ValueError("unexpected A104 candidate weight shape")
    _CACHED = weights
    return weights


def td_value(weights: np.ndarray, candidate_features) -> float:
    """Linear afterstate value V(s) = w . phi(s) (spread points)."""
    return float(weights @ np.asarray(candidate_features, dtype=np.float64))
