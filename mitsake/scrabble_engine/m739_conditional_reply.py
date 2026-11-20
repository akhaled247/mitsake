"""M739 offline conditional legal-move choice model.

The model accepts action feature rows only; game identifiers, opponent labels,
and hidden racks are deliberately outside this interface.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import numpy as np


FEATURE_NAMES = (
    "score_over_20",
    "leave_value_over_10",
    "exposure_over_10",
    "tiles_placed_over_7",
    "bingo",
    "score_over_20_times_bag_fraction_complement",
)
FEATURE_COUNT = len(FEATURE_NAMES)
DEFAULT_L2 = 0.01


def action_features(
    *, score: float, leave_value: float, exposure_penalty: float,
    tiles_placed: int, bag_count: int,
) -> tuple[float, ...]:
    """Build the frozen M739 feature vector from one legal play and public state."""
    if tiles_placed < 1 or tiles_placed > 7:
        raise ValueError("tiles_placed must be in [1, 7]")
    if bag_count < 0:
        raise ValueError("bag_count cannot be negative")
    values = (
        float(score) / 20.0,
        float(leave_value) / 10.0,
        float(exposure_penalty) / 10.0,
        float(tiles_placed) / 7.0,
        float(tiles_placed == 7),
        (float(score) / 20.0) * (1.0 - min(bag_count, 100) / 100.0),
    )
    if not all(math.isfinite(value) for value in values):
        raise ValueError("action features must be finite")
    return values


def _matrix(rows: Sequence[Sequence[float]]) -> np.ndarray:
    matrix = np.asarray(rows, dtype=np.float64)
    if matrix.ndim != 2 or matrix.shape[0] < 1 or matrix.shape[1] != FEATURE_COUNT:
        raise ValueError(f"expected a nonempty (n, {FEATURE_COUNT}) action matrix")
    if not np.isfinite(matrix).all():
        raise ValueError("action features must be finite")
    return matrix


def probabilities(features: Sequence[Sequence[float]], coefficients: Sequence[float]) -> np.ndarray:
    """Stable conditional softmax for one legal action set."""
    matrix = _matrix(features)
    beta = np.asarray(coefficients, dtype=np.float64)
    if beta.shape != (FEATURE_COUNT,) or not np.isfinite(beta).all():
        raise ValueError(f"expected {FEATURE_COUNT} finite coefficients")
    utilities = matrix @ beta
    shifted = utilities - float(np.max(utilities))
    weights = np.exp(shifted)
    result = weights / float(weights.sum())
    if not np.isfinite(result).all() or np.any(result <= 0.0):
        raise FloatingPointError("conditional probabilities are not finite and positive")
    return result


def _validate_choice_sets(
    choice_sets: Sequence[Sequence[Sequence[float]]],
    targets: Sequence[Sequence[float]],
) -> tuple[list[np.ndarray], list[np.ndarray]]:
    if not choice_sets or len(choice_sets) != len(targets):
        raise ValueError("choice sets and targets must have the same positive length")
    matrices: list[np.ndarray] = []
    target_rows: list[np.ndarray] = []
    for actions, target in zip(choice_sets, targets):
        matrix = _matrix(actions)
        vector = np.asarray(target, dtype=np.float64)
        if vector.shape != (matrix.shape[0],) or not np.isfinite(vector).all():
            raise ValueError("each target must be a finite vector matching its actions")
        if np.any(vector < 0.0) or not np.isclose(float(vector.sum()), 1.0, atol=1e-12):
            raise ValueError("each target must be a probability distribution")
        matrices.append(matrix)
        target_rows.append(vector)
    return matrices, target_rows


def _objective(
    matrices: Sequence[np.ndarray], targets: Sequence[np.ndarray],
    beta: np.ndarray, l2: float, weights: np.ndarray,
) -> float:
    losses = []
    for matrix, target, weight in zip(matrices, targets, weights):
        utilities = matrix @ beta
        maximum = float(np.max(utilities))
        log_partition = maximum + math.log(float(np.exp(utilities - maximum).sum()))
        losses.append(float(weight) * (log_partition - float(target @ utilities)))
    return float(np.sum(losses) + 0.5 * l2 * (beta @ beta))


@dataclass(frozen=True)
class ConditionalLogit:
    coefficients: tuple[float, ...]
    l2: float
    iterations: int
    converged: bool
    objective: float

    def predict(self, features: Sequence[Sequence[float]]) -> np.ndarray:
        return probabilities(features, self.coefficients)


def fit_conditional_logit(
    choice_sets: Sequence[Sequence[Sequence[float]]],
    chosen_indices: Sequence[int],
    *, l2: float = DEFAULT_L2, sample_weights: Sequence[float] | None = None,
    tolerance: float = 1e-9,
    max_iterations: int = 200,
) -> ConditionalLogit:
    """Fit conditional logit to one chosen action per observed legal set."""
    if len(choice_sets) != len(chosen_indices) or not choice_sets:
        raise ValueError("one chosen index is required for every nonempty choice set")
    targets: list[np.ndarray] = []
    matrices: list[np.ndarray] = []
    for actions, chosen in zip(choice_sets, chosen_indices):
        matrix = _matrix(actions)
        if not isinstance(chosen, (int, np.integer)) or not 0 <= int(chosen) < len(matrix):
            raise ValueError("chosen index is outside its legal action set")
        target = np.zeros(len(matrix), dtype=np.float64)
        target[int(chosen)] = 1.0
        matrices.append(matrix)
        targets.append(target)
    return _fit_targets(matrices, targets, l2=l2, weights=sample_weights, tolerance=tolerance,
                        max_iterations=max_iterations)


def _fit_targets(
    choice_sets: Sequence[Sequence[Sequence[float]]],
    targets: Sequence[Sequence[float]],
    *, l2: float = DEFAULT_L2, weights: Sequence[float] | None = None,
    tolerance: float = 1e-9,
    max_iterations: int = 200,
) -> ConditionalLogit:
    """Fit expected conditional log likelihood; accepts distributions for tests."""
    matrices, target_rows = _validate_choice_sets(choice_sets, targets)
    if not math.isfinite(l2) or l2 < 0.0 or not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("l2 must be nonnegative and tolerance positive")
    if max_iterations < 1:
        raise ValueError("max_iterations must be positive")
    sample_weights = np.ones(len(matrices), dtype=np.float64) if weights is None else np.asarray(weights, dtype=np.float64)
    if (sample_weights.shape != (len(matrices),) or not np.isfinite(sample_weights).all()
            or np.any(sample_weights < 0.0) or float(sample_weights.sum()) <= 0.0):
        raise ValueError("sample weights must be finite, nonnegative, and have positive mass")
    sample_weights = sample_weights / float(sample_weights.sum())
    beta = np.zeros(FEATURE_COUNT, dtype=np.float64)
    eye = np.eye(FEATURE_COUNT, dtype=np.float64)
    current = _objective(matrices, target_rows, beta, l2, sample_weights)
    converged = False
    iteration = 0
    for iteration in range(1, max_iterations + 1):
        gradient = np.zeros(FEATURE_COUNT, dtype=np.float64)
        hessian = l2 * eye
        for matrix, target, weight in zip(matrices, target_rows, sample_weights):
            probs = probabilities(matrix, beta)
            mean = probs @ matrix
            centered = matrix - mean
            gradient += float(weight) * (mean - target @ matrix)
            hessian += float(weight) * ((centered.T * probs) @ centered)
        gradient += l2 * beta
        if float(np.max(np.abs(gradient))) <= tolerance:
            converged = True
            break
        try:
            step = np.linalg.solve(hessian, gradient)
        except np.linalg.LinAlgError as exc:
            raise ArithmeticError("conditional-logit Hessian is singular") from exc
        directional = float(gradient @ step)
        if not math.isfinite(directional) or directional <= 0.0:
            raise ArithmeticError("conditional-logit Newton direction is invalid")
        scale = 1.0
        accepted = False
        for _ in range(60):
            proposal = beta - scale * step
            proposal_loss = _objective(matrices, target_rows, proposal, l2, sample_weights)
            if proposal_loss <= current - 1e-4 * scale * directional:
                beta, current, accepted = proposal, proposal_loss, True
                break
            scale *= 0.5
        if not accepted:
            if float(np.max(np.abs(gradient))) <= 10.0 * tolerance:
                converged = True
                break
            raise ArithmeticError("conditional-logit line search failed")
    return ConditionalLogit(tuple(float(x) for x in beta), float(l2), iteration,
                            converged, float(current))


def heldout_log_likelihood(
    model: ConditionalLogit,
    choice_sets: Sequence[Sequence[Sequence[float]]],
    chosen_indices: Sequence[int],
) -> float:
    if len(choice_sets) != len(chosen_indices) or not choice_sets:
        raise ValueError("one chosen index is required for every choice set")
    total = 0.0
    for actions, chosen in zip(choice_sets, chosen_indices):
        matrix = _matrix(actions)
        if not 0 <= int(chosen) < len(matrix):
            raise ValueError("chosen index is outside its legal action set")
        total += math.log(float(model.predict(matrix)[int(chosen)]))
    return total / len(choice_sets)
