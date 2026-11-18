"""Approximate paired-scenario value-of-computation policy for M691."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable

import numpy as np

ARM_COUNT = 4
MIN_SCENARIOS = 8
MAX_SCENARIOS = 128
STOP_VOC = 0.25
PRIOR_VARIANCE = 100.0 ** 2
CURRENT_DRAWS = 1024
PREDICTIVE_DRAWS = 32
FUTURE_POSTERIOR_DRAWS = 128


@dataclass(frozen=True, slots=True)
class VOCResult:
    selected_arm: int
    scenario_count: int
    stop_voc: float | None
    posterior_mean: tuple[float, ...]
    posterior_covariance: tuple[tuple[float, ...], ...]
    trace: tuple[float, ...]


def _posterior(rows: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Normal posterior using the registered shrunken sample covariance."""
    if rows.ndim != 2 or rows.shape[1] != ARM_COUNT or rows.shape[0] < MIN_SCENARIOS:
        raise ValueError("M691 posterior requires at least eight four-arm scenarios")
    sample_cov = np.cov(rows, rowvar=False, ddof=1)
    diagonal = np.diag(np.diag(sample_cov))
    covariance = 0.9 * sample_cov + 0.1 * diagonal + 1e-6 * np.eye(ARM_COUNT)
    precision = np.linalg.inv(covariance)
    prior_precision = np.eye(ARM_COUNT) / PRIOR_VARIANCE
    post_cov = np.linalg.inv(prior_precision + rows.shape[0] * precision)
    post_mean = post_cov @ (precision @ rows.sum(axis=0))
    return post_mean, post_cov, covariance


def _bayes_regret(mean: np.ndarray, covariance: np.ndarray,
                  rng: np.random.Generator, draws: int) -> float:
    posterior = rng.multivariate_normal(mean, covariance, size=draws)
    return float(posterior.max(axis=1).mean() - float(mean.max()))


def estimate_voc(rows: np.ndarray, rng: np.random.Generator) -> float:
    """Estimate EVSI of one new paired scenario in spread points."""
    mean, post_cov, likelihood_cov = _posterior(rows)
    current_regret = _bayes_regret(mean, post_cov, rng, CURRENT_DRAWS)

    likelihood_precision = np.linalg.inv(likelihood_cov)
    posterior_precision = np.linalg.inv(post_cov)
    next_cov = np.linalg.inv(posterior_precision + likelihood_precision)
    predictive_cov = likelihood_cov + post_cov
    predictive = rng.multivariate_normal(
        mean, predictive_cov, size=PREDICTIVE_DRAWS,
    )
    future_means = np.stack([
        next_cov @ (posterior_precision @ mean + likelihood_precision @ row)
        for row in predictive
    ])
    future_samples = rng.multivariate_normal(
        np.zeros(ARM_COUNT), next_cov,
        size=(PREDICTIVE_DRAWS, FUTURE_POSTERIOR_DRAWS),
    ) + future_means[:, None, :]
    future_regrets = future_samples.max(axis=2).mean(axis=1) - future_means.max(axis=1)
    return max(0.0, current_regret - float(future_regrets.mean()))


def paired_scenario_voc(sample: Callable[[int], tuple[float, ...]], *, seed: int,
                        max_scenarios: int = MAX_SCENARIOS,
                        stop_voc: float = STOP_VOC) -> VOCResult:
    """Query complete common-world vectors until VOC is small or budget ends."""
    if not MIN_SCENARIOS <= max_scenarios <= MAX_SCENARIOS:
        raise ValueError("M691 scenario budget must be between 8 and 128")
    if not math.isfinite(stop_voc) or stop_voc < 0:
        raise ValueError("M691 VOC threshold must be finite and nonnegative")
    rows: list[tuple[float, ...]] = []
    trace: list[float] = []
    stop_value = None
    estimator_rng = np.random.default_rng(seed ^ 0x691691)
    for index in range(max_scenarios):
        raw = tuple(float(value) for value in sample(index))
        if len(raw) != ARM_COUNT or any(not math.isfinite(value) for value in raw):
            raise ValueError("M691 sampler must return four finite paired rewards")
        rows.append(raw)
        if len(rows) >= MIN_SCENARIOS:
            stop_value = estimate_voc(np.asarray(rows, dtype=float), estimator_rng)
            trace.append(stop_value)
            if stop_value <= stop_voc:
                break
    data = np.asarray(rows, dtype=float)
    mean, covariance, _ = _posterior(data)
    selected = int(np.argmax(mean))
    return VOCResult(
        selected_arm=selected,
        scenario_count=len(rows),
        stop_voc=stop_value,
        posterior_mean=tuple(float(value) for value in mean),
        posterior_covariance=tuple(tuple(float(value) for value in row)
                                   for row in covariance),
        trace=tuple(trace),
    )
