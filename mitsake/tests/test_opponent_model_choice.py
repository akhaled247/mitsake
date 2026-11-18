from fractions import Fraction

import pytest

from scrabble_engine.opponent_model_choice import (
    score_root_actions,
    score_root_actions_tv_robust,
)


def test_fixed_prior_and_worst_case_match_hand_calculated_disagreement_fixture():
    table = ((10, 0), (4, 4))

    predictive_action, predictive_scores = score_root_actions(
        table, model_weights=(1, 1), criterion="posterior_predictive"
    )
    worst_action, worst_scores = score_root_actions(
        table, model_weights=(1, 1), criterion="worst_case"
    )

    assert predictive_scores == (Fraction(5), Fraction(4))
    assert worst_scores == (0.0, 4.0)
    assert predictive_action == 0
    assert worst_action == 1


def test_both_criteria_match_on_control_fixture():
    table = ((8, 6), (5, 5))

    predictive_action, _ = score_root_actions(
        table, model_weights=(1, 1), criterion="posterior_predictive"
    )
    worst_action, _ = score_root_actions(
        table, model_weights=(1, 1), criterion="worst_case"
    )

    assert predictive_action == worst_action == 0


@pytest.mark.parametrize(
    "table,weights,criterion",
    [
        (((1, 2),), (0, 0), "posterior_predictive"),
        (((1, 2), (3,)), (1, 1), "worst_case"),
        (((float("nan"), 1),), (1, 1), "posterior_predictive"),
        (((1, 2),), (1, -1), "worst_case"),
        (((1, 2),), (1, 1), "unknown"),
    ],
)
def test_invalid_tables_or_weights_are_rejected(table, weights, criterion):
    with pytest.raises(ValueError):
        score_root_actions(table, model_weights=weights, criterion=criterion)


def test_zero_prior_models_are_excluded_from_worst_case_support():
    action, scores = score_root_actions(
        ((100, 0), (5, 6)),
        model_weights=(1, 0),
        criterion="worst_case",
    )
    assert action == 0
    assert scores == (100.0, 5.0)


def test_tv_robust_endpoints_match_nominal_and_supported_worst_case():
    table = ((10, 0, -100), (4, 4, 100))
    weights = (1, 1, 0)

    nominal_action, nominal_scores = score_root_actions(
        table, model_weights=weights, criterion="posterior_predictive"
    )
    robust_zero_action, robust_zero_scores = score_root_actions_tv_robust(
        table, model_weights=weights, delta=0.0
    )
    robust_full_action, robust_full_scores = score_root_actions_tv_robust(
        table, model_weights=weights, delta=1.0
    )
    worst_action, worst_scores = score_root_actions(
        table, model_weights=weights, criterion="worst_case"
    )

    assert robust_zero_action == nominal_action == 0
    assert robust_zero_scores == pytest.approx(nominal_scores)
    assert robust_full_action == worst_action == 1
    assert robust_full_scores == pytest.approx(worst_scores)


def test_tv_robust_interpolates_on_m651_disagreement_fixture():
    table = ((10, 0), (4, 4))

    action, scores = score_root_actions_tv_robust(
        table, model_weights=(1, 1), delta=0.10
    )

    assert scores == pytest.approx((4.0, 4.0))
    assert action == 0  # Stable first-action tie break at the frozen radius.
    assert score_root_actions_tv_robust(
        table, model_weights=(1, 1), delta=0.11
    )[0] == 1


def test_tv_robust_values_are_monotone_and_bounded_by_worst_case():
    table = ((8, -1, 4), (5, 2, 3))
    weights = (2, 3, 5)
    values = [
        score_root_actions_tv_robust(table, model_weights=weights, delta=delta)[1]
        for delta in (0.0, 0.1, 0.5, 1.0)
    ]

    for row in range(len(table)):
        assert values[0][row] >= values[1][row] >= values[2][row] >= values[3][row]
        assert values[3][row] == pytest.approx(min(table[row]))


@pytest.mark.parametrize("delta", [-0.01, 1.01, float("nan"), float("inf")])
def test_tv_robust_rejects_invalid_radius(delta):
    with pytest.raises(ValueError):
        score_root_actions_tv_robust(
            ((1, 2),), model_weights=(1, 1), delta=delta
        )
