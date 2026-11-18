"""M677 comparison of materialized and streaming exact action likelihoods."""
from __future__ import annotations

import time
from collections import Counter
from dataclasses import dataclass

from .exact_rack_belief import _submultisets, exact_action_conditioned_belief
from .moves import Move
from .native_bridge import (
    native_softmax_action_probabilities,
    native_softmax_action_probabilities_streaming,
)
from .opponent_belief import (
    _counter_rack,
    _difference,
    _placement_counter,
    _placements_from_board_delta,
    _subtract,
)
from .rules import score_placements
from .tiles import Tile


@dataclass(frozen=True, slots=True)
class StreamingComparison:
    materializing_seconds: float
    streaming_seconds: float
    streaming_total_seconds: float
    candidate_racks: int
    posterior_worlds: int
    maximum_probability_delta: float
    legal_count_mismatches: int
    posterior_total_variation: float
    bag_count: int


def compare_public_transition(previous_view, previous_move: Move, current_view, *, temperature=6.0):
    """Compare both exact reducers and aggregate their posteriors for one public turn."""
    transition_started = time.perf_counter()
    if previous_move.kind != "play":
        raise ValueError("M677 fixture requires observer's preceding move to be a play")
    board = previous_view.board.copy()
    for placement in previous_move.placements:
        board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    played_placements = _placements_from_board_delta(board, current_view.board)
    if not played_placements:
        raise ValueError("observed opponent action is not a play")
    played = _placement_counter(played_placements)
    remaining_own = _subtract(
        _counter_rack(previous_view.rack), _placement_counter(previous_move.placements)
    )
    if remaining_own is None:
        raise ValueError("observer's prior move is inconsistent with its rack")
    own_draw = _difference(_counter_rack(current_view.rack), remaining_own)
    if own_draw is None:
        raise ValueError("observer's current rack is inconsistent with its prior rack")
    after_own_draw = _subtract(Counter(previous_view.unseen), own_draw)
    if after_own_draw is None:
        raise ValueError("observer draw is outside public unseen tiles")
    expected_unseen = _subtract(after_own_draw, played)
    if expected_unseen != Counter(current_view.unseen):
        raise ValueError("public unseen transition mismatch")

    own_draw_count = sum(own_draw.values())
    refill_count = min(
        sum(played.values()), max(0, previous_view.bag_count - own_draw_count)
    )
    if current_view.bag_count != previous_view.bag_count - own_draw_count - refill_count:
        raise ValueError("public bag transition mismatch")
    if current_view.opponent_rack_size != (
        previous_view.opponent_rack_size - sum(played.values()) + refill_count
    ):
        raise ValueError("public opponent rack-size transition mismatch")
    pool = _subtract(after_own_draw, played)
    if pool is None:
        raise ValueError("played tiles exceed public unseen support")
    residual_size = previous_view.opponent_rack_size - sum(played.values())
    worlds = _submultisets(pool, residual_size, max_worlds=250_000)
    racks = [
        [Tile("?", True) if token == "?" else Tile(token) for token in sorted(
            (*residual, *(tile for tile, n in played.items() for _ in range(n)))
        )]
        for residual, _ in worlds
    ]
    scored = score_placements(board, played_placements, current_view.lexicon)
    observed = Move(
        kind="play", placements=played_placements, score=scored.score,
        words=scored.words, main_word=scored.main_word,
        direction=scored.direction, row=scored.row, col=scored.col,
    )

    streaming_started = time.perf_counter()
    streamed = native_softmax_action_probabilities_streaming(
        board, racks, observed, current_view.lexicon, temperature
    )
    streamed_seconds = time.perf_counter() - streaming_started
    streamed_likelihoods = {}
    for (residual, _), (stream_p, _) in zip(worlds, streamed):
        rack_key = tuple(sorted(
            (*residual, *(tile for tile, n in played.items() for _ in range(n)))
        ))
        streamed_likelihoods[rack_key] = stream_p
    streamed_belief = exact_action_conditioned_belief(
        remaining_pool=pool, played=played,
        old_rack_size=previous_view.opponent_rack_size,
        refill_count=refill_count, action_likelihood=streamed_likelihoods,
    )
    streamed_total_seconds = time.perf_counter() - transition_started

    full_started = time.perf_counter()
    full = native_softmax_action_probabilities(
        board, racks, observed, current_view.lexicon, temperature
    )
    full_seconds = time.perf_counter() - full_started

    if len(full) != len(worlds) or len(streamed) != len(worlds):
        raise RuntimeError("likelihood reducer returned wrong rack-batch size")
    full_likelihoods = {}
    max_delta = 0.0
    count_mismatches = 0
    for (residual, _), (full_p, full_n), (stream_p, stream_n) in zip(worlds, full, streamed):
        rack_key = tuple(sorted(
            (*residual, *(tile for tile, n in played.items() for _ in range(n)))
        ))
        full_likelihoods[rack_key] = full_p
        max_delta = max(max_delta, abs(full_p - stream_p))
        count_mismatches += full_n != stream_n

    full_belief = exact_action_conditioned_belief(
        remaining_pool=pool, played=played,
        old_rack_size=previous_view.opponent_rack_size,
        refill_count=refill_count, action_likelihood=full_likelihoods,
    )
    full_mass = dict(full_belief.probabilities)
    stream_mass = dict(streamed_belief.probabilities)
    total_variation = 0.5 * sum(
        abs(float(full_mass.get(rack, 0) - stream_mass.get(rack, 0)))
        for rack in set(full_mass) | set(stream_mass)
    )
    return StreamingComparison(
        materializing_seconds=full_seconds,
        streaming_seconds=streamed_seconds,
        streaming_total_seconds=streamed_total_seconds,
        candidate_racks=len(racks),
        posterior_worlds=len(streamed_belief.probabilities),
        maximum_probability_delta=max_delta,
        legal_count_mismatches=count_mismatches,
        posterior_total_variation=total_variation,
        bag_count=current_view.bag_count,
    )
