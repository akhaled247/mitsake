"""Frozen A107 policy-disagreement distillation model (default-off).

Linear ranking weights distilled from agreement labels of two independent
continuation policies; frozen before holdout in
A107_MODEL_FREEZE_2026-12-28.json
(weights sha256 f1e15ecfe0e3c9d275b663d5267b1f30c7a08a945dba72a50481849d71d0b18e).
Features reuse the A101 actor-public action features.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .a101_paired_advantage_model import FEATURE_NAMES, move_features

WEIGHTS_PATH = Path(__file__).with_name("a107_distill_weights.json")

_CACHED: np.ndarray | None = None


def load_candidate_weights() -> np.ndarray:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    if int(data.get("feature_dim", -1)) != len(FEATURE_NAMES):
        raise ValueError("unexpected A107 feature dimension")
    weights = np.asarray(data["weights"], dtype=np.float64)
    if weights.shape != (len(FEATURE_NAMES),):
        raise ValueError("unexpected A107 weight shape")
    _CACHED = weights
    return weights


def distill_score(weights: np.ndarray, view, move) -> float:
    return float(weights @ np.asarray(move_features(view, move), dtype=np.float64))
