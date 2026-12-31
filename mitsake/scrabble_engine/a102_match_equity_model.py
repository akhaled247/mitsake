"""Frozen A102 direct match-equity model (default-off).

Candidate 3-class weights trained on fresh randomized guarded-policy games
and frozen before holdout in A102_MODEL_FREEZE_2026-12-28.json
(weights sha256 019cedcc78603c38f2c7d241c227eec3809facad202e76a7f91d579f90cb112e).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .value_conversion_model import (
    BASE_FEATURE_NAMES,
    CANDIDATE_FEATURE_NAMES,
    CLASSES,
    softmax_probs,
)

WEIGHTS_PATH = Path(__file__).with_name("a102_match_equity_weights.json")
SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4242000001

_CACHED: np.ndarray | None = None


def load_candidate_weights() -> np.ndarray:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    if data.get("classes") != list(CLASSES):
        raise ValueError("unexpected A102 class order")
    if data.get("feature_names") != list(CANDIDATE_FEATURE_NAMES):
        raise ValueError("unexpected A102 candidate features")
    if data.get("base_feature_names") != list(BASE_FEATURE_NAMES):
        raise ValueError("unexpected A102 base features")
    weights = np.asarray(data["candidate_weights"], dtype=np.float64)
    if weights.shape != (3, len(CANDIDATE_FEATURE_NAMES) + 1):
        raise ValueError("unexpected A102 candidate weight shape")
    _CACHED = weights
    return weights


def match_equity(weights: np.ndarray, candidate_features) -> float:
    """P(win) + 0.5 * P(tie) for one public post-reply state."""
    probs = softmax_probs(weights, candidate_features)
    return float(probs[2] + 0.5 * probs[1])
