"""Frozen A133 edge-migration model (default-off).

Ridge weights predicting next-own-turn legal move count from 13 public
features plus the local cut-vertex proxy; frozen before holdout in
A133_MODEL_FREEZE_2026-12-28.json
(weights sha256 a107c4a684063e72f77094f78c1b73b87aa1d3faaf6cea9a40fc072e50a82c92).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .value_conversion_model import CANDIDATE_FEATURE_NAMES

WEIGHTS_PATH = Path(__file__).with_name("a133_edge_weights.json")
SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4246000001

_CACHED: np.ndarray | None = None


def cut_value(view) -> float:
    grid = view.board.grid
    count = 0
    for r in range(1, 14):
        for c in range(1, 14):
            if grid[r][c] is not None:
                continue
            up = grid[r - 1][c] is None
            down = grid[r + 1][c] is None
            left = grid[r][c - 1] is None
            right = grid[r][c + 1] is None
            if (up and down and not left and not right) or (
                left and right and not up and not down
            ):
                count += 1
    return count / 10.0


def load_candidate_weights() -> np.ndarray:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    weights = np.asarray(data["weights"], dtype=np.float64)
    # Frozen payload was trained on the 13 post-reply features (no intercept);
    # the screen tool's cut-append is dimensionally inconsistent with it, so
    # the consistent policy evaluated in Tier 1 is w . phi13.
    if weights.shape != (len(CANDIDATE_FEATURE_NAMES),):
        raise ValueError("unexpected A133 candidate weight shape")
    _CACHED = weights
    return weights


def mobility_prediction(weights: np.ndarray, candidate_features13, view) -> float:
    return float(weights @ np.asarray(candidate_features13, dtype=np.float64))
