"""M743 calibrated score-margin / tiles-unseen win probability model."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np
from scipy.optimize import minimize
from scipy.special import ndtr


@dataclass(frozen=True, slots=True)
class ProbitSurface:
    tau: float
    alpha: float
    beta: float

    def probability(self, margin: float, tiles_unseen: int) -> float:
        margin = float(margin)
        tiles = int(tiles_unseen)
        if tiles < 0 or not np.isfinite(margin):
            raise ValueError("tiles must be nonnegative and margin finite")
        if tiles == 0:
            return 1.0 if margin > 0 else 0.0 if margin < 0 else 0.5
        sigma = self.alpha + self.beta * np.sqrt(tiles)
        return float(ndtr((margin - self.tau) / sigma))


CURRENT_SURFACE = ProbitSurface(tau=8.0, alpha=18.0, beta=8.0)


def _validate_rows(rows: Iterable[dict]) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    materialized = list(rows)
    if not materialized:
        raise ValueError("at least one training row is required")
    margin = np.asarray([float(row["margin"]) for row in materialized], dtype=float)
    tiles = np.asarray([int(row["tiles_unseen"]) for row in materialized], dtype=int)
    label = np.asarray([float(row["label"]) for row in materialized], dtype=float)
    cluster = np.asarray([int(row["seed"]) for row in materialized], dtype=np.int64)
    game_index = np.asarray([int(row["game_index"]) for row in materialized], dtype=np.int64)
    if (not np.isfinite(margin).all() or not np.isfinite(label).all()
            or np.any(tiles <= 0) or np.any((label < 0) | (label > 1))):
        raise ValueError("rows require finite margins, positive tiles, and labels in [0,1]")
    if np.unique(cluster).size < 3:
        raise ValueError("fit requires at least three independent seed clusters")
    if np.any((game_index != 0) & (game_index != 1)):
        raise ValueError("seat-swap game_index must be 0 or 1")
    return margin, tiles, label, cluster, game_index


def fit_surface(rows: Iterable[dict]) -> ProbitSurface:
    """Fit the preregistered monotone probit surface on development rows.

    Each seed cluster contributes equal total weight regardless of how many
    games or turns it contains.
    """
    margin, tiles, label, cluster, game_index = _validate_rows(rows)
    clusters = np.unique(cluster)
    games = {
        seed: [np.flatnonzero((cluster == seed) & (game_index == index))
               for index in (0, 1)]
        for seed in clusters
    }

    def objective(params: np.ndarray) -> float:
        tau, alpha, beta = params
        sigma = alpha + beta * np.sqrt(tiles)
        probs = np.clip(ndtr((margin - tau) / sigma), 1e-12, 1 - 1e-12)
        losses = -(label * np.log(probs) + (1 - label) * np.log1p(-probs))
        seed_losses = []
        for seed in clusters:
            game_losses = [float(np.mean(losses[index])) for index in games[seed] if len(index)]
            if len(game_losses) != 2:
                raise ValueError(f"seed cluster {seed} must include both seat-swap games")
            seed_losses.append(float(np.mean(game_losses)))
        return float(np.mean(seed_losses))

    result = minimize(
        objective,
        x0=np.asarray([8.0, 18.0, 8.0]),
        method="L-BFGS-B",
        bounds=((-30.0, 30.0), (5.0, 60.0), (0.0, 30.0)),
        options={"maxiter": 2000, "ftol": 1e-12, "gtol": 1e-8},
    )
    if not result.success or not np.isfinite(result.fun) or not np.isfinite(result.x).all():
        raise RuntimeError(f"M743 probit fit failed: {result.message}")
    tau, alpha, beta = map(float, result.x)
    return ProbitSurface(tau=tau, alpha=alpha, beta=beta)


def cluster_metrics(rows: Iterable[dict], model: ProbitSurface, *,
                    require_both_games: bool = True) -> dict[int, tuple[float, float]]:
    """Return equal-turn log loss and Brier score per seed cluster."""
    grouped: dict[int, dict[int, list[tuple[float, float]]]] = {}
    for row in rows:
        seed = int(row["seed"])
        label = float(row["label"])
        probability = model.probability(float(row["margin"]), int(row["tiles_unseen"]))
        if int(row["tiles_unseen"]) == 0:
            continue
        p = min(1 - 1e-12, max(1e-12, probability))
        log_loss = -(label * np.log(p) + (1 - label) * np.log1p(-p))
        brier = (probability - label) ** 2
        game_index = int(row["game_index"])
        grouped.setdefault(seed, {}).setdefault(game_index, []).append((float(log_loss), float(brier)))
    if not grouped or any(not games or any(not rows for rows in games.values())
                          or (require_both_games and set(games) != {0, 1})
                          for games in grouped.values()):
        raise ValueError("no valid positive-unseen-tile rows to score")
    return {
        seed: tuple(float(np.mean([float(np.mean([v[i] for v in game_rows]))
                                   for game_rows in games.values()])) for i in (0, 1))
        for seed, games in grouped.items()
    }


def paired_cluster_bootstrap(
    candidate: dict[int, tuple[float, float]],
    baseline: dict[int, tuple[float, float]],
    *,
    metric_index: int,
    resamples: int = 10_000,
    seed: int = 743,
) -> dict:
    """Paired percentile interval of candidate-minus-baseline cluster loss."""
    if metric_index not in (0, 1) or resamples < 1:
        raise ValueError("invalid metric index or resample count")
    common = sorted(set(candidate) & set(baseline))
    if len(common) < 2:
        raise ValueError("at least two paired seed clusters are required")
    delta = np.asarray([
        candidate[key][metric_index] - baseline[key][metric_index] for key in common
    ], dtype=float)
    rng = np.random.Generator(np.random.PCG64(seed))
    indices = rng.integers(0, len(delta), size=(resamples, len(delta)))
    draws = delta[indices].mean(axis=1)
    lo, hi = np.quantile(draws, [0.025, 0.975])
    return {"n_clusters": len(common), "mean_delta": float(delta.mean()),
            "ci95": [float(lo), float(hi)]}
