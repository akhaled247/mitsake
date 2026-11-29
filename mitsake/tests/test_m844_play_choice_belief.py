from fractions import Fraction as F

import pytest

from scrabble_engine.m844_play_choice_belief import (
    expected_rack_brier,
    posterior_for_action,
    score_greedy_lapse_likelihood,
    uniform_action_likelihood,
)


def test_score_greedy_lapse_is_normalized_and_supports_all_legal_actions():
    likelihood = score_greedy_lapse_likelihood(
        {"best1": 10, "best2": 10, "lower": 3, "pass": 0}, lapse=F(1, 4)
    )
    assert sum(likelihood.values(), F(0)) == 1
    assert likelihood["best1"] == likelihood["best2"]
    assert likelihood["best1"] > likelihood["lower"] > 0
    assert likelihood["pass"] > 0


def test_exact_rack_posterior_matches_direct_bayes_rule():
    prior = {("A",): F(1, 2), ("B",): F(1, 2)}
    likelihoods = {
        ("A",): {"x": F(3, 4), "y": F(1, 4)},
        ("B",): {"x": F(1, 4), "y": F(3, 4)},
    }
    assert posterior_for_action(prior, likelihoods, "x") == {
        ("A",): F(3, 4), ("B",): F(1, 4)
    }


def test_expected_brier_rewards_action_evidence_under_matching_generator():
    prior = {("A",): F(1, 2), ("B",): F(1, 2)}
    generator = {
        ("A",): {"x": F(3, 4), "y": F(1, 4)},
        ("B",): {"x": F(1, 4), "y": F(3, 4)},
    }
    uniform_model = {
        ("A",): uniform_action_likelihood({"x": 1, "y": 1}),
        ("B",): uniform_action_likelihood({"x": 1, "y": 1}),
    }
    prior_only = {rack: {"x": F(1), "y": F(1)} for rack in prior}
    assert expected_rack_brier(prior, generator, generator) < expected_rack_brier(
        prior, generator, uniform_model
    )
    assert expected_rack_brier(prior, generator, prior_only) == F(1, 2)


def test_invalid_lapse_is_rejected():
    with pytest.raises(ValueError):
        score_greedy_lapse_likelihood({"a": 1}, lapse=F(3, 2))
