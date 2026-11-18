"""M682 fixed-budget best-arm allocation and Scrabble reward bounds."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Sequence

from .board import BOARD_SIZE, PREMIUMS, Board
from .evaluate import equity
from .moves import Move, generate_plays, tie_key
from .rules import Placement
from .tiles import Tile, face_value

TERMINAL_ADJUSTMENT_BOUND = 140
GLOBAL_DELTA = 0.05
EVALUATION_BUDGET = 256
INITIAL_PER_ARM = 2


def _coord(axis: str, fixed: int, index: int) -> tuple[int, int]:
    return (fixed, index) if axis == "H" else (index, fixed)


def max_play_score_upper_bound(board: Board) -> int:
    """Geometric upper bound on any legal play score from this board.

    It overestimates tile values and ignores lexicon/rack/connection constraints,
    while preserving board occupancy, unused premiums, main words, and crosses.
    """
    best = 0
    for axis in ("H", "V"):
        for fixed in range(BOARD_SIZE):
            for start in range(BOARD_SIZE - 1):
                for end in range(start + 1, BOARD_SIZE):
                    if start and board.get(*_coord(axis, fixed, start - 1)) is not None:
                        continue
                    if end + 1 < BOARD_SIZE and board.get(*_coord(axis, fixed, end + 1)) is not None:
                        continue
                    span = [_coord(axis, fixed, index) for index in range(start, end + 1)]
                    fresh = [pos for pos in span if board.get(*pos) is None]
                    if not 1 <= len(fresh) <= 7:
                        continue

                    word_multiplier = 1
                    main_sum = 0
                    for row, col in span:
                        tile = board.get(row, col)
                        if tile is not None:
                            main_sum += face_value(tile.letter, tile.is_blank)
                            continue
                        premium = PREMIUMS[row][col]
                        tile_value = 10
                        if premium == "DL":
                            tile_value *= 2
                        elif premium == "TL":
                            tile_value *= 3
                        elif premium == "DW":
                            word_multiplier *= 2
                        elif premium == "TW":
                            word_multiplier *= 3
                        main_sum += tile_value
                    score = main_sum * word_multiplier

                    cross_axis = "V" if axis == "H" else "H"
                    for row, col in fresh:
                        cross_values = [10]
                        for direction in (-1, 1):
                            index = row if cross_axis == "V" else col
                            fixed_cross = col if cross_axis == "V" else row
                            cursor = index + direction
                            while 0 <= cursor < BOARD_SIZE:
                                pos = _coord(cross_axis, fixed_cross, cursor)
                                tile = board.get(*pos)
                                if tile is None:
                                    break
                                cross_values.append(face_value(tile.letter, tile.is_blank))
                                cursor += direction
                        if len(cross_values) == 1:
                            continue
                        premium = PREMIUMS[row][col]
                        cross_sum = sum(cross_values)
                        if premium == "DL":
                            cross_sum += 10
                        elif premium == "TL":
                            cross_sum += 20
                        cross_multiplier = 3 if premium == "TW" else 2 if premium == "DW" else 1
                        score += cross_sum * cross_multiplier
                    if len(fresh) == 7:
                        score += 50
                    best = max(best, score)
    return best


def reward_bounds(board: Board, action: Move) -> tuple[int, int]:
    """Bound final spread minus starting spread after action and one reply."""
    if action.kind != "play":
        raise ValueError("M682 arms must be legal plays")
    after = board.copy()
    for placement in action.placements:
        after.place(
            placement.row, placement.col, Tile(placement.letter, placement.is_blank)
        )
    reply_max = max_play_score_upper_bound(after)
    return (
        action.score - reply_max - TERMINAL_ADJUSTMENT_BOUND,
        action.score + TERMINAL_ADJUSTMENT_BOUND,
    )


def top_equity_candidates(game, count: int = 8) -> tuple[Move, ...]:
    """Frozen M682 candidate support; ties follow the production equity key."""
    rack = game.racks[game.turn]
    plays = generate_plays(game.board, rack, game.lexicon)
    ranked = sorted(
        plays,
        key=lambda move: (
            equity(game.board, rack, move, lexicon_name=game.lexicon.name),
            move.score,
            tie_key(move),
        ),
        reverse=True,
    )
    return tuple(ranked[:count])


@dataclass(frozen=True, slots=True)
class AllocationResult:
    selected_arm: int
    sample_counts: tuple[int, ...]
    sample_means: tuple[float, ...]
    lower_bounds: tuple[float, ...]
    upper_bounds: tuple[float, ...]
    evaluations: int


def _interval(
    samples: Sequence[float], bounds: tuple[float, float], arm_count: int,
    *, delta: float = GLOBAL_DELTA,
) -> tuple[float, float]:
    n = len(samples)
    if not n:
        return bounds
    mean = sum(samples) / n
    width = bounds[1] - bounds[0]
    alpha = delta / (arm_count * n * (n + 1))
    radius = width * math.sqrt(math.log(2.0 / alpha) / (2 * n))
    return max(bounds[0], mean - radius), min(bounds[1], mean + radius)


def confidence_bound_lucb(
    arm_count: int,
    sample: Callable[[int, int], float],
    bounds: Sequence[tuple[float, float]],
    *,
    budget: int = EVALUATION_BUDGET,
    delta: float = GLOBAL_DELTA,
) -> AllocationResult:
    """Fixed-budget LUCB allocation with time-uniform Hoeffding intervals."""
    if arm_count < 2 or len(bounds) != arm_count:
        raise ValueError("LUCB requires matching bounds for at least two arms")
    if budget < arm_count * INITIAL_PER_ARM or budget % 2:
        raise ValueError("budget must be even and cover two initial samples per arm")
    if any(hi < lo for lo, hi in bounds):
        raise ValueError("invalid arm reward interval")

    observations: list[list[float]] = [[] for _ in range(arm_count)]
    for arm in range(arm_count):
        for scenario_index in range(INITIAL_PER_ARM):
            value = float(sample(arm, scenario_index))
            if not bounds[arm][0] <= value <= bounds[arm][1]:
                raise AssertionError(f"arm {arm} reward escaped its registered bound")
            observations[arm].append(value)

    while sum(map(len, observations)) < budget:
        means = [sum(values) / len(values) for values in observations]
        incumbent = max(range(arm_count), key=lambda arm: (means[arm], -arm))
        intervals = [
            _interval(values, bounds[arm], arm_count, delta=delta)
            for arm, values in enumerate(observations)
        ]
        challenger = max(
            (arm for arm in range(arm_count) if arm != incumbent),
            key=lambda arm: (intervals[arm][1], -arm),
        )
        for arm in (incumbent, challenger):
            scenario_index = len(observations[arm])
            value = float(sample(arm, scenario_index))
            if not bounds[arm][0] <= value <= bounds[arm][1]:
                raise AssertionError(f"arm {arm} reward escaped its registered bound")
            observations[arm].append(value)

    means = tuple(sum(values) / len(values) for values in observations)
    intervals = tuple(
        _interval(values, bounds[arm], arm_count, delta=delta)
        for arm, values in enumerate(observations)
    )
    selected = max(range(arm_count), key=lambda arm: (means[arm], -arm))
    return AllocationResult(
        selected_arm=selected,
        sample_counts=tuple(map(len, observations)),
        sample_means=means,
        lower_bounds=tuple(interval[0] for interval in intervals),
        upper_bounds=tuple(interval[1] for interval in intervals),
        evaluations=sum(map(len, observations)),
    )


def equal_allocation(
    arm_count: int,
    sample: Callable[[int, int], float],
    *,
    budget: int = EVALUATION_BUDGET,
) -> AllocationResult:
    """Equal per-arm fixed-budget reference."""
    if arm_count < 2 or budget % arm_count:
        raise ValueError("budget must divide evenly across arms")
    per_arm = budget // arm_count
    observations = []
    for arm in range(arm_count):
        values = [float(sample(arm, index)) for index in range(per_arm)]
        observations.append(values)
    means = tuple(sum(values) / len(values) for values in observations)
    selected = max(range(arm_count), key=lambda arm: (means[arm], -arm))
    return AllocationResult(
        selected_arm=selected,
        sample_counts=tuple(map(len, observations)),
        sample_means=means,
        lower_bounds=tuple(float("-inf") for _ in observations),
        upper_bounds=tuple(float("inf") for _ in observations),
        evaluations=sum(map(len, observations)),
    )
