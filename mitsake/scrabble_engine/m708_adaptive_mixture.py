"""Certified prefix approximation for finite rack-likelihood mixtures."""
from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class AdaptiveMixtureResult:
    posterior: tuple[float, ...]
    components_evaluated: int
    tv_upper_bound: float
    exact: bool


def adaptive_mixture_posterior(
    prior: Sequence[float],
    components: Sequence[tuple[float, float]],
    evaluate: Callable[[float], Sequence[float]],
    *,
    tv_tolerance: float = 0.10,
    max_components: int = 3,
) -> AdaptiveMixtureResult:
    """Evaluate a descending-weight component prefix with a posterior TV bound.

    ``prior`` is normalized over proposal rows. Each evaluator result is the
    observed-action probability for the corresponding row. Uncomputed component
    probabilities are conservatively bounded by one.
    """
    if not prior or not components:
        raise ValueError("prior and mixture components must be nonempty")
    if not (math.isfinite(tv_tolerance) and 0.0 < tv_tolerance < 1.0):
        raise ValueError("TV tolerance must lie strictly between zero and one")
    if max_components <= 0:
        raise ValueError("max_components must be positive")
    prior_values = tuple(float(value) for value in prior)
    if any(not math.isfinite(value) or value < 0.0 for value in prior_values):
        raise ValueError("prior values must be finite and nonnegative")
    if not math.isclose(math.fsum(prior_values), 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("prior must sum to one")
    parsed = tuple((float(t), float(w)) for t, w in components)
    if any(not math.isfinite(t) or t <= 0.0 or not math.isfinite(w) or w < 0.0
           for t, w in parsed):
        raise ValueError("invalid mixture component")
    if not math.isclose(math.fsum(w for _, w in parsed), 1.0,
                        rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("mixture weights must sum to one")
    if len({t for t, _ in parsed}) != len(parsed):
        raise ValueError("mixture temperatures must be unique")
    ordered = tuple(sorted(parsed, key=lambda row: (-row[1], row[0])))

    unnormalized = [0.0] * len(prior_values)
    evaluated_mass = 0.0
    total_evidence_lower = 0.0
    for index, (temperature, weight) in enumerate(ordered):
        likelihoods = tuple(float(value) for value in evaluate(temperature))
        if len(likelihoods) != len(prior_values):
            raise ValueError("component likelihood count differs from prior count")
        if any(not math.isfinite(value) or not 0.0 <= value <= 1.0
               for value in likelihoods):
            raise ValueError("component action probabilities must lie in [0, 1]")
        evaluated_mass += weight
        for row, (prior_mass, probability) in enumerate(zip(prior_values, likelihoods)):
            unnormalized[row] += prior_mass * weight * probability
        total_evidence_lower = math.fsum(unnormalized)
        remaining_mass = max(0.0, 1.0 - evaluated_mass)
        if total_evidence_lower > 0.0:
            bound = remaining_mass / (total_evidence_lower + remaining_mass)
        else:
            bound = 1.0 if remaining_mass > 0.0 else 0.0
        count = index + 1
        if bound <= tv_tolerance or count == len(ordered):
            if total_evidence_lower <= 0.0:
                raise ValueError("evaluated mixture has zero posterior evidence")
            posterior = tuple(value / total_evidence_lower for value in unnormalized)
            return AdaptiveMixtureResult(
                posterior=posterior,
                components_evaluated=count,
                tv_upper_bound=bound,
                exact=count == len(ordered),
            )
        # If the bound is still too wide at the preferred prefix width, continue
        # to exact evaluation. Approximation is never returned without its gate.
        # ``max_components`` is retained as the preregistered early-stop target.
