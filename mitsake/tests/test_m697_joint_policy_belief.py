from __future__ import annotations

import math
import itertools
from collections import Counter

import pytest

from scrabble_engine.joint_policy_belief import (
    marginal_log_weights,
    update_joint_log_posterior,
)
from scrabble_engine.tiles import Tile


def _log_probability(value: float) -> float:
    return math.log(value) if value else -math.inf


def test_m697_collector_never_selects_a_full_bag_phase_quota():
    from scripts.m697_collect_states import phase_quota_open

    assert phase_quota_open({1: 1, 2: 0}, 1)
    assert not phase_quota_open({1: 0, 2: 1}, 1)
    assert not phase_quota_open({1: 1}, 2)


def test_joint_update_matches_exhaustive_rack_style_enumeration():
    likelihoods = ((0.9, 0.1), (0.2, 0.8))
    joint, log_evidence = update_joint_log_posterior(
        (math.log(0.5), math.log(0.5)),
        (math.log(0.5), math.log(0.5)),
        tuple(tuple(_log_probability(p) for p in row) for row in likelihoods),
    )
    expected = ((0.45, 0.05), (0.10, 0.40))
    assert math.exp(log_evidence) == pytest.approx(0.5, abs=1e-12)
    actual = tuple(tuple(math.exp(x) for x in row) for row in joint)
    for actual_row, expected_row in zip(actual, expected):
        assert actual_row == pytest.approx(expected_row, abs=1e-12)
    rack, style = marginal_log_weights(joint)
    assert tuple(math.exp(x) for x in rack) == pytest.approx((0.5, 0.5), abs=1e-12)
    assert tuple(math.exp(x) for x in style) == pytest.approx((0.55, 0.45), abs=1e-12)


def test_joint_update_retains_rack_style_dependence():
    joint, _ = update_joint_log_posterior(
        (math.log(0.5), math.log(0.5)),
        (math.log(0.5), math.log(0.5)),
        ((math.log(0.9), math.log(0.1)), (math.log(0.2), math.log(0.8))),
    )
    rack, style = marginal_log_weights(joint)
    independent_reconstruction = tuple(
        tuple(r + s for s in style) for r in rack
    )
    assert joint != independent_reconstruction
    assert math.exp(joint[0][0]) == pytest.approx(0.45, abs=1e-12)


def test_joint_update_handles_zero_support_and_rejects_bad_matrices():
    with pytest.raises(ValueError, match="zero likelihood"):
        update_joint_log_posterior((0.0,), (0.0, 0.0), ((-math.inf, -math.inf),))
    with pytest.raises(ValueError, match="one column per style"):
        update_joint_log_posterior((0.0,), (0.0, 0.0), ((0.0,),))
    with pytest.raises(ValueError, match="action log likelihoods"):
        update_joint_log_posterior((0.0,), (0.0,), ((math.nan,),))
    joint, _ = update_joint_log_posterior(
        (math.log(0.5), math.log(0.5)),
        (math.log(0.5), math.log(0.5)),
        ((-math.inf, -math.inf), (math.log(0.25), math.log(0.5))),
    )
    rack, style = marginal_log_weights(joint)
    assert rack == (-math.inf, 0.0)
    assert tuple(math.exp(value) for value in style) == pytest.approx((1 / 3, 2 / 3))


def test_joint_posterior_accepts_real_nwl23_action_likelihoods():
    from scrabble_engine.board import Board
    from scrabble_engine.evaluate import equity
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import native_softmax_action_probabilities
    from scrabble_engine.tiles import Tile

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    racks = (
        tuple(Tile(ch) for ch in "AEINRST"),
        tuple(Tile(ch) for ch in "AEINRSU"),
    )
    legal = [generate_plays(board, rack, lexicon) for rack in racks]
    shared_keys = {move.placement_key() for move in legal[0]} & {
        move.placement_key() for move in legal[1]
    }
    assert shared_keys
    observed = next(move for move in legal[0] if move.placement_key() in shared_keys)

    probabilities_by_style = []
    for temperature in (4.0, 8.0):
        native = native_softmax_action_probabilities(
            board, list(racks), observed, lexicon, temperature
        )
        row = []
        for rack, plays, (probability, count) in zip(racks, legal, native):
            values = [equity(board, rack, move, lexicon_name=lexicon.name) for move in plays]
            chosen = next(i for i, move in enumerate(plays)
                          if move.placement_key() == observed.placement_key())
            maximum = max(values)
            expected = math.exp((values[chosen] - maximum) / temperature) / sum(
                math.exp((value - maximum) / temperature) for value in values
            )
            assert count == len(plays)
            assert probability == pytest.approx(expected, rel=1e-9, abs=1e-12)
            row.append(probability)
        probabilities_by_style.append(row)

    joint, evidence = update_joint_log_posterior(
        (math.log(0.5), math.log(0.5)),
        (math.log(0.5), math.log(0.5)),
        tuple(tuple(math.log(p) for p in row) for row in zip(*probabilities_by_style)),
    )
    assert math.isfinite(evidence)
    assert sum(math.exp(value) for row in joint for value in row) == pytest.approx(1.0)


def test_low_bag_physical_racks_and_native_profile_likelihoods():
    from scrabble_engine.board import Board
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.profile_rack_inference import (
        contract_rack_support_for_move, enumerate_physical_racks,
        infer_rack_tile_probabilities,
        native_equity_softmax_likelihoods,
    )
    from scrabble_engine.native_bridge import (
        native_sample_softmax_reply,
        native_softmax_action_probabilities_shared_superrack,
    )
    racks, priors = enumerate_physical_racks({"A": 2, "E": 2, "I": 2, "N": 2, "R": 1}, 7)
    assert sum(priors) == pytest.approx(1.0)
    assert len(racks) == 14
    assert all(len(rack) == 7 for rack in racks)
    physical = ["A", "A", "E", "E", "I", "I", "N", "N", "R"]
    exact_counts = Counter(tuple(sorted(draw)) for draw in itertools.combinations(physical, 7))
    assert tuple(rack for rack in racks) == tuple(
        tuple(Tile(tile) for tile in key)
        for key in sorted(exact_counts)
    )
    assert priors == pytest.approx(tuple(exact_counts[key] / 36 for key in sorted(exact_counts)))

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    actual_rack = racks[0]
    generated4, count4 = native_sample_softmax_reply(
        board, actual_rack, lexicon, temperature=4.0, seed=697001
    )
    generated8, count8 = native_sample_softmax_reply(
        board, actual_rack, lexicon, temperature=8.0, seed=697001
    )
    repeated4, repeated_count = native_sample_softmax_reply(
        board, actual_rack, lexicon, temperature=4.0, seed=697001
    )
    actual_legal = generate_plays(board, actual_rack, lexicon)
    legal_keys = {move.placement_key() for move in actual_legal}
    assert generated4 is not None and generated4.placement_key() in legal_keys
    assert generated8 is not None and generated8.placement_key() in legal_keys
    assert count4 == count8 == repeated_count == len(actual_legal)
    assert generated4.placement_key() == repeated4.placement_key()
    observed = generate_plays(board, actual_rack, lexicon)[0]
    likelihoods = native_equity_softmax_likelihoods(
        board, racks, observed, lexicon, (4.0, 8.0)
    )
    for style_index, temperature in enumerate((4.0, 8.0)):
        single_temperature = native_softmax_action_probabilities_shared_superrack(
            board, list(racks), observed, lexicon, temperature
        )
        assert tuple(probability for probability, _ in single_temperature) == pytest.approx(
            tuple(row[style_index] for row in likelihoods), abs=1e-12
        )
        assert all(count == len(generate_plays(board, rack, lexicon))
                   for rack, (_, count) in zip(racks, single_temperature))
    assert len(likelihoods) == len(racks)
    assert any(row[0] != row[1] for row in likelihoods)
    tile_probs, style_probs, joint, _ = infer_rack_tile_probabilities(
        racks, priors, likelihoods, (0.5, 0.5), 7
    )
    supported_racks, supported_priors = contract_rack_support_for_move(
        racks, priors, observed
    )
    supported_indices = [racks.index(rack) for rack in supported_racks]
    assert len(supported_racks) < len(racks)
    assert all(likelihoods[index] == (0.0, 0.0)
               for index in range(len(racks)) if index not in supported_indices)
    contracted_likelihoods = native_equity_softmax_likelihoods(
        board, supported_racks, observed, lexicon, (4.0, 8.0)
    )
    for actual, full_support_index in zip(contracted_likelihoods, supported_indices):
        assert actual == pytest.approx(likelihoods[full_support_index], abs=1e-12)
    contracted_tile_probs, contracted_style_probs, _, _ = infer_rack_tile_probabilities(
        supported_racks, supported_priors, contracted_likelihoods, (0.5, 0.5), 7
    )
    assert contracted_tile_probs == pytest.approx(tile_probs, abs=1e-12)
    assert contracted_style_probs == pytest.approx(style_probs, abs=1e-12)
    assert sum(tile_probs) == pytest.approx(1.0, abs=1e-10)
    assert sum(style_probs) == pytest.approx(1.0, abs=1e-12)
    assert sum(math.exp(value) for row in joint for value in row) == pytest.approx(1.0)


def test_exact_support_contraction_matches_full_120_rack_likelihood_oracle():
    from scrabble_engine.board import Board
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.profile_rack_inference import (
        contract_rack_support_for_move,
        enumerate_physical_racks,
        infer_rack_tile_probabilities,
        native_equity_softmax_likelihoods,
    )
    from scrabble_engine.tiles import Tile

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    actual_rack = tuple(Tile(ch) for ch in "AEINRST")
    racks, priors = enumerate_physical_racks(
        {ch: 1 for ch in "AEINRSTBC?"}, 7
    )
    assert len(racks) == 120
    observed = generate_plays(board, actual_rack, lexicon)[0]
    full_likelihoods = native_equity_softmax_likelihoods(
        board, racks, observed, lexicon, (4.0, 8.0)
    )
    contracted_racks, contracted_priors = contract_rack_support_for_move(
        racks, priors, observed
    )
    assert len(contracted_racks) == 1
    contracted_likelihoods = native_equity_softmax_likelihoods(
        board, contracted_racks, observed, lexicon, (4.0, 8.0)
    )
    reference_index = racks.index(contracted_racks[0])
    assert contracted_likelihoods[0] == pytest.approx(
        full_likelihoods[reference_index], abs=1e-12
    )
    assert all(row == (0.0, 0.0) for i, row in enumerate(full_likelihoods)
               if i != reference_index)
    full_prediction, full_styles, _, _ = infer_rack_tile_probabilities(
        racks, priors, full_likelihoods, (0.5, 0.5), 7
    )
    contracted_prediction, contracted_styles, _, _ = infer_rack_tile_probabilities(
        contracted_racks, contracted_priors, contracted_likelihoods, (0.5, 0.5), 7
    )
    assert contracted_prediction == pytest.approx(full_prediction, abs=1e-12)
    assert contracted_styles == pytest.approx(full_styles, abs=1e-12)
