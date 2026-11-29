"""Focused synthetic tests for the M857 isolated tail-utility primitive."""

import math

import pytest

from scrabble_engine.m857_tail_utility import select_action, tail_cvar


def _threshold_oracle(values, tau, tail):
    """Independent finite-distribution CVaR via threshold optimization."""
    values = tuple(float(value) for value in values)
    if tail == "upper":
        return -_threshold_oracle(tuple(-value for value in values), tau, "lower")
    # The lower-tail Rockafellar-Uryasev objective is concave and reaches its
    # finite-distribution maximum at an observed outcome value.
    return max(
        threshold
        - sum(max(threshold - value, 0.0) for value in values) / (tau * len(values))
        for threshold in set(values)
    )


@pytest.mark.parametrize("tail", ["lower", "upper"])
@pytest.mark.parametrize(
    "values,tau",
    [
        ([18, 20, 20, 20], 0.25),
        ([-10, 30, 30, 30], 0.25),
        ([-8, -2, 1, 4, 10], 0.30),
        ([0, 0, 4, 8], 0.25),
        ([2, 2, 2, 2], 1.0),
    ],
)
def test_matches_independent_threshold_oracle(values, tau, tail):
    assert tail_cvar(values, tau, tail=tail) == pytest.approx(
        _threshold_oracle(values, tau, tail), abs=1e-12
    )


def test_registered_lead_fixture_protects_lower_tail():
    actions = {
        "safe": [18, 20, 20, 20],
        "volatile": [-10, 30, 30, 30],
    }
    assert sum(actions["volatile"]) / 4 > sum(actions["safe"]) / 4
    assert select_action(actions, 30) == ("safe", 18.0)


def test_registered_trailing_fixture_selects_comeback_upper_tail():
    actions = {
        "conservative": [-40, -38, -38, -38],
        "comeback": [-60, -20, -20, 120],
    }
    assert select_action(actions, -30) == ("comeback", 120.0)


def test_common_translation_preserves_ranking_and_shifts_utility():
    original = {"safe": [18, 20, 20, 20], "volatile": [-10, 30, 30, 30]}
    shifted = {name: [value + 7 for value in values] for name, values in original.items()}
    assert select_action(original, 30) == ("safe", 18.0)
    assert select_action(shifted, 30) == ("safe", 25.0)


def test_duplicate_outcomes_and_ties_keep_stable_first_action():
    actions = {"A": [0, 0, 4, 8], "B": [0, 4, 4, 4]}
    assert sum(actions["A"]) == sum(actions["B"])
    assert tail_cvar(actions["A"], 0.25, tail="lower") == 0
    assert tail_cvar(actions["B"], 0.25, tail="lower") == 0
    assert select_action(actions, 0) == ("A", 0.0)


@pytest.mark.parametrize(
    "outcomes,tau,tail",
    [([], 0.25, "lower"), ([1], 0, "lower"), ([1], 1.1, "lower"), ([math.nan], 0.25, "lower"), ([1], 0.25, "sideways")],
)
def test_rejects_invalid_inputs(outcomes, tau, tail):
    with pytest.raises(ValueError):
        tail_cvar(outcomes, tau, tail=tail)


def test_rejects_nonfinite_score_margin():
    with pytest.raises(ValueError):
        select_action({"action": [0, 1]}, math.inf)
