from __future__ import annotations

import math
import random

import pytest

from scrabble_engine.opponent_belief import (
    _ConditionalHypergeomSampler,
    _conditional_hypergeom_draw,
    _multivariate_hypergeom_likelihood,
)
from scrabble_engine.style_belief import update_style_log_posterior


def test_style_posterior_and_evidence_match_brute_force_sequence():
    prior = (math.log(0.6), math.log(0.4))
    observations = ((math.log(0.7), math.log(0.2)), (math.log(0.1), math.log(0.8)))
    posterior = prior
    accumulated_log_evidence = 0.0
    for likelihoods in observations:
        posterior, log_evidence = update_style_log_posterior(posterior, likelihoods)
        accumulated_log_evidence += log_evidence

    brute_joint = [
        math.exp(prior[g] + sum(row[g] for row in observations))
        for g in range(2)
    ]
    total = sum(brute_joint)
    assert [math.exp(value) for value in posterior] == pytest.approx(
        [value / total for value in brute_joint], abs=1e-12
    )
    assert math.exp(accumulated_log_evidence) == pytest.approx(total, abs=1e-12)


def test_zero_support_style_is_removed_without_nan():
    posterior, evidence = update_style_log_posterior(
        (math.log(0.5), math.log(0.5)), (math.log(0.25), -math.inf)
    )
    assert posterior[0] == pytest.approx(0.0, abs=1e-12)
    assert posterior[1] == -math.inf
    assert math.exp(evidence) == pytest.approx(0.125)


def test_all_styles_zero_support_is_explicit_failure():
    with pytest.raises(ValueError, match="zero likelihood"):
        update_style_log_posterior((0.0, 0.0), (-math.inf, -math.inf))


def test_very_small_action_probabilities_remain_normalized_in_log_space():
    posterior, evidence = update_style_log_posterior(
        (math.log(0.5), math.log(0.5)), (-1000.0, -1001.0)
    )
    assert sum(math.exp(value) for value in posterior) == pytest.approx(1.0, abs=1e-12)
    assert math.exp(posterior[0]) == pytest.approx(1.0 / (1.0 + math.exp(-1.0)), abs=1e-12)
    assert math.isfinite(evidence)


def test_tiny_bag_without_replacement_transition_has_exact_mass():
    from collections import Counter

    pool = Counter({"A": 2, "B": 1})
    physical_draws = (Counter({"A": 2}), Counter({"A": 1, "B": 1}))
    masses = [
        _multivariate_hypergeom_likelihood(pool, draw)
        for draw in physical_draws
    ]
    for draw in physical_draws:
        residual = pool - draw
        assert draw + residual == pool
    assert sum(masses) == pytest.approx(1.0, abs=1e-12)
    _, require_b = _conditional_hypergeom_draw(
        pool, Counter({"B": 1}), 2, None
    )
    assert require_b == pytest.approx(2.0 / 3.0, abs=1e-12)
    _, require_b_then_own_a = _conditional_hypergeom_draw(
        pool, Counter({"B": 1}), 2, None, followup_draw=Counter({"A": 1})
    )
    assert require_b_then_own_a == pytest.approx(2.0 / 3.0, abs=1e-12)


def test_reusable_conditioned_sampler_matches_exact_event_mass_and_support():
    from collections import Counter

    cases = (
        (Counter({"A": 2, "B": 1}), Counter({"B": 1}), 2, Counter({"A": 1})),
        (Counter({"A": 2, "B": 2, "C": 1}), Counter({"A": 1}), 2, Counter({"C": 1})),
    )
    for pool, required, draw_count, followup in cases:
        sampler = _ConditionalHypergeomSampler(pool, required, draw_count, followup)
        _, reference = _conditional_hypergeom_draw(
            pool, required, draw_count, None, followup_draw=followup
        )
        assert sampler.probability == pytest.approx(reference, abs=1e-12)
        for seed in range(8):
            sample, probability = sampler.sample(random.Random(seed))
            assert probability == pytest.approx(reference, abs=1e-12)
            assert sample is not None
            assert sample >= required
            residual = pool - sample
            assert residual >= followup
            assert sample + residual == pool
