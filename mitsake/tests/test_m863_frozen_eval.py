import math

from scrabble_engine.m863_frozen_eval import exact_values, run_stream, work_counts


def test_oracle_and_deterministic_stream():
    assert exact_values() == (0.60, 0.58)
    assert run_stream(8639001) == run_stream(8639001)


def test_independent_evaluation_indices_and_equal_work():
    result = run_stream(8639002)
    for arm in result.treatment:
        assert set(arm.selection_indices).isdisjoint(arm.evaluation_indices)
        assert len(arm.selection_indices) == 20
        assert len(arm.evaluation_indices) == 60
        assert math.isclose(arm.exact_value, ((0.60, 0.55, 0.50), (0.58, 0.57, 0.56))[arm.root][arm.policy])
    assert work_counts(result) == {"control_per_root": 240, "treatment_per_root": [120, 120]}


def test_control_work_counts_every_policy_sample_not_selected_arm_only():
    result = run_stream(8639002)
    selected_arm_indices = sum(len(arm.evaluation_indices) for arm in result.control)
    policies = 3
    roots = 2
    samples_per_policy = 40
    assert selected_arm_indices == 80
    assert result.control_evaluator_calls == samples_per_policy * policies * roots
    assert work_counts(result)["control_per_root"] == 240
    assert work_counts(result)["treatment_per_root"] == [20 * policies + 60, 20 * policies + 60]
    assert work_counts(result)["control_per_root"] != selected_arm_indices


def test_zero_noise_matches_exact_policy_value():
    result = run_stream(8639003, sigma=0.0)
    assert result.control_error == 0.0
    assert result.treatment_error == 0.0
    assert result.control_regret == 0.0
    assert result.treatment_regret == 0.0
