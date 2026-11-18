"""Public-transition adapter for the M676 exact rack belief diagnostic."""
from __future__ import annotations

import time
from collections import Counter
from dataclasses import dataclass

from .exact_rack_belief import ExactRackBelief, _submultisets, exact_action_conditioned_belief
from .opponent_belief import (
    _counter_rack,
    _difference,
    _move_likelihood_batch,
    _placement_counter,
    _placements_from_board_delta,
    _subtract,
)
from .rules import score_placements
from .moves import Move
from .tiles import Tile


@dataclass(frozen=True, slots=True)
class ExactActionBeliefResult:
    belief: ExactRackBelief
    elapsed_seconds: float
    candidate_racks: int
    remaining_pool_size: int
    refill_count: int


def exact_belief_from_public_transition(
    previous_view,
    previous_move: Move,
    current_view,
    *,
    temperature: float = 6.0,
    max_worlds: int = 250_000,
) -> ExactActionBeliefResult:
    """Reconstruct a public move transition and exactly update current rack belief.

    This mirrors the public consistency checks in ``update_rack_posterior``.
    Hidden racks are neither accepted nor read by this adapter.
    """
    started = time.perf_counter()
    if previous_move.kind != "play":
        raise ValueError("M676 requires the observer's preceding move to be a play")
    board_before_opponent = previous_view.board.copy()
    for placement in previous_move.placements:
        board_before_opponent.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    opponent_placements = _placements_from_board_delta(
        board_before_opponent, current_view.board
    )
    if not opponent_placements:
        raise ValueError("observed opponent action is not a board play")
    played = _placement_counter(opponent_placements)

    remaining_own_rack = _subtract(
        _counter_rack(previous_view.rack), _placement_counter(previous_move.placements)
    )
    if remaining_own_rack is None:
        raise ValueError("observer's prior play is incompatible with its rack")
    own_draw = _difference(_counter_rack(current_view.rack), remaining_own_rack)
    if own_draw is None:
        raise ValueError("observer rack transition is inconsistent")

    previous_unseen = Counter(previous_view.unseen)
    after_our_draw = _subtract(previous_unseen, own_draw)
    if after_our_draw is None:
        raise ValueError("observer draw is outside the public unseen pool")
    expected_unseen = _subtract(after_our_draw, played)
    if expected_unseen is None or expected_unseen != Counter(current_view.unseen):
        raise ValueError("public unseen-tile transition is inconsistent")

    own_draw_count = sum(own_draw.values())
    refill_count = min(
        sum(played.values()), max(0, previous_view.bag_count - own_draw_count)
    )
    expected_bag = previous_view.bag_count - own_draw_count - refill_count
    expected_rack_size = (
        previous_view.opponent_rack_size - sum(played.values()) + refill_count
    )
    if current_view.bag_count != expected_bag:
        raise ValueError("public bag transition is inconsistent")
    if current_view.opponent_rack_size != expected_rack_size:
        raise ValueError("public opponent rack-size transition is inconsistent")

    remaining_pool = _subtract(after_our_draw, played)
    residual_size = previous_view.opponent_rack_size - sum(played.values())
    if remaining_pool is None or residual_size < 0:
        raise ValueError("observed play is incompatible with public tile counts")

    scored = score_placements(
        board_before_opponent, opponent_placements, current_view.lexicon
    )
    observed_move = Move(
        kind="play",
        placements=opponent_placements,
        score=scored.score,
        words=scored.words,
        main_word=scored.main_word,
        direction=scored.direction,
        row=scored.row,
        col=scored.col,
    )

    residual_worlds = _submultisets(
        remaining_pool, residual_size, max_worlds=max_worlds
    )
    old_racks = [
        [Tile("?", True) if token == "?" else Tile(token) for token in sorted(
            (*residual, *(tile for tile, n in played.items() for _ in range(n)))
        )]
        for residual, _ in residual_worlds
    ]
    likelihoods = _move_likelihood_batch(
        board_before_opponent,
        old_racks,
        observed_move,
        lexicon=current_view.lexicon,
        temperature=temperature,
    )
    if len(likelihoods) != len(residual_worlds):
        raise RuntimeError("native action-likelihood batch returned an incomplete result")
    likelihood_by_old_rack = {}
    for (residual, _), likelihood in zip(residual_worlds, likelihoods):
        old_rack = tuple(sorted(
            (*residual, *(tile for tile, n in played.items() for _ in range(n)))
        ))
        likelihood_by_old_rack[old_rack] = float(likelihood)

    belief = exact_action_conditioned_belief(
        remaining_pool=remaining_pool,
        played=played,
        old_rack_size=previous_view.opponent_rack_size,
        refill_count=refill_count,
        action_likelihood=likelihood_by_old_rack,
        max_worlds=max_worlds,
    )
    return ExactActionBeliefResult(
        belief=belief,
        elapsed_seconds=time.perf_counter() - started,
        candidate_racks=len(old_racks),
        remaining_pool_size=sum(remaining_pool.values()),
        refill_count=refill_count,
    )
