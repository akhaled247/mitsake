"""Frozen A105 sparse rack-pair x supply-bin ridge model (default-off).

Weights trained on fresh randomized guarded-policy games and frozen before
holdout in A105_MODEL_FREEZE_2026-12-28.json
(weights sha256 15e3d106675e23360ff798917467ae050193b21ffa9ea158bc145382d6997295).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from .value_conversion_model import BASE_FEATURE_NAMES

WEIGHTS_PATH = Path(__file__).with_name("a105_pairs_weights.json")
SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4244000001
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
PAIR_COUNT = 378
BIN_COUNT = 3
SPARSE_DIM = PAIR_COUNT * BIN_COUNT

_PAIR_INDEX: dict[tuple[int, int], int] = {}
_idx = 0
for _a in range(27):
    for _b in range(_a, 27):
        _PAIR_INDEX[(_a, _b)] = _idx
        _idx += 1

_CACHED: np.ndarray | None = None


def _feature_hash() -> str:
    return hashlib.sha256(
        json.dumps([list(k) for k in sorted(_PAIR_INDEX.items())]).encode()
    ).hexdigest()[:16]


def load_candidate_weights() -> np.ndarray:
    global _CACHED
    if _CACHED is not None:
        return _CACHED
    data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    if data.get("base_feature_names") != list(BASE_FEATURE_NAMES):
        raise ValueError("unexpected A105 base features")
    if int(data.get("pair_count", -1)) != PAIR_COUNT or int(data.get("sparse_dim", -1)) != SPARSE_DIM:
        raise ValueError("unexpected A105 sparse dimensions")
    if data.get("pair_index_hash") != _feature_hash():
        raise ValueError("unexpected A105 pair index ordering")
    weights = np.asarray(data["candidate_weights"], dtype=np.float64)
    if weights.shape != (1 + len(BASE_FEATURE_NAMES) + SPARSE_DIM,):
        raise ValueError("unexpected A105 candidate weight shape")
    _CACHED = weights
    return weights


def sparse_features(view) -> np.ndarray:
    tokens = ["?" if t.is_blank else str(t.letter).upper() for t in view.rack]
    ids = sorted(LETTERS.index(t) for t in tokens)
    total_unseen = int(view.bag_count) + int(view.opponent_rack_size)
    bin_id = 0 if total_unseen <= 20 else (1 if total_unseen <= 45 else 2)
    out = np.zeros(SPARSE_DIM, dtype=np.float64)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = (ids[i], ids[j]) if ids[i] <= ids[j] else (ids[j], ids[i])
            pair = _PAIR_INDEX[(a, b)]
            out[pair * BIN_COUNT + bin_id] += 1.0 / 7.0
    return out


def pair_value(weights: np.ndarray, base_features, view) -> float:
    """Ridge terminal-spread value: intercept + base + sparse pair terms."""
    x = np.concatenate(
        ([1.0], np.asarray(base_features, dtype=np.float64), sparse_features(view))
    )
    return float(weights @ x)
