"""Frozen A103 conditional quantile score-forecast model (default-off)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

MODEL_PATH = Path(__file__).with_name("a103_quantile_weights.json")
_CACHE = None


def load_model(path: Path | str | None = None) -> dict:
    global _CACHE
    if path is None and _CACHE is not None:
        return _CACHE
    data = json.loads(Path(path or MODEL_PATH).read_text(encoding="utf-8"))
    data["taus_array"] = np.asarray(data["taus"], dtype=np.float64)
    data["candidate_weights"] = np.asarray(
        data["candidate_weights"], dtype=np.float64
    )
    data["baseline_weights"] = np.asarray(data["baseline_weights"], dtype=np.float64)
    if path is None:
        _CACHE = data
    return data


def quantile_values(features, weights) -> list[float]:
    xa = np.concatenate(([1.0], np.asarray(features, dtype=np.float64)))
    w = np.asarray(weights, dtype=np.float64)
    return [float(row @ xa) for row in w]


def integrated_utility(features, model: dict, *, baseline: bool = False) -> float:
    weights = model["baseline_weights" if baseline else "candidate_weights"]
    scale = float(model["link_scale"])
    qs = quantile_values(features, weights)
    vals = []
    for q in qs:
        z = max(-50.0, min(50.0, q / scale))
        vals.append(1.0 / (1.0 + float(np.exp(-z))))
    return float(np.mean(vals))
