"""Fixed score-weighted temperature mixtures for the M707 rack study."""
from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence

TEMPERATURE_GRID = (2.0, 3.0, 4.0, 6.0, 8.0)
PHASE_KEYS = {
    "high_bag": "bag_count_before_ge_10",
    "low_bag": "bag_count_before_lt_10",
}


def profile_map_weights(model_freeze: Mapping, profile: str) -> tuple[dict, ...]:
    """Convert the frozen M704 equal-game scores to fixed normalized weights."""
    try:
        record = model_freeze["profile_models"][profile]
        training_games = int(record["training_games"])
        scores = record["fit"]["candidate_scores"]
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"missing M704 score map for {profile}") from exc
    if training_games <= 0 or len(scores) != len(TEMPERATURE_GRID) ** 2:
        raise ValueError("M704 temperature grid/support is incomplete")

    parsed = []
    for row in scores:
        pair = tuple(float(value) for value in row["temperatures"])
        score = float(row["equal_game_log_likelihood"])
        if (len(pair) != 2 or pair[0] not in TEMPERATURE_GRID
                or pair[1] not in TEMPERATURE_GRID or not math.isfinite(score)):
            raise ValueError("invalid M704 candidate score")
        parsed.append((pair, score))
    if len({pair for pair, _ in parsed}) != len(parsed):
        raise ValueError("duplicate M704 temperature map")

    maximum = max(score for _, score in parsed)
    raw = [math.exp(training_games * (score - maximum)) for _, score in parsed]
    normalizer = math.fsum(raw)
    if not math.isfinite(normalizer) or normalizer <= 0.0:
        raise ValueError("M704 score weights failed to normalize")
    result = tuple(
        {"high": pair[0], "low": pair[1], "weight": weight / normalizer}
        for (pair, _), weight in zip(parsed, raw)
    )
    if abs(math.fsum(row["weight"] for row in result) - 1.0) > 1e-12:
        raise AssertionError("M707 map weights do not normalize")
    return result


def phase_temperature_mixture(
    map_weights: Sequence[Mapping], phase: str,
) -> tuple[tuple[float, float], ...]:
    if phase not in ("high_bag", "low_bag"):
        raise ValueError("unknown M707 phase")
    key = "high" if phase == "high_bag" else "low"
    marginal: dict[float, float] = defaultdict(float)
    for row in map_weights:
        temperature = float(row[key])
        weight = float(row["weight"])
        if (temperature not in TEMPERATURE_GRID or not math.isfinite(weight)
                or weight < 0.0):
            raise ValueError("invalid M707 map weight")
        marginal[temperature] += weight
    total = math.fsum(marginal.values())
    if total <= 0.0 or abs(total - 1.0) > 1e-10:
        raise ValueError("M707 phase marginal must have unit mass")
    return tuple((temperature, marginal[temperature] / total)
                 for temperature in TEMPERATURE_GRID if marginal[temperature] > 0.0)


def mix_action_likelihoods(
    likelihoods: Sequence[float],
    temperatures: Sequence[float],
    mixture: Sequence[tuple[float, float]],
) -> float:
    if len(likelihoods) != len(temperatures) or not likelihoods:
        raise ValueError("M707 likelihood and temperature vectors must align")
    probabilities = {float(t): float(p) for t, p in zip(temperatures, likelihoods)}
    if any(not math.isfinite(p) or not 0.0 <= p <= 1.0 for p in probabilities.values()):
        raise ValueError("invalid component action probability")
    if not mixture or any(t not in probabilities for t, _ in mixture):
        raise ValueError("M707 mixture references an absent temperature")
    weights = [float(weight) for _, weight in mixture]
    if (any(not math.isfinite(weight) or weight < 0.0 for weight in weights)
            or abs(math.fsum(weights) - 1.0) > 1e-10):
        raise ValueError("M707 mixture weights must be normalized")
    return math.fsum(probabilities[float(t)] * weight
                     for (t, _), weight in zip(mixture, weights))
