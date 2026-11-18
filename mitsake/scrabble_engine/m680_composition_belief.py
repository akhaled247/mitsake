"""M680 exact low-bag posterior mean over opponent rack composition."""
from __future__ import annotations

import time
from collections import Counter
from dataclasses import dataclass

from .exact_rack_belief import _submultisets, exact_expected_current_composition
from .moves import Move
from .native_bridge import native_softmax_action_probabilities_shared_superrack
from .opponent_belief import (
    _counter_rack,
    _difference,
    _placement_counter,
    _placements_from_board_delta,
    _subtract,
)
from .rules import score_placements
from .tiles import LETTERS, Tile


@dataclass(frozen=True, slots=True)
class ExactCompositionResult:
    composition: tuple[float, ...]
    elapsed_seconds: float
    candidate_racks: int
    supported_racks: int
    remaining_pool_size: int
    refill_count: int


def exact_composition_from_public_transition(
    previous_view,
    previous_move: Move,
    current_view,
    *,
    temperature: float = 6.0,
    max_worlds: int = 250_000,
) -> ExactCompositionResult:
    """Update exact expected rack composition using only public transition data."""
    started = time.perf_counter()
    if previous_move.kind != "play":
        raise ValueError("M680 requires the observer's preceding move to be a play")
    board = previous_view.board.copy()
    for placement in previous_move.placements:
        board.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    opponent_placements = _placements_from_board_delta(board, current_view.board)
    if not opponent_placements:
        raise ValueError("observed opponent action is not a board play")
    played = _placement_counter(opponent_placements)

    remaining_own = _subtract(
        _counter_rack(previous_view.rack), _placement_counter(previous_move.placements)
    )
    if remaining_own is None:
        raise ValueError("observer's prior play is incompatible with its rack")
    own_draw = _difference(_counter_rack(current_view.rack), remaining_own)
    if own_draw is None:
        raise ValueError("observer rack transition is inconsistent")
    after_draw = _subtract(Counter(previous_view.unseen), own_draw)
    if after_draw is None or _subtract(after_draw, played) != Counter(current_view.unseen):
        raise ValueError("public unseen-tile transition is inconsistent")

    own_draw_count = sum(own_draw.values())
    refill_count = min(
        sum(played.values()), max(0, previous_view.bag_count - own_draw_count)
    )
    expected_bag = previous_view.bag_count - own_draw_count - refill_count
    expected_rack_size = previous_view.opponent_rack_size - sum(played.values()) + refill_count
    if current_view.bag_count != expected_bag:
        raise ValueError("public bag transition is inconsistent")
    if current_view.opponent_rack_size != expected_rack_size:
        raise ValueError("public opponent rack-size transition is inconsistent")

    pool = _subtract(after_draw, played)
    residual_size = previous_view.opponent_rack_size - sum(played.values())
    if pool is None or residual_size < 0:
        raise ValueError("observed play is incompatible with public tile counts")
    worlds = _submultisets(pool, residual_size, max_worlds=max_worlds)
    racks = [
        [Tile("?", True) if token == "?" else Tile(token) for token in sorted(
            (*residual, *(tile for tile, count in played.items() for _ in range(count)))
        )]
        for residual, _ in worlds
    ]
    scored = score_placements(board, opponent_placements, current_view.lexicon)
    observed = Move(
        kind="play", placements=opponent_placements, score=scored.score,
        words=scored.words, main_word=scored.main_word,
        direction=scored.direction, row=scored.row, col=scored.col,
    )
    likelihoods = native_softmax_action_probabilities_shared_superrack(
        board, racks, observed, current_view.lexicon, temperature
    )
    if len(likelihoods) != len(worlds):
        raise RuntimeError("M679 shared likelihood returned incomplete support")
    by_old_rack: dict[tuple[str, ...], float] = {}
    for (residual, _), (likelihood, _) in zip(worlds, likelihoods):
        key = tuple(sorted((
            *residual,
            *(tile for tile, count in played.items() for _ in range(count)),
        )))
        by_old_rack[key] = likelihood

    expected, candidate_count, supported_count = exact_expected_current_composition(
        remaining_pool=pool,
        played=played,
        old_rack_size=previous_view.opponent_rack_size,
        refill_count=refill_count,
        action_likelihood=by_old_rack,
        max_worlds=max_worlds,
        residual_worlds=worlds,
    )
    vector = tuple(float(expected.get(token, 0.0)) for token in (*LETTERS, "?"))
    if len(vector) != 27 or any(value < 0.0 for value in vector):
        raise AssertionError("invalid normalized 27-type composition")
    if abs(sum(vector) - 1.0) > 1e-12:
        raise AssertionError("composition vector does not sum to one")
    return ExactCompositionResult(
        composition=vector,
        elapsed_seconds=time.perf_counter() - started,
        candidate_racks=candidate_count,
        supported_racks=supported_count,
        remaining_pool_size=sum(pool.values()),
        refill_count=refill_count,
    )
