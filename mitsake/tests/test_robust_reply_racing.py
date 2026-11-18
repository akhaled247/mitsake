import pytest

from scrabble_engine.robust_reply_racing import (
    regret_bound_racing,
    regret_bound_racing_from_evaluator,
)


def test_racing_preserves_clear_robust_winner_and_exact_budget():
    worlds = 32
    utilities = [
        [[1.0] * worlds, [1.0] * worlds],
        [
            [0.95 + (0.4 if i % 2 else -0.4) for i in range(worlds)],
            [0.95 + (0.4 if i % 2 else -0.4) for i in range(worlds)],
        ],
        [[-5.0] * worlds, [-5.0] * worlds],
    ]
    result = regret_bound_racing(utilities, evaluator_calls=2 * 24, pilot_worlds=4)
    replay = regret_bound_racing(utilities, evaluator_calls=2 * 24, pilot_worlds=4)
    assert result.selected_action == 0
    assert result.evaluator_calls == 2 * 24
    assert sum(result.allocation_by_action) == 24
    assert result.allocation_by_action[1] > 4
    assert result.allocation_by_action[2] == 4
    assert replay == result


def test_racing_full_registered_budget_counts_exactly_1152_calls():
    worlds = 384
    utilities = [
        [[float(12 - action)] * worlds for _ in range(3)]
        for action in range(12)
    ]
    result = regret_bound_racing(utilities, evaluator_calls=1152, pilot_worlds=8)
    assert result.selected_action == 0
    assert result.evaluator_calls == 1152
    assert sum(result.allocation_by_action) == 384
    assert len(result.allocation_by_action) == 12


def test_lazy_racing_evaluates_only_allocated_action_world_blocks():
    calls = []

    def evaluate(action, world):
        calls.append((action, world))
        return (float(2 - action), float(2 - action))

    result = regret_bound_racing_from_evaluator(
        action_count=3,
        model_count=2,
        world_count=16,
        evaluator_calls=24,
        evaluate_block=evaluate,
        pilot_worlds=2,
    )
    assert len(calls) == 12
    assert len(set(calls)) == 12
    assert result.evaluator_calls == 24
    assert sum(result.allocation_by_action) == 12


def test_racing_lazy_full_budget_uses_exact_registered_cost():
    evaluated_blocks = []

    def evaluate(action, world):
        evaluated_blocks.append((action, world))
        return tuple(float(12 - action) for _ in range(3))

    result = regret_bound_racing_from_evaluator(
        action_count=12,
        model_count=3,
        world_count=384,
        evaluator_calls=1152,
        evaluate_block=evaluate,
        pilot_worlds=8,
    )
    assert result.selected_action == 0
    assert result.evaluator_calls == 1152
    assert sum(result.allocation_by_action) == 384
    assert len(evaluated_blocks) == 384
    assert len(set(evaluated_blocks)) == 384


def test_racing_stable_zero_variance_tie_and_saturates_exactly():
    utilities = [[[2.0] * 16] for _ in range(3)]
    result = regret_bound_racing(utilities, evaluator_calls=16, pilot_worlds=2)
    assert result.selected_action == 0
    assert result.allocation_by_action == (12, 2, 2)
    assert result.evaluator_calls == 16


@pytest.mark.parametrize(
    "utilities,kwargs",
    [([], {"evaluator_calls": 8}), ([[[1.0]]], {"evaluator_calls": 1})],
)
def test_racing_rejects_incomplete_action_support(utilities, kwargs):
    with pytest.raises(ValueError):
        regret_bound_racing(utilities, **kwargs)


def test_racing_rejects_budget_that_cannot_fund_pilot():
    utilities = [[[0.0] * 8], [[1.0] * 8]]
    with pytest.raises(ValueError, match="full-action pilot"):
        regret_bound_racing(utilities, evaluator_calls=4, pilot_worlds=4)
