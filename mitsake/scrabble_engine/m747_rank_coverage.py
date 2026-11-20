"""M747 fixed-width action support via hidden-world top-rank coverage."""
from __future__ import annotations

import numpy as np


def _validate(pilot: np.ndarray, static_equity: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    p = np.asarray(pilot, dtype=np.float64)
    e = np.asarray(static_equity, dtype=np.float64)
    if p.ndim != 2 or p.shape[0] < 1 or p.shape[1] < 1:
        raise ValueError("pilot must be a nonempty actions-by-worlds matrix")
    if e.shape != (p.shape[0],):
        raise ValueError("static_equity must have one value per action")
    if not np.isfinite(p).all() or not np.isfinite(e).all():
        raise ValueError("pilot and static-equity values must be finite")
    return p, e


def _order_actions(values: np.ndarray, static_equity: np.ndarray) -> list[int]:
    return sorted(range(values.size), key=lambda a: (-float(values[a]), -float(static_equity[a]), a))


def _pilot_order(values: np.ndarray) -> list[int]:
    return sorted(range(values.size), key=lambda a: (-float(values[a]), a))


def scalar_top_k(pilot: np.ndarray, static_equity: np.ndarray, k: int = 12) -> tuple[int, ...]:
    p, e = _validate(pilot, static_equity)
    if not isinstance(k, int) or not 1 <= k <= p.shape[0]:
        raise ValueError("k must be an integer in [1, action_count]")
    means = p.mean(axis=1)
    return tuple(_order_actions(means, e)[:k])


def conditional_rank_coverage(pilot: np.ndarray, static_equity: np.ndarray,
                              k: int = 12, top_rank_count: int = 3) -> tuple[int, ...]:
    """Greedily cover pilot (world, top-rank slot) pairs with unique actions."""
    p, e = _validate(pilot, static_equity)
    n_actions, n_worlds = p.shape
    if not isinstance(k, int) or not 1 <= k <= n_actions:
        raise ValueError("k must be an integer in [1, action_count]")
    if not isinstance(top_rank_count, int) or not 1 <= top_rank_count <= n_actions:
        raise ValueError("top_rank_count must be in [1, action_count]")

    means = p.mean(axis=1)
    world_rankings = [
        _pilot_order(p[:, world])[:top_rank_count]
        for world in range(n_worlds)
    ]
    action_pairs: list[set[tuple[int, int]]] = [set() for _ in range(n_actions)]
    for world, ranking in enumerate(world_rankings):
        for rank_slot, action in enumerate(ranking):
            action_pairs[action].add((world, rank_slot))

    anchor = _order_actions(e, e)[0]
    selected = [anchor]
    covered = set(action_pairs[anchor])
    while len(selected) < k:
        candidates = [a for a in range(n_actions) if a not in selected]
        best = min(
            candidates,
            key=lambda a: (
                -len(action_pairs[a] - covered),
                -float(means[a]),
                -float(e[a]),
                a,
            ),
        )
        selected.append(best)
        covered.update(action_pairs[best])
    return tuple(selected)


def choose_best_from_support(deep_values: np.ndarray, support: tuple[int, ...]) -> int:
    values = np.asarray(deep_values, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] < 1 or values.shape[1] < 1:
        raise ValueError("deep_values must be a nonempty actions-by-worlds matrix")
    if not np.isfinite(values).all():
        raise ValueError("deep_values must be finite")
    if len(support) == 0 or len(set(support)) != len(support):
        raise ValueError("support must be nonempty and unique")
    if min(support) < 0 or max(support) >= values.shape[0]:
        raise ValueError("support action index out of bounds")
    means = values.mean(axis=1)
    return min(support, key=lambda a: (-float(means[a]), a))


def top_rank_pair_coverage(pilot: np.ndarray, support: tuple[int, ...],
                           top_rank_count: int = 3) -> float:
    p = np.asarray(pilot, dtype=np.float64)
    if p.ndim != 2 or not np.isfinite(p).all():
        raise ValueError("pilot must be a finite actions-by-worlds matrix")
    n_actions, n_worlds = p.shape
    if not support or len(set(support)) != len(support):
        raise ValueError("support must be nonempty and unique")
    covered = 0
    for world in range(n_worlds):
        ranking = np.argsort(-p[:, world], kind="stable")[:top_rank_count]
        covered += sum(int(action in support) for action in ranking)
    return covered / float(n_worlds * top_rank_count)
