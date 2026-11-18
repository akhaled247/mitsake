from __future__ import annotations

import math
import random

import pytest

from scrabble_engine.m708_adaptive_mixture import adaptive_mixture_posterior


def _posterior(prior, components, values):
    unnormalized = [
        prior[i] * math.fsum(weight * values[temperature][i]
                             for temperature, weight in components)
        for i in range(len(prior))
    ]
    total = math.fsum(unnormalized)
    return [value / total for value in unnormalized]


def _tv(left, right):
    return 0.5 * math.fsum(abs(a - b) for a, b in zip(left, right))


def test_m708_bound_covers_exact_tv_for_random_finite_mixtures():
    rng = random.Random(7080001)
    for _ in range(500):
        prior_raw = [rng.random() for _ in range(1 + rng.randrange(20))]
        prior_total = math.fsum(prior_raw)
        prior = [value / prior_total for value in prior_raw]
        weights_raw = [rng.random() for _ in range(1 + rng.randrange(5))]
        weight_total = math.fsum(weights_raw)
        temperatures = [float(t) for t in range(2, 2 + len(weights_raw))]
        components = list(zip(temperatures, [x / weight_total for x in weights_raw]))
        values = {
            temperature: [rng.random() for _ in prior]
            for temperature in temperatures
        }
        result = adaptive_mixture_posterior(
            prior,
            components,
            lambda temperature: values[temperature],
            tv_tolerance=0.99,
            max_components=2,
        )
        exact = _posterior(prior, components, values)
        observed_tv = _tv(result.posterior, exact)
        assert observed_tv <= result.tv_upper_bound + 1e-12


def test_m708_evaluates_by_weight_and_stops_only_with_certified_bound():
    components = ((2.0, 0.94), (4.0, 0.04), (6.0, 0.02))
    prior = (0.5, 0.5)
    calls = []
    values = {2.0: (0.8, 0.6), 4.0: (0.4, 0.3), 6.0: (0.2, 0.1)}
    result = adaptive_mixture_posterior(
        prior, components, lambda t: calls.append(t) or values[t],
        tv_tolerance=0.10, max_components=3,
    )
    assert calls == [2.0]
    assert result.components_evaluated == 1
    assert result.tv_upper_bound <= 0.10
    exact = _posterior(prior, components, values)
    assert _tv(result.posterior, exact) <= result.tv_upper_bound + 1e-12


def test_m708_continues_to_exact_when_three_component_bound_is_too_wide():
    components = ((2.0, 0.5), (4.0, 0.3), (6.0, 0.2))
    prior = (0.5, 0.5)
    values = {2.0: (0.01, 0.9), 4.0: (0.9, 0.01), 6.0: (0.3, 0.4)}
    calls = []
    result = adaptive_mixture_posterior(
        prior, components, lambda t: calls.append(t) or values[t],
        tv_tolerance=0.01, max_components=2,
    )
    assert calls == [2.0, 4.0, 6.0]
    assert result.exact
    assert result.components_evaluated == 3
    assert result.tv_upper_bound == 0.0
    assert result.posterior == pytest.approx(_posterior(prior, components, values))


def test_m708_rejects_invalid_inputs_and_zero_evidence():
    with pytest.raises(ValueError, match="sum to one"):
        adaptive_mixture_posterior((0.5, 0.4), ((2.0, 1.0),), lambda _: (0.5, 0.5))
    with pytest.raises(ValueError, match="zero posterior evidence"):
        adaptive_mixture_posterior((0.5, 0.5), ((2.0, 1.0),), lambda _: (0.0, 0.0))
