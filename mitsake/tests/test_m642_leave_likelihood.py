"""M642 opt-in leave-weighted action-likelihood parity checks."""

from __future__ import annotations

import math
import random

import pytest

from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.native_bridge import (
    native_leave_weighted_softmax_action_probabilities,
    native_leave_weighted_softmax_action_probability,
    native_leave_weighted_softmax_action_probabilities_budgeted,
    native_softmax_action_probabilities,
    native_softmax_action_probability,
)
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile


def _python_probability(board, rack, observed, lexicon, temperature, gamma):
    plays = generate_plays(board, rack, lexicon)
    values = [
        equity(board, rack, move, lexicon_name=lexicon.name)
        + (gamma - 1.0)
        * leave_value(
            remaining_letters(rack, move.placements), lexicon_name=lexicon.name
        )
        for move in plays
    ]
    observed_key = tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in observed.placements))
    keys = [tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)) for move in plays]
    maximum = max(values)
    denominator = sum(math.exp((value - maximum) / temperature) for value in values)
    probabilities = {
        key: math.exp((value - maximum) / temperature) / denominator
        for key, value in zip(keys, values)
    }
    return probabilities[observed_key], len(plays), sum(probabilities.values())


def test_leave_weighted_native_likelihood_matches_full_python_oracle_and_gamma_one():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    board.place(7, 7, Tile("S"))
    rack = [Tile("A"), Tile("A"), Tile("E"), Tile("R"), Tile("T"), Tile("N"), Tile("?", True)]
    plays = generate_plays(board, rack, lexicon)
    observed = next(move for move in reversed(plays) if any(p.is_blank for p in move.placements))

    baseline, baseline_count = native_softmax_action_probability(board, rack, observed, lexicon, 3.0)
    gamma_one, gamma_one_count = native_leave_weighted_softmax_action_probability(
        board, rack, observed, lexicon, 3.0, 1.0
    )
    assert gamma_one_count == baseline_count == len(plays)
    assert gamma_one == pytest.approx(baseline, rel=1e-12, abs=1e-14)

    expected, expected_count, probability_sum = _python_probability(
        board, rack, observed, lexicon, 3.0, 1.25
    )
    actual, actual_count = native_leave_weighted_softmax_action_probability(
        board, rack, observed, lexicon, 3.0, 1.25
    )
    assert actual_count == expected_count == len(plays)
    assert actual == pytest.approx(expected, rel=1e-11, abs=1e-14)
    assert probability_sum == pytest.approx(1.0, rel=1e-12, abs=1e-14)

    batch = native_leave_weighted_softmax_action_probabilities(
        board, [rack, rack], observed, lexicon, 3.0, 1.25
    )
    assert [count for _, count in batch] == [len(plays), len(plays)]
    assert [probability for probability, _ in batch] == pytest.approx([expected, expected])

    budgeted, complete = native_leave_weighted_softmax_action_probabilities_budgeted(
        board, [rack, rack], observed, lexicon, 3.0, 1.25, 10.0
    )
    assert complete
    assert [count for _, count in budgeted] == [len(plays), len(plays)]
    assert [probability for probability, _ in budgeted] == pytest.approx([expected, expected])

    no_budget, complete = native_leave_weighted_softmax_action_probabilities_budgeted(
        board, [rack, rack], observed, lexicon, 3.0, 1.25, 0.0
    )
    assert no_budget == [] and not complete

    unavailable = Move(kind="play", placements=[Placement(0, 0, "Z", False)])
    assert native_leave_weighted_softmax_action_probability(
        board, rack, unavailable, lexicon, 3.0, 1.25
    ) == (0.0, len(plays))


def test_leave_weighted_native_likelihood_rejects_invalid_coefficient():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    rack = [Tile(letter) for letter in "AEIRSTN"]
    observed = generate_plays(board, rack, lexicon)[0]
    with pytest.raises(ValueError, match="leave_coefficient"):
        native_leave_weighted_softmax_action_probability(
            board, rack, observed, lexicon, 3.0, -0.25
        )
    with pytest.raises(ValueError, match="temperature"):
        native_leave_weighted_softmax_action_probability(
            board, rack, observed, lexicon, 0.0, 1.25
        )


def test_leave_weighted_posterior_update_is_opt_in_and_seed_reproducible(monkeypatch):
    from test_observed_play_posterior import _transition_views
    from scrabble_engine import opponent_belief

    coefficient_calls = []
    likelihood_batch = opponent_belief._move_likelihood_batch

    def track_likelihood_batch(*args, **kwargs):
        coefficient_calls.append(kwargs.get("leave_coefficient", 1.0))
        return likelihood_batch(*args, **kwargs)

    monkeypatch.setattr(
        opponent_belief,
        "_move_likelihood_batch",
        track_likelihood_batch,
    )

    previous, own_move, current = _transition_views()
    control = update_rack_posterior(
        previous, own_move, current,
        rng=random.Random(642), particle_budget=32, temperature=3.0,
        normalized_softmax=True, batch_normalized_softmax=True,
    )
    treatment = update_rack_posterior(
        previous, own_move, current,
        rng=random.Random(642), particle_budget=32, temperature=3.0,
        leave_coefficient=1.25,
        normalized_softmax=True, batch_normalized_softmax=True,
    )
    repeated = update_rack_posterior(
        previous, own_move, current,
        rng=random.Random(642), particle_budget=32, temperature=3.0,
        leave_coefficient=1.25,
        normalized_softmax=True, batch_normalized_softmax=True,
    )
    assert control.updated and treatment.updated
    assert treatment.particles == repeated.particles
    assert coefficient_calls
    assert 1.0 in coefficient_calls and 1.25 in coefficient_calls


def test_deadline_partial_likelihood_batch_falls_back_without_partial_posterior(monkeypatch):
    from test_observed_play_posterior import _transition_views
    from scrabble_engine import opponent_belief

    previous, own_move, current = _transition_views()
    monkeypatch.setattr(
        opponent_belief,
        "_move_likelihood_batch_budgeted",
        lambda *args, **kwargs: ([0.25], False),
    )
    posterior = update_rack_posterior(
        previous, own_move, current, rng=random.Random(64203),
        particle_budget=16, temperature=6.0, leave_coefficient=1.25,
        normalized_softmax=True, batch_normalized_softmax=True,
        max_inference_seconds=1.0, inference_batch_size=16,
        deadline_aware_batch=True,
    )
    assert not posterior.updated
    assert posterior.fallback_reason == "inference_budget_exhausted"
    assert not posterior.particles

