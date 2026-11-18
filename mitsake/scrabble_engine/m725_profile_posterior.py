"""Prequential Bayesian mixture over frozen opponent action models."""
from __future__ import annotations

import math
from collections.abc import Sequence


def logsumexp(values: Sequence[float]) -> float:
    xs = [float(value) for value in values]
    if not xs or any(math.isnan(value) or value == math.inf for value in xs):
        raise ValueError("M725 log weights must be nonempty and valid")
    maximum = max(xs)
    if maximum == -math.inf:
        return -math.inf
    return maximum + math.log(math.fsum(math.exp(value - maximum) for value in xs))


def prequential_profile_logps(profile_logps: Sequence[Sequence[float]],
                              prior: Sequence[float] | None = None) -> dict:
    """Return fixed-mixture and history-updated log predictions for one game.

    Each row contains the observed action's log likelihood under each frozen
    profile. Posterior weights for action t use actions strictly before t.
    """
    matrix = [[float(value) for value in row] for row in profile_logps]
    if not matrix or not matrix[0] or any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError("M725 requires a rectangular action-by-profile log-likelihood matrix")
    if any(not math.isfinite(value) for row in matrix for value in row):
        raise ValueError("M725 action log likelihoods must be finite")
    n_profiles = len(matrix[0])
    probabilities = [1.0 / n_profiles] * n_profiles if prior is None else [float(x) for x in prior]
    if (len(probabilities) != n_profiles or any(not math.isfinite(x) or x <= 0 for x in probabilities)
            or abs(math.fsum(probabilities) - 1.0) > 1e-10):
        raise ValueError("M725 prior must be a positive normalized profile distribution")
    log_prior = [math.log(value) for value in probabilities]
    posterior_log_weights = list(log_prior)
    fixed, adaptive, posterior_history = [], [], []
    for action_row in matrix:
        fixed.append(logsumexp([log_prior[j] + action_row[j] for j in range(n_profiles)]))
        normalizer = logsumexp(posterior_log_weights)
        adaptive.append(logsumexp([posterior_log_weights[j] + action_row[j]
                                   for j in range(n_profiles)]) - normalizer)
        posterior_log_weights = [posterior_log_weights[j] + action_row[j]
                                 for j in range(n_profiles)]
        posterior_norm = logsumexp(posterior_log_weights)
        posterior_history.append([math.exp(value - posterior_norm) for value in posterior_log_weights])
    return {"fixed_mixture_logps": fixed, "prequential_logps": adaptive,
            "posterior_after_action": posterior_history}


def action_log_probability(utilities: Sequence[float], chosen: int, temperature: float) -> float:
    if not math.isfinite(float(temperature)) or temperature <= 0:
        raise ValueError("M725 action utilities, chosen index, or temperature is invalid")
    values = [float(value) / float(temperature) for value in utilities]
    if (not values or any(not math.isfinite(value) for value in values)
            or not 0 <= int(chosen) < len(values)):
        raise ValueError("M725 action utilities, chosen index, or temperature is invalid")
    maximum = max(values)
    return values[int(chosen)] - maximum - math.log(math.fsum(math.exp(value - maximum) for value in values))


def score_game_rows(rows: Sequence[dict], profile_temperatures: Sequence[Sequence[float]]) -> dict:
    """Score eligible turns 4 onward at bag>=10, using prior actions in-game."""
    if len(profile_temperatures) != 2 or any(len(pair) != 2 for pair in profile_temperatures):
        raise ValueError("M725 expects two frozen high/low temperature maps")
    selected = sorted((row for row in rows if int(row["turn_index"]) >= 4
                       and row["phase"] == "high_bag"), key=lambda row: int(row["turn_index"]))
    if len({int(row["turn_index"]) for row in selected}) != len(selected):
        raise ValueError("M725 game rows contain duplicate turn indices")
    logps = []
    for row in selected:
        chosen = int(row["chosen"])
        utilities = row["equities"]
        phase_index = 0 if row["phase"] == "high_bag" else 1
        logps.append([action_log_probability(utilities, chosen, pair[phase_index])
                      for pair in profile_temperatures])
    scored = prequential_profile_logps(logps) if logps else {
        "fixed_mixture_logps": [], "prequential_logps": [], "posterior_after_action": []}
    return {**scored, "turn_indices": [int(row["turn_index"]) for row in selected],
            "action_count": len(selected)}
