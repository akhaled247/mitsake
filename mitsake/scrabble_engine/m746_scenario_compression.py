"""M746 problem-driven hidden-world compression for research experiments."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True, slots=True)
class CompressionResult:
    medoids: tuple[int, ...]
    assignments: tuple[int, ...]
    weights: tuple[float, ...]
    estimated_action_values: tuple[float, ...]
    proxy_operations: int
    distance_operations: int


def cost_space_medoids(proxy_values: np.ndarray, k: int = 16) -> tuple[np.ndarray, np.ndarray, np.ndarray, int, int]:
    """Choose deterministic farthest-first medoids in standardized action-value space."""
    values = np.asarray(proxy_values, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] < 1 or values.shape[1] < 1:
        raise ValueError("proxy_values must be a nonempty worlds-by-actions matrix")
    if not np.isfinite(values).all():
        raise ValueError("proxy_values must be finite")
    n_worlds, n_actions = values.shape
    if not isinstance(k, int) or not 1 <= k <= n_worlds:
        raise ValueError("k must be an integer in [1, world_count]")

    mean = values.mean(axis=0)
    scale = values.std(axis=0)
    scale = np.maximum(scale, 1e-9)
    z = (values - mean) / scale
    distances = np.abs(z[:, None, :] - z[None, :, :]).sum(axis=2)

    selected = [0]
    min_distance = distances[:, 0].copy()
    while len(selected) < k:
        min_distance[np.asarray(selected, dtype=np.int64)] = -np.inf
        next_index = int(np.argmax(min_distance))
        selected.append(next_index)
        min_distance = np.minimum(min_distance, distances[:, next_index])
    medoids = np.asarray(selected, dtype=np.int64)
    assignments = np.argmin(distances[:, medoids], axis=1).astype(np.int64)
    counts = np.bincount(assignments, minlength=k)
    weights = counts.astype(np.float64) / float(n_worlds)
    proxy_operations = int(n_worlds * n_actions)
    distance_operations = int(n_worlds * n_worlds * n_actions + n_worlds * k * n_actions)
    return medoids, assignments, weights, proxy_operations, distance_operations


def estimate_from_medoids(proxy_values: np.ndarray, exact_values_at_medoids: np.ndarray,
                           k: int = 16) -> CompressionResult:
    proxy = np.asarray(proxy_values, dtype=np.float64)
    exact = np.asarray(exact_values_at_medoids, dtype=np.float64)
    medoids, assignments, weights, proxy_ops, distance_ops = cost_space_medoids(proxy, k)
    if exact.shape != (k, proxy.shape[1]):
        raise ValueError("exact_values_at_medoids must have shape (k, action_count)")
    if not np.isfinite(exact).all():
        raise ValueError("exact_values_at_medoids must be finite")
    action_values = weights @ exact
    return CompressionResult(
        medoids=tuple(int(i) for i in medoids),
        assignments=tuple(int(i) for i in assignments),
        weights=tuple(float(w) for w in weights),
        estimated_action_values=tuple(float(v) for v in action_values),
        proxy_operations=proxy_ops,
        distance_operations=distance_ops,
    )


def select_action(values: tuple[float, ...] | np.ndarray) -> int:
    """Choose max estimated value with deterministic lowest-index tie breaking."""
    array = np.asarray(values, dtype=np.float64)
    if array.ndim != 1 or array.size == 0 or not np.isfinite(array).all():
        raise ValueError("action values must be a finite nonempty vector")
    return int(np.argmax(array))
