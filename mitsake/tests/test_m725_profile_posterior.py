import math

import pytest

from scrabble_engine.m725_profile_posterior import (
    action_log_probability,
    prequential_profile_logps,
    score_game_rows,
)


def test_online_posterior_uses_only_prior_actions_and_resets_for_each_call():
    rows = [[math.log(0.9), math.log(0.1)],
            [math.log(0.9), math.log(0.1)],
            [math.log(0.9), math.log(0.1)]]
    result = prequential_profile_logps(rows)
    assert result["fixed_mixture_logps"][0] == pytest.approx(math.log(0.5))
    assert result["prequential_logps"][0] == pytest.approx(math.log(0.5))
    assert result["prequential_logps"][1] > result["prequential_logps"][0]
    assert result["posterior_after_action"][0] == pytest.approx([0.9, 0.1])
    assert prequential_profile_logps(rows)["prequential_logps"] == result["prequential_logps"]


def test_adaptive_mixture_can_falsely_prefer_a_profile_and_penalize_switches():
    rows = [[math.log(0.98), math.log(0.02)]] * 5 + [[math.log(0.02), math.log(0.98)]]
    result = prequential_profile_logps(rows)
    assert result["prequential_logps"][-1] < result["fixed_mixture_logps"][-1]


@pytest.mark.parametrize("rows,prior", [
    ([], None),
    ([[0.0], [0.0, 1.0]], None),
    ([[float("nan"), 0.0]], None),
    ([[0.0, 0.0]], [0.2, 0.2]),
    ([[0.0, 0.0]], [0.0, 1.0]),
])
def test_invalid_profile_likelihoods_and_priors_are_rejected(rows, prior):
    with pytest.raises(ValueError):
        prequential_profile_logps(rows, prior)


def test_game_scoring_filters_to_amended_turn_and_bag_support():
    rows = [
        {"turn_index": 3, "phase": "high_bag", "equities": [1.0, 0.0], "chosen": 0},
        {"turn_index": 4, "phase": "low_bag", "equities": [1.0, 0.0], "chosen": 0},
        {"turn_index": 5, "phase": "high_bag", "equities": [1.0, 0.0], "chosen": 0},
        {"turn_index": 41, "phase": "high_bag", "equities": [1.0, 0.0], "chosen": 1},
    ]
    result = score_game_rows(rows, [[2, 2], [6, 6]])
    assert result["turn_indices"] == [5, 41]
    assert result["action_count"] == 2
    assert len(result["fixed_mixture_logps"]) == len(result["prequential_logps"]) == 2


def test_action_log_probability_is_normalized_and_validates_inputs():
    assert math.exp(action_log_probability([0.0, 0.0], 0, 2.0)) == pytest.approx(0.5)
    with pytest.raises(ValueError):
        action_log_probability([], 0, 2.0)
