"""EX-279 normalized all-legal-action likelihood parity and edge cases."""

from __future__ import annotations

import math
import random

import pytest

from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays
from scrabble_engine.native_bridge import (
    native_gaddag_softmax_action_probabilities,
    native_softmax_action_probabilities,
    native_softmax_action_probability,
    native_softmax_action_probabilities_topk,
    native_softmax_action_probabilities_streaming,
    native_topk_static_equity,
)
from scrabble_engine.opponent_belief import update_rack_posterior
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile


def _key(move: Move) -> tuple:
    return tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))


def test_native_softmax_matches_python_all_legal_actions_with_blank_and_multiplicity():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    board.place(7, 7, Tile("S"))
    rack = [Tile("A"), Tile("A"), Tile("E"), Tile("R"), Tile("T"), Tile("N"), Tile("?", True)]
    plays = generate_plays(board, rack, lexicon)
    assert len(plays) > 12

    # Exercise a legal action beyond the ordinary candidate cut, preferring a
    # blank placement when one is available.
    observed = next((move for move in reversed(plays) if any(p.is_blank for p in move.placements)), plays[-1])
    values = [equity(board, rack, move, lexicon_name=lexicon.name) for move in plays]
    maximum = max(values)
    denominator = sum(math.exp((value - maximum) / 3.0) for value in values)
    expected = math.exp((equity(board, rack, observed, lexicon_name=lexicon.name) - maximum) / 3.0) / denominator

    actual, legal_count = native_softmax_action_probability(board, rack, observed, lexicon, 3.0)
    assert legal_count == len(plays)
    assert actual == pytest.approx(expected, rel=1e-11, abs=1e-14)

    batched = native_softmax_action_probabilities(
        board, [rack, rack], observed, lexicon, 3.0
    )
    serial = [
        native_softmax_action_probability(board, rack, observed, lexicon, 3.0)
        for _ in range(2)
    ]
    assert batched == serial
    streaming = native_softmax_action_probabilities_streaming(
        board, [rack, rack], observed, lexicon, 3.0
    )
    assert [count for _, count in streaming] == [count for _, count in batched]
    assert [probability for probability, _ in streaming] == pytest.approx(
        [probability for probability, _ in batched], rel=1e-12, abs=1e-14
    )
    compact = native_softmax_action_probabilities_streaming(
        board, [rack, rack], observed, lexicon, 3.0, compact_dedup=True
    )
    assert [count for _, count in compact] == [count for _, count in streaming]
    assert [probability for probability, _ in compact] == pytest.approx(
        [probability for probability, _ in streaming], rel=1e-12, abs=1e-14
    )
    gaddag = native_gaddag_softmax_action_probabilities(
        board, [rack, rack], observed, lexicon, 3.0
    )
    assert [count for _, count in gaddag] == [count for _, count in streaming]
    assert [probability for probability, _ in gaddag] == pytest.approx(
        [probability for probability, _ in streaming], rel=1e-12, abs=1e-14
    )


def test_native_softmax_rejects_invalid_temperature_and_unavailable_action():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    rack = [Tile(letter) for letter in "AEIRSTN"]
    legal_play = generate_plays(board, rack, lexicon)[0]
    with pytest.raises(ValueError, match="temperature"):
        native_softmax_action_probability(board, rack, legal_play, lexicon, 0.0)

    unavailable = Move(
        kind="play",
        placements=[Placement(0, 0, "Z", False)],
    )
    probability, legal_count = native_softmax_action_probability(board, rack, unavailable, lexicon, 3.0)
    assert legal_count > 0
    assert probability == 0.0


def test_topk_softmax_matches_exact_when_k_covers_every_legal_play():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    board.place(7, 7, Tile("S"))
    rack = [Tile("A"), Tile("A"), Tile("E"), Tile("R"), Tile("T"), Tile("N"), Tile("?", True)]
    plays = generate_plays(board, rack, lexicon)
    observed = plays[-1]
    exact, legal_count = native_softmax_action_probability(board, rack, observed, lexicon, 3.0)
    approximate, retained, observed_in_top = native_softmax_action_probabilities_topk(
        board, [rack], observed, lexicon, 3.0, legal_count + 1
    )[0]
    assert retained == legal_count
    assert observed_in_top == 1
    assert approximate == pytest.approx(exact, rel=1e-12, abs=1e-14)


def test_topk_softmax_stays_normalized_when_observed_action_is_outside_topk():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    board.place(7, 7, Tile("S"))
    rack = [Tile("A"), Tile("A"), Tile("E"), Tile("R"), Tile("T"), Tile("N"), Tile("?", True)]
    observed = generate_plays(board, rack, lexicon)[-1]
    probability, retained, observed_in_top = native_softmax_action_probabilities_topk(
        board, [rack], observed, lexicon, 3.0, 1,
        include_observed_if_outside=False,
    )[0]
    assert retained == 1
    assert observed_in_top == 0
    assert probability == 0.0


def test_topk_restricted_policy_sums_to_one_over_its_action_set():
    pytest.importorskip("scrabble_native")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    board = Board()
    board.place(7, 7, Tile("S"))
    rack = [Tile("A"), Tile("A"), Tile("E"), Tile("R"), Tile("T"), Tile("N"), Tile("?", True)]
    actions = [move for _, move in native_topk_static_equity(board, rack, lexicon, 5)]
    probabilities = [native_softmax_action_probabilities_topk(
        board, [rack], move, lexicon, 3.0, 5, include_observed_if_outside=False
    )[0][0] for move in actions]
    assert sum(probabilities) == pytest.approx(1.0, rel=1e-12, abs=1e-14)


def test_normalized_posterior_updates_on_valid_transition_and_falls_back_on_invalid():
    from test_observed_play_posterior import _transition_views

    previous, own_move, current = _transition_views()
    posterior = update_rack_posterior(
        previous,
        own_move,
        current,
        rng=random.Random(279),
        particle_budget=16,
        temperature=3.0,
        normalized_softmax=True,
    )
    batched_posterior = update_rack_posterior(
        previous,
        own_move,
        current,
        rng=random.Random(279),
        particle_budget=16,
        temperature=3.0,
        normalized_softmax=True,
        batch_normalized_softmax=True,
    )
    gaddag_posterior = update_rack_posterior(
        previous,
        own_move,
        current,
        rng=random.Random(279),
        particle_budget=16,
        temperature=3.0,
        normalized_softmax=True,
        batch_normalized_softmax=True,
        gaddag_movegen=True,
    )
    assert posterior.updated
    assert posterior.particles
    assert sum(weight for _, weight in posterior.particles) == pytest.approx(1.0)
    assert posterior.particles == batched_posterior.particles
    assert gaddag_posterior.updated
    assert dict(gaddag_posterior.particles).keys() == dict(batched_posterior.particles).keys()
    for rack, weight in batched_posterior.particles:
        assert dict(gaddag_posterior.particles)[rack] == pytest.approx(weight, rel=1e-12, abs=1e-14)

    invalid = PublicView(
        board=current.board,
        rack=current.rack,
        unseen={**current.unseen, "Z": current.unseen.get("Z", 0) + 1},
        opponent_rack_size=current.opponent_rack_size,
        bag_count=current.bag_count,
        scores=current.scores,
        player=current.player,
        lexicon=current.lexicon,
        endgame_mode=current.endgame_mode,
        consecutive_zeros=current.consecutive_zeros,
    )
    fallback = update_rack_posterior(
        previous,
        own_move,
        invalid,
        rng=random.Random(279),
        particle_budget=16,
        temperature=3.0,
        normalized_softmax=True,
    )
    assert not fallback.updated
    assert fallback.fallback_reason == "unseen_transition_mismatch"


def test_adaptive_gaddag_posterior_at_cap_matches_fixed_particle_prefix():
    pytest.importorskip("scrabble_native")
    from test_observed_play_posterior import _transition_views

    previous, own_move, current = _transition_views()
    common = dict(
        previous_view=previous,
        previous_move=own_move,
        current_view=current,
        temperature=3.0,
        normalized_softmax=True,
        batch_normalized_softmax=True,
        gaddag_movegen=True,
    )
    fixed = update_rack_posterior(
        **common, rng=random.Random(333), particle_budget=128
    )
    adaptive = update_rack_posterior(
        **common,
        rng=random.Random(333),
        particle_budget=64,
        adaptive_ess_threshold=1e9,
        adaptive_batch_size=16,
        max_particle_budget=128,
    )
    assert fixed.updated and adaptive.updated
    assert adaptive.particle_count == 128
    assert adaptive.adaptive_batches == 5
    assert adaptive.adaptive_stop_reason == "max_particle_budget"
    assert adaptive.particles == fixed.particles
    assert adaptive.effective_sample_size == pytest.approx(fixed.effective_sample_size)


def test_budgeted_softmax_posterior_matches_fixed64_when_budget_is_sufficient():
    pytest.importorskip("scrabble_native")
    from test_observed_play_posterior import _transition_views

    previous, own_move, current = _transition_views()
    common = dict(
        previous_view=previous,
        previous_move=own_move,
        current_view=current,
        particle_budget=64,
        temperature=3.0,
        normalized_softmax=True,
        batch_normalized_softmax=True,
    )
    fixed = update_rack_posterior(**common, rng=random.Random(404))
    bounded = update_rack_posterior(
        **common,
        rng=random.Random(404),
        max_inference_seconds=30.0,
        inference_batch_size=1,
    )
    chunked = update_rack_posterior(
        **common,
        rng=random.Random(404),
        max_inference_seconds=30.0,
        inference_batch_size=4,
    )
    native_budgeted = update_rack_posterior(
        **common,
        rng=random.Random(404),
        max_inference_seconds=30.0,
        inference_batch_size=64,
        deadline_aware_batch=True,
    )
    assert fixed.updated and bounded.updated
    assert chunked.updated
    assert native_budgeted.updated
    assert bounded.particle_count == 64
    assert bounded.particles == fixed.particles
    assert bounded.effective_sample_size == fixed.effective_sample_size
    assert chunked.particle_count == 64
    assert chunked.particles == fixed.particles
    assert chunked.effective_sample_size == fixed.effective_sample_size
    assert native_budgeted.particle_count == 64
    assert native_budgeted.particles == fixed.particles
    assert native_budgeted.effective_sample_size == fixed.effective_sample_size
    for rack, _ in chunked.particles:
        assert len(rack) == current.opponent_rack_size
        remaining = dict(current.unseen)
        for tile in rack:
            remaining[tile] = remaining.get(tile, 0) - 1
            assert remaining[tile] >= 0


def test_budgeted_softmax_posterior_zero_budget_discards_all_partial_weights():
    from test_observed_play_posterior import _transition_views

    previous, own_move, current = _transition_views()
    fallback = update_rack_posterior(
        previous,
        own_move,
        current,
        rng=random.Random(405),
        particle_budget=64,
        temperature=3.0,
        normalized_softmax=True,
        batch_normalized_softmax=True,
        max_inference_seconds=0.0,
        inference_batch_size=1,
    )
    assert not fallback.updated
    assert fallback.fallback_reason == "inference_budget_exhausted"
    assert fallback.particles == ()
    assert fallback.diagnostic_partial_particles == ()


def test_partial_posterior_is_diagnostic_only_and_preserves_completed_proposals(monkeypatch):
    from test_observed_play_posterior import _transition_views

    previous, own_move, current = _transition_views()
    from scrabble_engine import opponent_belief

    def fake_budgeted(board, racks, observed_move, *, lexicon, temperature, budget_seconds):
        return [0.25, 0.75], False

    monkeypatch.setattr(opponent_belief, "_move_likelihood_batch_budgeted", fake_budgeted)
    common = dict(
        previous_view=previous,
        previous_move=own_move,
        current_view=current,
        particle_budget=8,
        temperature=3.0,
        normalized_softmax=True,
        batch_normalized_softmax=True,
        max_inference_seconds=0.5,
        inference_batch_size=8,
        deadline_aware_batch=True,
    )
    default = update_rack_posterior(**common, rng=random.Random(991))
    diagnostic = update_rack_posterior(
        **common, rng=random.Random(991), diagnostic_expose_partial=True
    )

    assert not default.updated and default.fallback_reason == "inference_budget_exhausted"
    assert default.particles == () and default.diagnostic_partial_particles == ()
    assert not diagnostic.updated
    assert diagnostic.fallback_reason == "inference_budget_exhausted"
    assert diagnostic.particles == ()
    assert diagnostic.particle_count == 2
    assert sum(count for _, count in diagnostic.diagnostic_proposal_counts) == 2
    assert len(diagnostic.diagnostic_partial_particles) == 1
    assert sum(weight for _, weight in diagnostic.diagnostic_partial_particles) == pytest.approx(1.0)


def test_native_budgeted_softmax_returns_incomplete_before_zero_budget_work():
    pytest.importorskip("scrabble_native")
    from test_observed_play_posterior import _transition_views
    from scrabble_engine.native_bridge import native_softmax_action_probabilities_budgeted

    previous, own_move, current = _transition_views()
    values, complete = native_softmax_action_probabilities_budgeted(
        previous.board,
        [previous.rack],
        own_move,
        previous.lexicon,
        3.0,
        0.0,
    )
    assert values == []
    assert not complete
