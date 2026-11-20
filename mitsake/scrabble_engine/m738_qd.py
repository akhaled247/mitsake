"""Deterministic MAP-Elites archive for M738 public-root discovery."""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Any, Iterable


RootId = tuple[int, int, int]
Descriptor = tuple[int, int, int, int]


def root_descriptor(
    *, bag_count: int, hidden_world_count: int, legal_play_count: int, board_occupancy: int
) -> Descriptor:
    """Map a preregistered eligible public root to one of 24 behavioral cells."""
    if bag_count not in (1, 2):
        raise ValueError("M738 roots require bag count exactly 1 or 2")
    if not 2 <= hidden_world_count <= 32:
        raise ValueError("M738 roots require 2..32 hidden worlds")
    if not 12 <= legal_play_count <= 120:
        raise ValueError("M738 roots require 12..120 legal plays")
    if board_occupancy < 0:
        raise ValueError("board occupancy cannot be negative")
    bag_band = bag_count - 1
    world_band = 0 if hidden_world_count <= 8 else 1
    if legal_play_count <= 32:
        branch_band = 0
    elif legal_play_count <= 64:
        branch_band = 1
    else:
        branch_band = 2
    occupancy_band = 0 if board_occupancy <= 35 else 1
    return bag_band, world_band, branch_band, occupancy_band


@dataclass(frozen=True, slots=True)
class RootCandidate:
    root_id: RootId
    descriptor: Descriptor
    pilot_regret: float
    public_state: Any

    def __post_init__(self) -> None:
        if len(self.root_id) != 3 or any(int(value) < 0 for value in self.root_id):
            raise ValueError("root_id must be a nonnegative (seed, game, turn) tuple")
        if (len(self.descriptor) != 4 or not 0 <= self.descriptor[0] < 2
                or not 0 <= self.descriptor[1] < 2
                or not 0 <= self.descriptor[2] < 3
                or not 0 <= self.descriptor[3] < 2):
            raise ValueError("descriptor is outside the registered 24-cell grid")
        if not math.isfinite(float(self.pilot_regret)) or self.pilot_regret < 0:
            raise ValueError("pilot regret must be finite and nonnegative")


class MAPElitesRootArchive:
    """Keep the best pilot-regret root per descriptor cell, with stable ties."""

    def __init__(self) -> None:
        self._cells: dict[Descriptor, RootCandidate] = {}

    @property
    def coverage(self) -> int:
        return len(self._cells)

    @property
    def cells(self) -> dict[Descriptor, RootCandidate]:
        return dict(self._cells)

    def offer(self, candidate: RootCandidate) -> bool:
        incumbent = self._cells.get(candidate.descriptor)
        if incumbent is None or (candidate.pilot_regret, tuple(-x for x in candidate.root_id)) > (
            incumbent.pilot_regret, tuple(-x for x in incumbent.root_id)
        ):
            self._cells[candidate.descriptor] = candidate
            return True
        return False

    def elites(self, *, minimum_cells: int = 16, maximum_cells: int = 24) -> tuple[RootCandidate, ...]:
        if not 1 <= minimum_cells <= maximum_cells:
            raise ValueError("invalid M738 occupied-cell gate")
        if self.coverage < minimum_cells:
            raise RuntimeError(f"M738 QD coverage gate failed: {self.coverage} < {minimum_cells}")
        ordered = sorted(self._cells.items())[:maximum_cells]
        return tuple(candidate for _, candidate in ordered)


def matched_random_controls(
    elites: Iterable[RootCandidate],
    candidates: Iterable[RootCandidate],
    *, seed: int = 7381901,
) -> tuple[RootCandidate, ...]:
    """Select one non-elite source root uniformly from each elite's descriptor cell."""
    rng = random.Random(int(seed))
    by_cell: dict[Descriptor, list[RootCandidate]] = {}
    for item in candidates:
        by_cell.setdefault(item.descriptor, []).append(item)
    controls: list[RootCandidate] = []
    seen: set[RootId] = set()
    for elite in sorted(elites, key=lambda item: item.descriptor):
        choices = sorted(
            (item for item in by_cell.get(elite.descriptor, ())
             if item.root_id != elite.root_id and item.root_id not in seen),
            key=lambda item: item.root_id,
        )
        if not choices:
            raise RuntimeError(f"M738 descriptor cell has no unmatched control: {elite.descriptor}")
        chosen = choices[rng.randrange(len(choices))]
        controls.append(chosen)
        seen.add(chosen.root_id)
    return tuple(controls)
