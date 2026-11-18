"""Research-only, data-poor Box Thirding best-arm selection (M717)."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class BoxThirdingResult:
    choice: int
    values: tuple[tuple[float, ...], ...]
    levels: tuple[int, ...]
    boxes: tuple[tuple[int, int, tuple[int, ...]], ...]
    discarded: tuple[int, ...]
    evaluations: int
    introductions: tuple[int, ...]


def _base_r() -> float:
    """Positive solution of r + r**1.5 = 4, as specified by Hwang & Park."""
    low, high = 1.0, 2.0
    for _ in range(80):
        mid = (low + high) / 2.0
        if mid + mid**1.5 < 4.0:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


_R0 = _base_r()


def select_box_thirding(
    arm_count: int,
    budget: int,
    sample: Callable[[int, int], float],
    *,
    seed: int,
) -> BoxThirdingResult:
    """Run the paper's data-poor B3 process for an exact finite pull budget.

    `sample(arm, pull_index)` must return the next independent reward for that
    arm. The caller owns reward-stream generation and any domain-specific
    validity checks. If a lift's additional samples do not fit, B3 stops before
    that atomic box operation and recommends from the current highest base box.
    """
    if arm_count < 1 or budget < 1:
        raise ValueError("B3 requires at least one arm and one pull")

    rng = random.Random(seed)
    values: list[list[float]] = [[] for _ in range(arm_count)]
    boxes: dict[tuple[int, int], list[int]] = {}
    discarded: set[int] = set()
    introduced: list[int] = []
    evaluations = 0

    def pulls(arm: int, count: int) -> bool:
        nonlocal evaluations
        if evaluations + count > budget:
            return False
        for _ in range(count):
            x = float(sample(arm, len(values[arm])))
            if not math.isfinite(x):
                raise ValueError("B3 sample must be finite")
            values[arm].append(x)
            evaluations += 1
        return True

    def highest_base_level() -> int:
        occupied = [level for (level, deferment), members in boxes.items()
                    if deferment == 0 and members]
        return max(occupied, default=0)

    def max_deferment(level: int) -> int:
        return max((j for (l, j), members in boxes.items() if l == level and members), default=0)

    def members(level: int, deferment: int) -> list[int]:
        return boxes.setdefault((level, deferment), [])

    def rank(arms: list[int]) -> list[int]:
        return sorted(arms, key=lambda arm: (-sum(values[arm]) / len(values[arm]), arm))

    while evaluations < budget:
        max_level = highest_base_level()
        stopped = False
        for level in range(max_level, -1, -1):
            for deferment in range(max_deferment(level), -1, -1):
                box = members(level, deferment)
                promoted = members(level + 1, 0)
                shifted = members(level, deferment + 1)
                if len(box) != 3 or len(promoted) >= 3 or len(shifted) >= 3:
                    continue
                extra = math.ceil(_R0**level)
                if evaluations + extra > budget:
                    stopped = True
                    break
                best, median, worst = rank(box)
                if not pulls(best, extra):
                    stopped = True
                    break
                box.clear()
                promoted.append(best)
                shifted.append(median)
                discarded.add(worst)
            if stopped:
                break

        if stopped or evaluations >= budget:
            break

        if len(members(0, 0)) < 3:
            excluded = discarded.union(arm for group in boxes.values() for arm in group)
            unexamined = [arm for arm in range(arm_count) if arm not in excluded and not values[arm]]
            if unexamined:
                arm = rng.choice(unexamined)
                if not pulls(arm, 1):
                    break
                members(0, 0).append(arm)
                introduced.append(arm)
                continue

        # Algorithm 2's data-poor B3 exhausts unexamined arms. With a budget
        # below N, the base box can be incomplete when no pulls remain.
        break

    occupied_levels = [level for (level, deferment), group in boxes.items()
                       if deferment == 0 and group]
    if not occupied_levels:
        raise RuntimeError("B3 stopped without a recommendation candidate")
    terminal_level = max(occupied_levels)
    terminal = members(terminal_level, 0)
    choice = rank(terminal)[0]
    box_state = tuple(sorted((level, deferment, tuple(group))
                             for (level, deferment), group in boxes.items() if group))
    return BoxThirdingResult(choice, tuple(tuple(v) for v in values),
                             tuple(len(v) for v in values), box_state,
                             tuple(sorted(discarded)), evaluations, tuple(introduced))
