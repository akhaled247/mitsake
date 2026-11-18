from __future__ import annotations

import numpy as np
import pytest

from scrabble_engine.m691_voc import (
    MAX_SCENARIOS, MIN_SCENARIOS, estimate_voc, paired_scenario_voc,
)


def test_voc_estimate_is_nonnegative_and_finite_for_paired_fixture():
    rng = np.random.default_rng(69101)
    common = rng.normal(size=24)
    noise = rng.normal(size=(24, 4))
    rows = np.column_stack((common, common + noise[:, 1],
                            common + noise[:, 2], common + noise[:, 3]))
    estimate = estimate_voc(rows[:MIN_SCENARIOS], np.random.default_rng(77))
    assert np.isfinite(estimate)
    assert estimate >= 0


def test_policy_requests_complete_paired_vectors_and_stops_no_earlier_than_eight():
    calls = []

    def sample(index: int):
        calls.append(index)
        return (12.0 + index % 2, 0.0, -2.0, -4.0)

    result = paired_scenario_voc(sample, seed=69102, max_scenarios=32)
    assert calls == list(range(result.scenario_count))
    assert MIN_SCENARIOS <= result.scenario_count <= 32
    assert result.selected_arm == 0
    assert result.stop_voc is not None


def test_zero_threshold_runs_to_fixed_cap_when_voc_positive():
    def sample(index: int):
        sign = 1.0 if index % 2 else -1.0
        return (sign, -sign, sign * 0.5, -sign * 0.5)

    result = paired_scenario_voc(sample, seed=69103, max_scenarios=16, stop_voc=0.0)
    assert result.scenario_count == 16
    assert len(result.trace) == 16 - MIN_SCENARIOS + 1


@pytest.mark.parametrize("values", [
    (1.0, 2.0, 3.0),
    (1.0, float("nan"), 2.0, 3.0),
])
def test_policy_rejects_invalid_paired_reward_vectors(values):
    with pytest.raises(ValueError):
        paired_scenario_voc(lambda _: values, seed=69104, max_scenarios=8)


def test_policy_rejects_budgets_outside_preregistered_range():
    with pytest.raises(ValueError):
        paired_scenario_voc(lambda _: (0.0,) * 4, seed=69105, max_scenarios=7)
    with pytest.raises(ValueError):
        paired_scenario_voc(lambda _: (0.0,) * 4, seed=69105, max_scenarios=129)
