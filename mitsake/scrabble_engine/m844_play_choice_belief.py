"""Exact action-likelihood and hidden-rack posterior primitives for M844."""
from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction


def score_greedy_lapse_likelihood(
    action_scores: Mapping[str, int], *, lapse: Fraction = Fraction(1, 4)
) -> dict[str, Fraction]:
    """Mix a uniform legal-action lapse with uniform choice among max-score ties."""
    if not action_scores:
        raise ValueError("the action set must contain pass or at least one legal play")
    if not 0 <= lapse <= 1:
        raise ValueError("lapse must be a probability")
    best_score = max(action_scores.values())
    best = {action for action, score in action_scores.items() if score == best_score}
    total = len(action_scores)
    result = {
        action: lapse / total + (1 - lapse) / len(best) * (action in best)
        for action in action_scores
    }
    if sum(result.values(), Fraction(0)) != 1:
        raise AssertionError("score-greedy lapse probabilities do not sum to one")
    if any(probability <= 0 for probability in result.values()):
        raise AssertionError("positive uniform lapse must support every legal action")
    return result


def uniform_action_likelihood(action_scores: Mapping[str, int]) -> dict[str, Fraction]:
    if not action_scores:
        raise ValueError("the action set must contain pass or at least one legal play")
    probability = Fraction(1, len(action_scores))
    return {action: probability for action in action_scores}


def posterior_for_action(
    prior: Mapping[tuple[str, ...], Fraction],
    likelihood_by_rack: Mapping[tuple[str, ...], Mapping[str, Fraction]],
    observed_action: str,
) -> dict[tuple[str, ...], Fraction]:
    if set(prior) != set(likelihood_by_rack):
        raise ValueError("prior and rack-conditional likelihood support differ")
    joint = {
        rack: probability * likelihood_by_rack[rack].get(observed_action, Fraction(0))
        for rack, probability in prior.items()
    }
    evidence = sum(joint.values(), Fraction(0))
    if evidence <= 0:
        raise ValueError("observed action has zero probability under the model")
    posterior = {rack: mass / evidence for rack, mass in joint.items()}
    if sum(posterior.values(), Fraction(0)) != 1:
        raise AssertionError("rack posterior does not normalize")
    return posterior


def expected_rack_brier(
    prior: Mapping[tuple[str, ...], Fraction],
    generator_likelihood: Mapping[tuple[str, ...], Mapping[str, Fraction]],
    inference_likelihood: Mapping[tuple[str, ...], Mapping[str, Fraction]],
) -> Fraction:
    """Expected posterior rack-multiset Brier under an exact finite generator."""
    if set(prior) != set(generator_likelihood) or set(prior) != set(inference_likelihood):
        raise ValueError("prior and likelihood rack supports differ")
    total = Fraction(0)
    for true_rack, true_probability in prior.items():
        generation = generator_likelihood[true_rack]
        if sum(generation.values(), Fraction(0)) != 1:
            raise ValueError("generator action probabilities must sum to one")
        for action, action_probability in generation.items():
            posterior = posterior_for_action(prior, inference_likelihood, action)
            loss = sum(
                (posterior[rack] - (rack == true_rack)) ** 2
                for rack in prior
            )
            total += true_probability * action_probability * loss
    return total
