import math

import pytest

from scrabble_engine.m873_active_context import (
    expected_style_log_loss,
    mutual_information_style_action,
    posterior_style_after_action,
    rank_contexts,
)


PRIORS_STYLE = (0.5, 0.5)
PRIORS_RACK = (0.5, 0.5)
INFORMATIVE = (
    ((0.9, 0.1), (0.7, 0.3)),
    ((0.1, 0.9), (0.3, 0.7)),
)
NULL = (
    ((0.8, 0.2), (0.2, 0.8)),
    ((0.8, 0.2), (0.2, 0.8)),
)


def _independent_mi(style_prior, rack_prior, likelihoods):
    joint = {}
    style_mass = {s: style_prior[s] for s in range(len(style_prior))}
    action_mass = {}
    for s, ps in enumerate(style_prior):
        for r, pr in enumerate(rack_prior):
            for a, pa in enumerate(likelihoods[s][r]):
                joint[s, a] = joint.get((s, a), 0.0) + ps * pr * pa
                action_mass[a] = action_mass.get(a, 0.0) + ps * pr * pa
    total = 0.0
    for (s, a), mass in joint.items():
        if mass:
            total += mass * math.log(mass / (style_mass[s] * action_mass[a]))
    return total


def _independent_posterior(style_prior, rack_prior, likelihoods, action):
    mass = [
        style_prior[s]
        * sum(rack_prior[r] * likelihoods[s][r][action] for r in range(len(rack_prior)))
        for s in range(len(style_prior))
    ]
    norm = sum(mass)
    return tuple(value / norm for value in mass)


def _independent_expected_log_loss(style_prior, rack_prior, generator, inference):
    total = 0.0
    for style, ps in enumerate(style_prior):
        for rack, pr in enumerate(rack_prior):
            for action, pa in enumerate(generator[style][rack]):
                if ps * pr * pa:
                    posterior = _independent_posterior(
                        style_prior, rack_prior, inference, action
                    )
                    total -= ps * pr * pa * math.log(posterior[style])
    return total


def test_information_matches_independent_joint_mass_oracle():
    actual = mutual_information_style_action(PRIORS_STYLE, PRIORS_RACK, INFORMATIVE)
    expected = _independent_mi(PRIORS_STYLE, PRIORS_RACK, INFORMATIVE)
    assert actual == pytest.approx(expected, abs=1e-12)
    assert actual > 0.0


def test_null_context_has_zero_style_information_after_rack_marginalization():
    assert mutual_information_style_action(PRIORS_STYLE, PRIORS_RACK, NULL) == pytest.approx(
        0.0, abs=1e-12
    )


def test_style_action_differences_confounded_by_hidden_rack_are_not_information():
    confounded = (
        ((1.0, 0.0), (0.0, 1.0)),
        ((0.0, 1.0), (1.0, 0.0)),
    )
    assert mutual_information_style_action(
        PRIORS_STYLE, PRIORS_RACK, confounded
    ) == pytest.approx(0.0, abs=1e-12)
    assert posterior_style_after_action(
        PRIORS_STYLE, PRIORS_RACK, confounded, 0
    ) == pytest.approx(PRIORS_STYLE, abs=1e-12)


def test_posterior_marginalizes_hidden_rack_and_matches_oracle():
    for action in (0, 1):
        assert posterior_style_after_action(
            PRIORS_STYLE, PRIORS_RACK, INFORMATIVE, action
        ) == pytest.approx(
            _independent_posterior(PRIORS_STYLE, PRIORS_RACK, INFORMATIVE, action),
            abs=1e-12,
        )


def test_expected_log_loss_reduction_equals_mutual_information():
    prior_entropy = -sum(p * math.log(p) for p in PRIORS_STYLE if p)
    information = mutual_information_style_action(PRIORS_STYLE, PRIORS_RACK, INFORMATIVE)
    loss = expected_style_log_loss(
        PRIORS_STYLE, PRIORS_RACK, INFORMATIVE, INFORMATIVE
    )
    assert loss == pytest.approx(
        _independent_expected_log_loss(
            PRIORS_STYLE, PRIORS_RACK, INFORMATIVE, INFORMATIVE
        ),
        abs=1e-12,
    )
    assert prior_entropy - loss == pytest.approx(information, abs=1e-12)


def test_context_ranking_prefers_informative_context_and_breaks_ties_by_id():
    contexts = {
        "z-null": (PRIORS_STYLE, PRIORS_RACK, NULL),
        "b-informative": (PRIORS_STYLE, PRIORS_RACK, INFORMATIVE),
        "a-null": (PRIORS_STYLE, PRIORS_RACK, NULL),
    }
    ranked = rank_contexts(contexts)
    assert ranked[0][0] == "b-informative"
    assert ranked[1:] == (("a-null", 0.0), ("z-null", 0.0))


@pytest.mark.parametrize(
    "styles,racks,likelihoods",
    [
        ((0.4, 0.4), (1.0,), (((1.0,),), ((1.0,),))),
        ((1.0,), (0.5, 0.5), (((1.0,),),)),
        ((1.0,), (1.0,), (((math.nan,),),)),
        ((1.0,), (1.0,), (((0.4, 0.4),),)),
        ((0.5, 0.5), (1.0,), (((1.0,),),)),
    ],
)
def test_invalid_probability_models_reject(styles, racks, likelihoods):
    with pytest.raises(ValueError):
        mutual_information_style_action(styles, racks, likelihoods)


def test_zero_evidence_action_rejects():
    with pytest.raises(ValueError, match="zero model probability"):
        posterior_style_after_action((1.0,), (1.0,), (((1.0, 0.0),),), 1)
