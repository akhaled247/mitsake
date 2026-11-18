import math

import pytest

from scrabble_engine.robust_reply_policy import minimax_regret_action


def test_minimax_regret_picks_compromise_over_single_model_best() -> None:
    utilities = {
        "max_score": {"A": 10.0, "B": 8.0, "C": 1.0},
        "max_equity": {"A": 0.0, "B": 8.0, "C": 9.0},
    }
    result = minimax_regret_action(utilities, reference_model="max_score")
    assert result.baseline_action == "A"
    assert result.action == "B"
    assert result.worst_case_regret == {"A": 9.0, "B": 2.0, "C": 9.0}


def test_ties_follow_frozen_equity_order() -> None:
    utilities = {"m1": {"A": 1.0, "B": 1.0}, "m2": {"A": 1.0, "B": 1.0}}
    result = minimax_regret_action(utilities, reference_model="m1", tie_order=("B", "A"))
    assert result.action == "B"
    assert result.baseline_action == "B"


def test_rejects_mismatched_support_unknown_model_and_nonfinite_values() -> None:
    with pytest.raises(ValueError, match="different root action support"):
        minimax_regret_action({"a": {"x": 1}, "b": {"y": 2}}, reference_model="a")
    with pytest.raises(ValueError, match="unknown reference model"):
        minimax_regret_action({"a": {"x": 1}}, reference_model="missing")
    with pytest.raises(ValueError, match="non-finite"):
        minimax_regret_action({"a": {"x": math.nan}}, reference_model="a")
