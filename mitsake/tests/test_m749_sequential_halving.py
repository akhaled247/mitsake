from __future__ import annotations

import numpy as np

from scrabble_engine.m749_sequential_halving import (
    ACTION_COUNT,
    EVALUATION_BUDGET,
    WORLD_COUNT,
    make_case,
    sequential_halving,
    uniform_select,
)


def test_sequential_halving_uses_registered_budget_and_elimination_schedule():
    rewards = np.broadcast_to(np.arange(ACTION_COUNT, dtype=float), (WORLD_COUNT, ACTION_COUNT))

    choice, trace = sequential_halving(rewards)

    assert choice == ACTION_COUNT - 1
    assert trace["evaluations"] == EVALUATION_BUDGET == 192
    assert [len(stage["active_actions"]) for stage in trace["stages"]] == [12, 6, 3, 2]
    assert [stage["new_world_count"] for stage in trace["stages"]] == [4, 8, 16, 24]
    indices = [world for stage in trace["stages"] for world in stage["new_world_indices"]]
    assert len(indices) == len(set(indices)) == WORLD_COUNT
    assert sum(stage["stage_evaluations"] for stage in trace["stages"]) == EVALUATION_BUDGET


def test_uniform_control_spends_same_budget():
    rewards = np.broadcast_to(np.arange(ACTION_COUNT, dtype=float), (WORLD_COUNT, ACTION_COUNT))

    choice, trace = uniform_select(rewards)

    assert choice == ACTION_COUNT - 1
    assert trace["evaluations"] == EVALUATION_BUDGET


def test_registered_synthetic_cases_are_deterministic_and_stratified():
    for index, expected_stratum in ((0, "correlated_gaussian"),
                                    (80, "heteroscedastic_gaussian"),
                                    (160, "rare_catastrophe")):
        first = make_case(index)
        second = make_case(index)
        assert first.stratum == expected_stratum
        assert first.rewards.shape == (WORLD_COUNT, ACTION_COUNT)
        assert np.array_equal(first.rewards, second.rewards)
        assert np.array_equal(first.true_means, second.true_means)
        assert np.isfinite(first.rewards).all()
        assert np.all(first.true_means[0] > first.true_means[1:])
