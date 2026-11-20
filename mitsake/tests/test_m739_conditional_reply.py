from __future__ import annotations

import math
import inspect

import numpy as np
import pytest

from scrabble_engine.board import Board
from scrabble_engine.evaluate import exposure_penalty, leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.m739_conditional_reply import (
    DEFAULT_L2,
    FEATURE_COUNT,
    _fit_targets,
    action_features,
    fit_conditional_logit,
    heldout_log_likelihood,
    probabilities,
)
from scrabble_engine.m739_offline import crossfit_stage
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile


def test_conditional_probabilities_are_stable_normalized_and_permutation_equivariant():
    actions = np.asarray([
        (1.0, 0.0, 0.2, 0.4, 0.0, 0.1),
        (0.2, 0.7, 0.0, 1.0, 1.0, 0.02),
        (0.1, 0.1, 0.4, 0.2, 0.0, 0.01),
    ])
    beta = (3.0, 1.0, -0.5, 0.2, 0.4, 1.5)
    p = probabilities(actions, beta)
    assert np.isfinite(p).all()
    assert np.all(p > 0)
    assert float(p.sum()) == pytest.approx(1.0)

    order = np.asarray([2, 0, 1])
    assert probabilities(actions[order], beta) == pytest.approx(p[order])
    utilities = actions @ np.asarray(beta)
    shifted = utilities + 10_000.0
    shifted_max = shifted.max()
    shifted_p = np.exp(shifted - shifted_max) / np.exp(shifted - shifted_max).sum()
    assert shifted_p == pytest.approx(p)
    assert probabilities(np.zeros((4, FEATURE_COUNT)), beta) == pytest.approx([0.25] * 4)


def test_exact_expected_choice_oracle_recovers_conditional_probabilities():
    rng = np.random.default_rng(73901)
    beta = np.asarray((0.8, -0.55, 0.3, 0.65, 0.4, -0.25))
    train, targets = [], []
    for _ in range(240):
        actions = rng.normal(size=(8, FEATURE_COUNT))
        train.append(actions)
        targets.append(probabilities(actions, beta))
    model = _fit_targets(train, targets, l2=0.0, tolerance=1e-11)
    assert model.converged
    assert model.objective < math.log(8.0)
    probe = rng.normal(size=(14, FEATURE_COUNT))
    assert model.predict(probe) == pytest.approx(probabilities(probe, beta), abs=1e-6)
    repeat = _fit_targets(train, targets, l2=0.0, tolerance=1e-11)
    assert model == repeat


def test_sampled_synthetic_choices_generalize_better_than_uniform_null():
    rng = np.random.default_rng(73902)
    beta = np.asarray((1.8, -0.9, 0.7, 0.8, 0.5, -0.7))
    train_x, train_y, test_x, test_y = [], [], [], []
    for index in range(100):
        actions = rng.normal(size=(10 + index % 7, FEATURE_COUNT))
        chosen = int(rng.choice(len(actions), p=probabilities(actions, beta)))
        if index < 80:
            train_x.append(actions)
            train_y.append(chosen)
        else:
            test_x.append(actions)
            test_y.append(chosen)
    model = fit_conditional_logit(train_x, train_y, l2=DEFAULT_L2)
    assert model.converged
    fitted = heldout_log_likelihood(model, test_x, test_y)
    uniform = -float(np.mean([math.log(len(actions)) for actions in test_x]))
    assert fitted > uniform


def test_nwl23_legal_play_fixture_emits_exact_registered_action_features():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    rack = tuple(Tile(ch) for ch in "AEINRST")
    moves = generate_plays(board, rack, lexicon)
    assert moves

    def identity(move):
        return frozenset((p.row, p.col, p.letter, p.is_blank) for p in move.placements)

    selected = moves[len(moves) // 2]
    assert sum(identity(move) == identity(selected) for move in moves) == 1
    features = []
    for move in moves:
        leave = leave_value(remaining_letters(rack, move.placements), lexicon_name=lexicon.name)
        exposure = exposure_penalty(board, move.placements)
        features.append(action_features(
            score=move.score,
            leave_value=leave,
            exposure_penalty=exposure,
            tiles_placed=len(move.placements),
            bag_count=93,
        ))
    assert len(features) == len(moves)
    assert all(len(row) == FEATURE_COUNT and all(math.isfinite(x) for x in row) for row in features)
    assert probabilities(features, (0.0,) * FEATURE_COUNT).sum() == pytest.approx(1.0)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite_features_fail_closed(bad):
    with pytest.raises(ValueError, match="finite"):
        probabilities([(bad, 0, 0, 0, 0, 0)], (0.0,) * FEATURE_COUNT)
    with pytest.raises(ValueError):
        action_features(score=1, leave_value=0, exposure_penalty=0,
                        tiles_placed=0, bag_count=0)


def test_prediction_boundary_accepts_action_features_without_state_metadata():
    signature = inspect.signature(probabilities)
    assert tuple(signature.parameters) == ("features", "coefficients")
    with pytest.raises((TypeError, ValueError)):
        probabilities([{"seed": 1, "acting_rack": "AEINRST"}], (0.0,) * FEATURE_COUNT)


def test_crossfit_keeps_complete_games_disjoint_and_balances_profiles():
    rng = np.random.default_rng(73903)
    beta = np.asarray((1.1, -0.5, 0.4, 0.7, 0.3, -0.4))
    profile_rows = {}
    for profile in ("macondo-hasty", "macondo-simming"):
        rows = []
        for game in range(20):
            for turn in range(8):
                actions = rng.normal(size=(7 + turn % 3, FEATURE_COUNT))
                chosen = int(rng.choice(len(actions), p=probabilities(actions, beta)))
                rows.append({"game_index": game, "features": actions,
                             "equities": actions[:, 0] * 20 + actions[:, 1] * 10,
                             "chosen": chosen})
        profile_rows[profile] = rows
    scored = crossfit_stage(profile_rows)
    assert scored["folds_are_game_disjoint"]
    assert scored["eligible_games"] == {"macondo-hasty": 20, "macondo-simming": 20}
    assert scored["eligible_plays"] == {"macondo-hasty": 160, "macondo-simming": 160}
    assert len(scored["equal_profile_95_ci"]) == 2
