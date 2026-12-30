"""Frozen VALUE-104 delayed-return bootstrap value model (default-off).

TD afterstate weights predicting next-own-state bootstrap value from 13
public post-reply features; frozen before holdout in
VALUE104_MODEL_FREEZE_2026-12-28.json (weights sha256
743259fdef88c57d667c3a4829705ab2ca1491733e0625622d987f763e84f013).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .value_conversion_model import CANDIDATE_FEATURE_NAMES

WEIGHTS_PATH = Path(__file__).with_name("value104_option_weights.json")
SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4248000001

_CACHED: np.ndarray | None = None


def load_td_weights() -> np.ndarray:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    weights = np.asarray(data["td_candidate_weights"], dtype=np.float64)
    if weights.shape != (len(CANDIDATE_FEATURE_NAMES),):
        raise ValueError("unexpected VALUE-104 TD weight shape")
    _CACHED = weights
    return weights


def td_prediction(weights: np.ndarray, candidate_features13) -> float:
    return float(weights @ np.asarray(candidate_features13, dtype=np.float64))
