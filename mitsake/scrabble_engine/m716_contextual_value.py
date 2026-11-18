"""Frozen eight-way context-by-action expansion and ridge fit for M716."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .m714_value_distillation import FEATURE_NAMES


INTERACTION_NAMES = (
    "bag_fraction_x_score",
    "bag_fraction_x_leave_value",
    "bag_fraction_x_tiles_played",
    "bag_fraction_x_bingo",
    "score_difference_fraction_x_score",
    "score_difference_fraction_x_leave_value",
    "board_occupancy_fraction_x_exposed_premium_squares",
    "legal_count_fraction_x_exposed_premium_squares",
)
M716_FEATURE_NAMES = FEATURE_NAMES + INTERACTION_NAMES
ALPHA = 10.0


def contextual_features(base_features) -> tuple[float, ...]:
    """Append the preregistered eight interaction terms to one M714 row."""
    x = np.asarray(base_features, dtype=np.float64)
    if x.shape != (len(FEATURE_NAMES),) or not np.isfinite(x).all():
        raise ValueError("M716 requires one finite 33-feature M714 row")
    bag_fraction = x[11] / 86.0
    score_difference_fraction = x[13] / 800.0
    board_occupancy_fraction = x[12] / 225.0
    legal_count_fraction = x[14] / 300.0
    exposed = x[32]
    interactions = (
        bag_fraction * x[1], bag_fraction * x[10], bag_fraction * x[2],
        bag_fraction * x[3], score_difference_fraction * x[1],
        score_difference_fraction * x[10], board_occupancy_fraction * exposed,
        legal_count_fraction * exposed,
    )
    return tuple(map(float, x)) + tuple(map(float, interactions))


@dataclass(frozen=True)
class ContextualRidgeModel:
    mean: tuple[float, ...]
    scale: tuple[float, ...]
    weights: tuple[float, ...]
    intercept: float
    alpha: float

    def predict(self, features) -> float:
        x = np.asarray(features, dtype=np.float64)
        mean, scale, weights = np.asarray(self.mean), np.asarray(self.scale), np.asarray(self.weights)
        if x.shape != mean.shape or not np.isfinite(x).all():
            raise ValueError("M716 feature vector has invalid shape or values")
        return float(self.intercept + np.dot((x - mean) / scale, weights))

    def to_dict(self) -> dict:
        return {"feature_names": list(M716_FEATURE_NAMES), "mean": list(self.mean),
                "scale": list(self.scale), "weights": list(self.weights),
                "intercept": self.intercept, "alpha": self.alpha}


def fit_contextual_ridge(features, targets, *, alpha: float = ALPHA) -> ContextualRidgeModel:
    x = np.asarray(features, dtype=np.float64)
    y = np.asarray(targets, dtype=np.float64)
    if (x.ndim != 2 or x.shape[1] != len(M716_FEATURE_NAMES)
            or y.shape != (x.shape[0],) or x.shape[0] < 2):
        raise ValueError("M716 training matrix/target shape mismatch")
    if not np.isfinite(x).all() or not np.isfinite(y).all() or alpha != ALPHA:
        raise ValueError("M716 requires finite data and frozen alpha=10")
    mean = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-12] = 1.0
    z = (x - mean) / scale
    y_mean = float(y.mean())
    weights = np.linalg.solve(z.T @ z + ALPHA * np.eye(z.shape[1]), z.T @ (y - y_mean))
    return ContextualRidgeModel(tuple(map(float, mean)), tuple(map(float, scale)),
                                tuple(map(float, weights)), y_mean, ALPHA)
