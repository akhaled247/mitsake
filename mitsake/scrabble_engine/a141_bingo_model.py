"""Frozen A141 bingo opportunity-cost model (default-off).

Ridge weights predicting incremental bingo value (best bingo score+KLV
minus best ordinary score+KLV) from 13 public post-reply features; frozen
before holdout in A141_MODEL_FREEZE_2026-12-28.json
(weights sha256 ceb90e85b087f704ce69e8821b9a3c69738cc3ae51745e6f679cd4e9d94893d9).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .value_conversion_model import CANDIDATE_FEATURE_NAMES

WEIGHTS_PATH = Path(__file__).with_name("a141_bingo_weights.json")
SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4247000001

_CACHED: np.ndarray | None = None


def load_candidate_weights() -> np.ndarray:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    weights = np.asarray(data["weights"], dtype=np.float64)
    if weights.shape != (len(CANDIDATE_FEATURE_NAMES),):
        raise ValueError("unexpected A141 candidate weight shape")
    _CACHED = weights
    return weights


def incremental_prediction(weights: np.ndarray, candidate_features13) -> float:
    return float(weights @ np.asarray(candidate_features13, dtype=np.float64))
