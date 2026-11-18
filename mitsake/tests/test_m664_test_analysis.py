from __future__ import annotations

import numpy as np
import pytest

from scripts.m664_test_analysis import _calibration, paired_game_bootstrap


def test_paired_game_bootstrap_uses_baseline_minus_treatment_and_is_reproducible():
    baseline = np.array([2.0, 2.0, 2.0, 2.0])
    treatment = np.array([1.0, 1.0, 1.0, 1.0])
    first = paired_game_bootstrap(baseline, treatment, replicates=100, seed=6645001)
    second = paired_game_bootstrap(baseline, treatment, replicates=100, seed=6645001)
    assert first == second
    assert first["mean_baseline_minus_treatment"] == 1.0
    assert first["ci95_low"] == first["ci95_high"] == 1.0


@pytest.mark.parametrize("baseline,treatment", [([1], [0]), ([1, np.nan], [0, 0]), ([1, 2], [0])])
def test_paired_game_bootstrap_rejects_invalid_inputs(baseline, treatment):
    with pytest.raises(ValueError):
        paired_game_bootstrap(np.asarray(baseline), np.asarray(treatment), replicates=10)


def test_calibration_bins_use_frozen_phase_and_margin_edges():
    data = {
        "outcome": np.array([0, 1, 2], dtype=np.uint8),
        "baseline": np.array([
            [-0.2, 0.09, 0.0, 0.0],
            [0.0, 0.10, 0.0, 0.0],
            [0.2, 0.21, 0.0, 0.0],
        ], dtype=np.float32),
        "game_id": np.array([b"a", b"b", b"c"], dtype="S1"),
    }
    result = _calibration(data, np.eye(3, dtype=np.float64))
    assert set(result["phase"]) == {"bag_0_9", "bag_10_20", "bag_21_100"}
    assert set(result["score_margin"]) == {"margin_le_minus100", "margin_between", "margin_ge_plus100"}
