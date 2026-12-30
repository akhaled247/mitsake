"""Frozen VALUE-109 two-round event-hazard models (default-off).

Four 3-class {sub15, ordinary, bingo} multinomial-logistic models
(own/rival rounds 1-2) on 13 public post-reply features with
position/class point prices; frozen before holdout in
VALUE109_MODEL_FREEZE_2026-12-28.json (weights sha256
b44aa3e51463d2c91f4a0ec6440a4660e305b6fb3a99c05c0191adcbeefa27ab).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .value_conversion_model import CANDIDATE_FEATURE_NAMES

WEIGHTS_PATH = Path(__file__).with_name("value109_event_weights.json")
SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4250000001
POSITIONS = ("own_r1", "own_r2", "riv_r1", "riv_r2")

_CACHED: dict | None = None


def load_models() -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    global _CACHED
    if _CACHED is None:
        data = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
        models = {
            pos: np.asarray(data["models"][pos], dtype=np.float64)
            for pos in POSITIONS
        }
        prices = {
            pos: np.asarray(data["prices"][pos], dtype=np.float64)
            for pos in POSITIONS
        }
        for pos in POSITIONS:
            if models[pos].shape != (3, len(CANDIDATE_FEATURE_NAMES) + 1):
                raise ValueError("unexpected VALUE-109 model shape")
            if prices[pos].shape != (3,):
                raise ValueError("unexpected VALUE-109 price shape")
        _CACHED = (models, prices)
    return _CACHED


def _probs(W: np.ndarray, feat) -> np.ndarray:
    xa = np.concatenate(([1.0], np.asarray(feat, dtype=np.float64)))
    logits = np.asarray(W) @ xa
    logits -= logits.max()
    e = np.exp(logits)
    return e / e.sum()


def ev2(models, prices, feat) -> float:
    def ev(pos: str) -> float:
        return float(np.dot(_probs(models[pos], feat), prices[pos]))

    return ev("own_r1") + ev("own_r2") - ev("riv_r1") - ev("riv_r2")
