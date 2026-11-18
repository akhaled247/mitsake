"""Root-balanced pairwise logistic ranking for the M719 diagnostic."""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, isfinite
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class PairwiseRanker:
    mean: tuple[float, ...]
    scale: tuple[float, ...]
    weights: tuple[float, ...]
    temperature: float = 2.0
    alpha: float = 10.0

    def scores(self, features: Sequence[Sequence[float]]) -> tuple[float, ...]:
        x = np.asarray(features, dtype=np.float64)
        mean, scale, weights = map(np.asarray, (self.mean, self.scale, self.weights))
        if x.ndim != 2 or x.shape[1] != len(mean) or not np.isfinite(x).all():
            raise ValueError("M719 features have invalid shape or values")
        return tuple(map(float, ((x - mean) / scale) @ weights))

    def rank(self, features: Sequence[Sequence[float]]) -> tuple[int, ...]:
        scores = self.scores(features)
        return tuple(sorted(range(len(scores)), key=lambda i: (-scores[i], i)))


def _sigmoid(value: float) -> float:
    if value >= 0:
        z = exp(-value)
        return 1.0 / (1.0 + z)
    z = exp(value)
    return z / (1.0 + z)


def pairwise_targets(means: Sequence[float], *, temperature: float = 2.0):
    if temperature != 2.0 or len(means) < 2 or any(not isfinite(float(x)) for x in means):
        raise ValueError("M719 requires >=2 finite action means and temperature=2")
    return tuple((i, j, _sigmoid((float(means[i]) - float(means[j])) / temperature))
                 for i in range(len(means)) for j in range(i + 1, len(means)))


def fit_pairwise_ranker(
    roots: Sequence[tuple[Sequence[Sequence[float]], Sequence[float]]],
    *, temperature: float = 2.0,
    alpha: float = 10.0,
    max_iterations: int = 100,
) -> PairwiseRanker:
    """Fit root-balanced soft pairwise logistic loss by damped Newton steps."""
    if not roots or temperature != 2.0 or alpha != 10.0 or max_iterations != 100:
        raise ValueError("M719 fitting requires roots and frozen T=2, alpha=10, iterations=100")
    matrices, targets = [], []
    width = None
    for features, means in roots:
        x = np.asarray(features, dtype=np.float64)
        y = np.asarray(means, dtype=np.float64)
        if x.ndim != 2 or x.shape[0] != len(y) or x.shape[0] < 2:
            raise ValueError("each M719 root needs >=2 action feature rows and aligned means")
        if not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError("M719 training data must be finite")
        if width is None:
            width = x.shape[1]
        if x.shape[1] != width:
            raise ValueError("M719 feature widths differ across roots")
        matrices.append(x)
        targets.append(y)

    all_x = np.concatenate(matrices, axis=0)
    mean = all_x.mean(axis=0)
    scale = all_x.std(axis=0)
    scale[scale < 1e-12] = 1.0

    pair_x, pair_y, pair_w = [], [], []
    for x, y in zip(matrices, targets, strict=True):
        z = (x - mean) / scale
        pairs = pairwise_targets(y, temperature=temperature)
        root_weight = 1.0 / len(pairs)
        for i, j, preference in pairs:
            pair_x.append(z[i] - z[j])
            pair_y.append(preference)
            pair_w.append(root_weight)
    design = np.asarray(pair_x)
    labels = np.asarray(pair_y)
    weights = np.asarray(pair_w)
    coef = np.zeros(width, dtype=np.float64)

    def objective(candidate):
        logits = design @ candidate
        # Stable soft-label Bernoulli cross entropy.
        losses = np.logaddexp(0.0, logits) - labels * logits
        return float(weights @ losses + 0.5 * alpha * (candidate @ candidate))

    current = objective(coef)
    for _ in range(max_iterations):
        logits = design @ coef
        probs = 1.0 / (1.0 + np.exp(-np.clip(logits, -40.0, 40.0)))
        gradient = design.T @ (weights * (probs - labels)) + alpha * coef
        curvature = weights * probs * (1.0 - probs)
        hessian = (design.T * curvature) @ design + alpha * np.eye(width)
        step = np.linalg.solve(hessian, gradient)
        if float(np.max(np.abs(step))) < 1e-10:
            break
        rate = 1.0
        while rate >= 2.0 ** -20:
            candidate = coef - rate * step
            candidate_loss = objective(candidate)
            if candidate_loss <= current:
                break
            rate *= 0.5
        if rate < 2.0 ** -20:
            break
        coef, current = candidate, candidate_loss
        if float(np.max(np.abs(rate * step))) < 1e-9:
            break
    if not np.isfinite(coef).all():
        raise FloatingPointError("M719 optimizer produced nonfinite weights")
    return PairwiseRanker(tuple(map(float, mean)), tuple(map(float, scale)),
                          tuple(map(float, coef)), temperature, alpha)
