"""Public-action-conditioned posterior particles for opponent rack sampling."""

from __future__ import annotations

import math
import random
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

from .board import Board
from .evaluate import equity
from .game import PublicView
from .moves import Move, tie_key
from .rules import Placement, score_placements
from .tiles import Tile


@dataclass(frozen=True)
class RackPosterior:
    """Weighted current-rack particles and one-update diagnostics."""

    particles: tuple[tuple[tuple[str, ...], float], ...]
    particle_count: int
    effective_sample_size: float
    sampling_seconds: float
    updated: bool
    fallback_reason: str | None = None


def _tile_key(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def _counter_tiles(counter: Counter[str]) -> list[Tile]:
    out: list[Tile] = []
    for token, count in sorted(counter.items()):
        if token == "?":
            out.extend(Tile("?", True) for _ in range(count))
        else:
            out.extend(Tile(token, False) for _ in range(count))
    return out


def _counter_rack(rack: Iterable[Tile]) -> Counter[str]:
    return Counter(_tile_key(tile) for tile in rack)


def _subtract(source: Counter[str], removed: Counter[str]) -> Counter[str] | None:
    result = source.copy()
    for token, count in removed.items():
        if result[token] < count:
            return None
        result[token] -= count
        if result[token] == 0:
            del result[token]
    return result


def _difference(after: Counter[str], before: Counter[str]) -> Counter[str] | None:
    """Return after-before when nonnegative."""
    return _subtract(after, before)


def _placement_counter(placements: Iterable[Placement]) -> Counter[str]:
    return Counter("?" if placement.is_blank else placement.letter for placement in placements)


def _placements_from_board_delta(before: Board, after: Board) -> tuple[Placement, ...] | None:
    placements: list[Placement] = []
    for row in range(15):
        for col in range(15):
            old = before.grid[row][col]
            new = after.grid[row][col]
            if old is None and new is not None:
                placements.append(Placement(row, col, new.letter, new.is_blank))
            elif old is not None and (
                new is None or old.letter != new.letter or old.is_blank != new.is_blank
            ):
                return None
    return tuple(placements)


def _sample_tokens(pool: Counter[str], count: int, rng: random.Random) -> list[str] | None:
    expanded = [token for token, amount in sorted(pool.items()) for _ in range(amount)]
    if count < 0 or count > len(expanded):
        return None
    return rng.sample(expanded, count)


def _move_likelihood(
    board: Board,
    rack: list[Tile],
    observed_move: Move,
    *,
    lexicon,
    temperature: float,
) -> float:
    """Softmax likelihood against this rack's best static-equity alternative."""
    from .native_bridge import native_best_play_static_equity
    from .agents import rust_engine_enabled

    if rust_engine_enabled():
        best = native_best_play_static_equity(board, rack, lexicon).best
    else:
        from .moves import generate_plays

        plays = generate_plays(board, rack, lexicon)
        best = max(
            plays,
            key=lambda move: (equity(board, rack, move, lexicon_name=lexicon.name), move.score, tie_key(move)),
            default=None,
        )
    if best is None:
        return 0.0
    observed_value = equity(board, rack, observed_move, lexicon_name=lexicon.name)
    best_value = equity(board, rack, best, lexicon_name=lexicon.name)
    return math.exp(min(0.0, (observed_value - best_value) / temperature))


def update_rack_posterior(
    previous_view: PublicView | None,
    previous_move: Move | None,
    current_view: PublicView,
    *,
    rng: random.Random,
    particle_budget: int = 256,
    temperature: float = 6.0,
) -> RackPosterior:
    """Infer current opponent racks from the last observed public play.

    Only board/rack/unseen/bag transitions are used. Opponent refill letters
    are sampled from each particle's own residual bag; they are never inferred
    from the public unseen multiset, which combines bag and hidden rack.
    """
    import time

    started = time.perf_counter()

    def fallback(reason: str, count: int = 0) -> RackPosterior:
        return RackPosterior((), count, 0.0, time.perf_counter() - started, False, reason)

    if previous_view is None or previous_move is None:
        return fallback("no_previous_action")
    if previous_view.player != current_view.player:
        return fallback("seat_changed")
    if previous_move.kind != "play" or not previous_move.placements:
        return fallback("own_action_not_play")
    if particle_budget <= 0 or temperature <= 0:
        return fallback("invalid_configuration")

    board_before_opponent = previous_view.board.copy()
    for placement in previous_move.placements:
        board_before_opponent.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    opponent_placements = _placements_from_board_delta(board_before_opponent, current_view.board)
    if not opponent_placements:
        return fallback("no_observed_opponent_play")
    played = _placement_counter(opponent_placements)

    old_own_rack = _counter_rack(previous_view.rack)
    remaining_own_rack = _subtract(old_own_rack, _placement_counter(previous_move.placements))
    if remaining_own_rack is None:
        return fallback("own_play_not_in_rack")
    current_own_rack = _counter_rack(current_view.rack)
    own_draw = _difference(current_own_rack, remaining_own_rack)
    if own_draw is None:
        return fallback("own_rack_transition_invalid")

    previous_unseen = Counter(previous_view.unseen)
    current_unseen = Counter(current_view.unseen)
    after_our_draw = _subtract(previous_unseen, own_draw)
    if after_our_draw is None:
        return fallback("own_draw_not_in_unseen")
    expected_unseen = _subtract(after_our_draw, played)
    if expected_unseen is None or expected_unseen != current_unseen:
        return fallback("unseen_transition_mismatch")

    own_draw_count = sum(own_draw.values())
    opponent_draw_count = min(
        sum(played.values()), max(0, previous_view.bag_count - own_draw_count)
    )
    expected_bag = previous_view.bag_count - own_draw_count - opponent_draw_count
    expected_opponent_rack_size = (
        previous_view.opponent_rack_size - sum(played.values()) + opponent_draw_count
    )
    if current_view.bag_count != expected_bag:
        return fallback("bag_transition_mismatch")
    if current_view.opponent_rack_size != expected_opponent_rack_size:
        return fallback("opponent_rack_size_mismatch")

    old_rack_size = previous_view.opponent_rack_size
    remaining_size = old_rack_size - sum(played.values())
    pool_for_old_rack = _subtract(after_our_draw, played)
    if remaining_size < 0 or pool_for_old_rack is None:
        return fallback("played_tiles_exceed_old_rack")

    scored = score_placements(
        board_before_opponent,
        opponent_placements,
        current_view.lexicon,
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

    weighted: dict[tuple[str, ...], float] = {}
    processed = 0
    for _ in range(particle_budget):
        additional = _sample_tokens(pool_for_old_rack, remaining_size, rng)
        if additional is None:
            continue
        old_rack_tokens = [token for token, amount in sorted(played.items()) for _ in range(amount)]
        old_rack_tokens.extend(additional)
        old_rack = [Tile("?", True) if token == "?" else Tile(token) for token in old_rack_tokens]
        old_rack_counts = Counter(old_rack_tokens)
        residual_bag = _subtract(after_our_draw, old_rack_counts)
        if residual_bag is None:
            continue
        refill = _sample_tokens(residual_bag, opponent_draw_count, rng)
        if refill is None:
            continue
        current_rack_counts = _subtract(old_rack_counts, played)
        if current_rack_counts is None:
            continue
        current_rack_counts.update(refill)
        if sum(current_rack_counts.values()) != current_view.opponent_rack_size:
            continue
        if _subtract(current_unseen, current_rack_counts) is None:
            continue
        weight = _move_likelihood(
            board_before_opponent,
            old_rack,
            observed_move,
            lexicon=current_view.lexicon,
            temperature=temperature,
        )
        processed += 1
        if weight <= 0.0 or not math.isfinite(weight):
            continue
        current_key = tuple(sorted(current_rack_counts.elements()))
        weighted[current_key] = weighted.get(current_key, 0.0) + weight

    total_weight = sum(weighted.values())
    if not weighted or total_weight <= 0.0:
        return fallback("posterior_empty", processed)
    normalized = tuple(
        (rack, weight / total_weight)
        for rack, weight in sorted(weighted.items())
    )
    sum_squares = sum(weight * weight for _, weight in normalized)
    ess = 1.0 / sum_squares if sum_squares > 0 else 0.0
    return RackPosterior(
        normalized,
        processed,
        ess,
        time.perf_counter() - started,
        True,
    )
