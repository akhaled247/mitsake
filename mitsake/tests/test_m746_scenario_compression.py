from __future__ import annotations

import numpy as np
import pytest

from scrabble_engine.m746_scenario_compression import (
    cost_space_medoids,
    estimate_from_medoids,
    select_action,
)


def test_m746_all_world_medoids_recover_exact_mean():
    proxy = np.asarray([[0.0, 1.0], [1.0, 0.0], [2.0, -1.0], [-1.0, 2.0]])
    exact = np.asarray([[3.0, 4.0], [5.0, -2.0], [1.0, 8.0], [-3.0, 6.0]])
    result = estimate_from_medoids(proxy, exact, k=4)
    assert set(result.medoids) == {0, 1, 2, 3}
    assert result.estimated_action_values == pytest.approx(exact.mean(axis=0))
    assert sum(result.weights) == pytest.approx(1.0, abs=1e-12)


def test_m746_medoid_selection_is_deterministic_and_covers_all_worlds():
    proxy = np.asarray([[0.0, 0.0], [0.0, 0.0], [1.0, 1.0], [8.0, 8.0], [9.0, 9.0]])
    first = cost_space_medoids(proxy, k=3)
    second = cost_space_medoids(proxy, k=3)
    assert np.array_equal(first[0], second[0])
    assert np.array_equal(first[1], second[1])
    assert first[0][0] == 0
    assert set(first[1].tolist()) <= set(range(3))
    assert sum(first[2]) == pytest.approx(1.0, abs=1e-12)


@pytest.mark.parametrize("bad", [np.empty((0, 2)), np.asarray([[np.nan, 1.0]])])
def test_m746_rejects_invalid_proxy_values(bad):
    with pytest.raises(ValueError):
        cost_space_medoids(bad, k=1)


def test_m746_action_ties_choose_lowest_index():
    assert select_action([1.0, 2.0, 2.0]) == 1
