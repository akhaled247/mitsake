import numpy as np

from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m714_value_distillation import (
    FEATURE_NAMES,
    action_features,
    fit_ridge,
)
from scrabble_engine.moves import generate_plays


def test_m714_ridge_recovers_linear_action_value_ordering():
    rng = np.random.default_rng(7140001)
    features = rng.normal(size=(500, len(FEATURE_NAMES)))
    weights = np.zeros(len(FEATURE_NAMES))
    weights[0], weights[1], weights[3] = 1.5, 0.7, -0.4
    targets = 12.0 + features @ weights
    model = fit_ridge(features, targets)
    predictions = np.asarray([model.predict(row) for row in features])
    assert np.sqrt(np.mean((predictions - targets) ** 2)) < 0.1
    assert int(np.argmax(predictions[:12])) == int(np.argmax(targets[:12]))


def test_m714_features_are_fixed_width_finite_and_repeatable():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=0)
    view = game.public_view()
    moves = generate_plays(view.board, view.rack, lexicon)
    first = action_features(view, moves[0], len(moves))
    second = action_features(view, moves[0], len(moves))
    assert len(first) == len(FEATURE_NAMES) == 33
    assert np.isfinite(first).all()
    assert first == second
    assert len(moves) >= 12
