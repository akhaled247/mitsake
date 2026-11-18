import numpy as np

from scrabble_engine.m714_value_distillation import FEATURE_NAMES
from scrabble_engine.m716_contextual_value import (
    ALPHA,
    INTERACTION_NAMES,
    M716_FEATURE_NAMES,
    ContextualRidgeModel,
    contextual_features,
    fit_contextual_ridge,
)


def test_m716_exact_eight_context_action_interactions():
    row = np.zeros(len(FEATURE_NAMES))
    row[1], row[2], row[3], row[10] = 20, 3, 0, 12.5
    row[11], row[12], row[13], row[14], row[32] = 43, 75, 80, 30, 2
    expanded = contextual_features(row)
    assert len(INTERACTION_NAMES) == 8
    assert len(expanded) == len(M716_FEATURE_NAMES) == 41
    assert expanded[:33] == tuple(row)
    assert np.allclose(expanded[33:], [10, 6.25, 1.5, 0, 2, 1.25, 2/3, 0.2])


def test_m716_context_can_reverse_action_ranking():
    zero = np.zeros(len(M716_FEATURE_NAMES))
    weights = zero.copy()
    weights[1] = -0.5
    weights[33] = 1.0
    model = ContextualRidgeModel(tuple(zero), tuple(np.ones_like(zero)),
                                 tuple(weights), 0.0, ALPHA)
    low_bag_a, high_bag_a = np.zeros(33), np.zeros(33)
    low_bag_b, high_bag_b = np.zeros(33), np.zeros(33)
    for row in (low_bag_a, low_bag_b):
        row[11] = 8
    for row in (high_bag_a, high_bag_b):
        row[11] = 80
    low_bag_a[1] = high_bag_a[1] = 1
    assert model.predict(contextual_features(low_bag_a)) < model.predict(contextual_features(low_bag_b))
    assert model.predict(contextual_features(high_bag_a)) > model.predict(contextual_features(high_bag_b))


def test_m716_ridge_fit_is_deterministic_and_predicts_finite_values():
    rng = np.random.default_rng(7160001)
    base = rng.normal(size=(400, len(FEATURE_NAMES)))
    expanded = np.asarray([contextual_features(row) for row in base])
    weights = np.zeros(len(M716_FEATURE_NAMES))
    weights[[0, 1, 3, 33, 38]] = [0.8, 0.5, -0.3, 1.2, -0.7]
    targets = 7.0 + expanded @ weights
    first = fit_contextual_ridge(expanded, targets)
    second = fit_contextual_ridge(expanded, targets)
    predictions = np.asarray([first.predict(row) for row in expanded])
    assert first == second
    assert np.isfinite(predictions).all()
    assert np.sqrt(np.mean((predictions - targets) ** 2)) < 0.15
