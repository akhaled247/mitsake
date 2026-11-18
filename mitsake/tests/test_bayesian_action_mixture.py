import math

import pytest

from scrabble_engine.bayesian_action_mixture import (
    predict_then_update,
    prequential_log_scores,
    score_prequential_actions,
    softmax_action_log_likelihoods,
    uniform_log_weights,
)


def test_first_prediction_uses_prior_before_current_action_update():
    prior = uniform_log_weights(2)
    score, posterior = predict_then_update(prior, (math.log(0.9), math.log(0.1)))
    assert score == pytest.approx(math.log(0.5))
    assert posterior == pytest.approx((math.log(0.9), math.log(0.1)))


def test_prequential_log_scores_equal_bayesian_marginal_likelihood():
    rows = ((math.log(0.8), math.log(0.2)), (math.log(0.6), math.log(0.4)))
    scores, posterior = prequential_log_scores(rows)
    expected = math.log((0.8 * 0.6 + 0.2 * 0.4) / 2)
    assert sum(scores) == pytest.approx(expected)
    assert sum(math.exp(value) for value in posterior) == pytest.approx(1.0)


def test_per_game_calls_reset_to_uniform_prior():
    row = ((math.log(0.9), math.log(0.1)),)
    first, _ = prequential_log_scores(row)
    second, _ = prequential_log_scores(row)
    assert first == second
    assert first[0] == pytest.approx(math.log(0.5))


def test_end_to_end_prequential_action_score_precedes_update_and_resets():
    gammas = (0.75, 1.0, 1.25, 1.5, 2.0)
    actions = (
        ((30.0, 10.0), (0.0, 3.0), 0),
        ((10.0, 30.0), (3.0, 0.0), 1),
    )
    first_game = score_prequential_actions(actions, gammas)
    second_game = score_prequential_actions(actions[:1], gammas)
    first_likelihoods = softmax_action_log_likelihoods(
        actions[0][0], actions[0][1], gammas, actions[0][2]
    )
    assert first_game[0].mixture_log_probability == pytest.approx(
        math.log(sum(math.exp(value) for value in first_likelihoods) / len(gammas))
    )
    assert first_game[0].mixture_log_probability == pytest.approx(
        second_game[0].mixture_log_probability
    )
    assert first_game[0].posterior_log_weights != uniform_log_weights(len(gammas))
    assert first_game[1].mixture_log_probability != pytest.approx(
        math.log(sum(math.exp(value) for value in softmax_action_log_likelihoods(
            actions[1][0], actions[1][1], gammas, actions[1][2]
        )) / len(gammas))
    )


def test_concentrated_prior_matches_fixed_model_action_probability():
    scores = (20.0, 10.0, 3.0)
    leaves = (1.0, 4.0, -2.0)
    gammas = (0.75, 1.25, 2.0)
    chosen = 1
    likelihoods = softmax_action_log_likelihoods(scores, leaves, gammas, chosen)
    prediction, _ = predict_then_update((math.log(1e-15), 0.0, math.log(1e-15)), likelihoods)
    assert prediction == pytest.approx(likelihoods[1])


def test_softmax_log_likelihoods_use_m640_utility_scale():
    values = softmax_action_log_likelihoods((10.0, 5.0), (2.0, 0.0), (1.25,), 0)
    expected = 10.0 + 1.25 * 2.0
    expected -= max(10.0 + 1.25 * 2.0, 5.0) + 6.0 * math.log(
        math.exp((10.0 + 1.25 * 2.0 - max(10.0 + 1.25 * 2.0, 5.0)) / 6.0)
        + math.exp((5.0 - max(10.0 + 1.25 * 2.0, 5.0)) / 6.0)
    )
    assert values[0] == pytest.approx(expected / 6.0)


def test_model_grid_and_likelihood_shapes_are_checked():
    with pytest.raises(ValueError):
        predict_then_update((0.0,), (0.0, 0.0))
    with pytest.raises(ValueError):
        softmax_action_log_likelihoods((1.0,), (0.0,), (), 0)
