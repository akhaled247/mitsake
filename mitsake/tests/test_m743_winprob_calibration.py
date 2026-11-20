from __future__ import annotations

import numpy as np
import pytest
from scipy.special import ndtr

from scrabble_engine.winprob_calibration import (
    CURRENT_SURFACE,
    ProbitSurface,
    cluster_metrics,
    fit_surface,
    paired_cluster_bootstrap,
)


def make_training_rows(seed_count: int = 18):
    rng = np.random.Generator(np.random.PCG64(7430))
    rows = []
    for seed in range(seed_count):
        for game_index in (0, 1):
            for turn in range(24):
                margin = float(rng.integers(-120, 121))
                tiles = int(rng.integers(1, 74))
                probability = float(ndtr((margin + 4) / (20 + 6 * np.sqrt(tiles))))
                label = float(rng.random() < probability)
                rows.append({"seed": seed, "game_index": game_index,
                             "margin": margin, "tiles_unseen": tiles, "label": label})
    return rows


def test_m743_surface_matches_current_probit_and_terminal_boundary():
    for margin, tiles in ((-60, 1), (-5, 12), (0, 40), (100, 73)):
        assert CURRENT_SURFACE.probability(margin, tiles) == pytest.approx(
            float(ndtr((margin - 8) / (18 + 8 * np.sqrt(tiles)))), abs=1e-14)
    assert ProbitSurface(8, 18, 8).probability(2, 0) == 1.0
    assert ProbitSurface(8, 18, 8).probability(-2, 0) == 0.0
    assert ProbitSurface(8, 18, 8).probability(0, 0) == 0.5


def test_m743_surface_is_finite_and_monotone_in_margin():
    model = ProbitSurface(tau=4.0, alpha=22.0, beta=5.0)
    probabilities = [model.probability(margin, 30) for margin in (-100, -20, 0, 40, 120)]
    assert all(0.0 < probability < 1.0 for probability in probabilities)
    assert probabilities == sorted(probabilities)
    assert model.probability(-100, 70) < 0.5 < model.probability(100, 70)


def test_m743_fit_returns_parameters_inside_preregistered_bounds():
    model = fit_surface(make_training_rows())
    assert -30 <= model.tau <= 30
    assert 5 <= model.alpha <= 60
    assert 0 <= model.beta <= 30
    assert 0 <= model.probability(0, 30) <= 1


def test_m743_cluster_metrics_and_bootstrap_are_paired_by_seed():
    rows = []
    for seed, shift in ((11, 0), (12, 12), (13, -15), (14, 7)):
        for game_index in (0, 1):
            for margin in (-50, 0, 40):
                rows.append({"seed": seed, "game_index": game_index,
                             "margin": margin + shift, "tiles_unseen": 20,
                             "label": float(margin + shift > 0)})
    candidate = cluster_metrics(rows, ProbitSurface(0, 20, 5))
    baseline = cluster_metrics(rows, CURRENT_SURFACE)
    result = paired_cluster_bootstrap(candidate, baseline, metric_index=0,
                                      resamples=500, seed=743)
    repeat = paired_cluster_bootstrap(candidate, baseline, metric_index=0,
                                      resamples=500, seed=743)
    assert result == repeat
    assert result["n_clusters"] == 4
    assert result["ci95"][0] <= result["mean_delta"] <= result["ci95"][1]


def test_m743_rejects_zero_tile_training_rows_and_missing_seat_swap():
    invalid = make_training_rows(3)
    invalid[0]["tiles_unseen"] = 0
    with pytest.raises(ValueError, match="positive tiles"):
        fit_surface(invalid)
    missing_game = [row for row in make_training_rows(3) if row["game_index"] == 0]
    with pytest.raises(ValueError, match="both seat-swap games"):
        fit_surface(missing_game)
