"""M740 development/heldout MAP-Elites and hard-quota source protocol."""
from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Any, Iterable


RootId = tuple[int, int, int]
Descriptor = tuple[int, int, int, int]
PER_BAG_QUOTA = 40
DEVELOPMENT_PER_BAG = 20
FORBIDDEN_KEYS = {
    "opponent_rack", "opponent_rack_before", "hidden_rack", "hidden_racks",
    "ordered_bag", "bag_order", "private_bag",
}


def root_descriptor(*, bag_count: int, hidden_world_count: int,
                    legal_play_count: int, board_occupancy: int) -> Descriptor:
    if bag_count not in (1, 2):
        raise ValueError("M740 roots require exact bag count 1 or 2")
    if not 2 <= hidden_world_count <= 32:
        raise ValueError("M740 roots require 2..32 hidden worlds")
    if not 12 <= legal_play_count <= 120 or board_occupancy < 0:
        raise ValueError("M740 root complexity is outside preregistered bounds")
    if legal_play_count <= 32:
        branch = 0
    elif legal_play_count <= 64:
        branch = 1
    else:
        branch = 2
    return (bag_count - 1, int(hidden_world_count > 8), branch,
            int(board_occupancy > 35))


def _check_public(value: Any) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).lower() in FORBIDDEN_KEYS:
                raise ValueError(f"private-information field is forbidden: {key}")
            _check_public(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            _check_public(child)


@dataclass(frozen=True, slots=True)
class RootCandidate:
    root_id: RootId
    descriptor: Descriptor
    split: str
    pilot_regret: float | None
    public_state: Any

    def __post_init__(self) -> None:
        if len(self.root_id) != 3 or any(int(x) < 0 for x in self.root_id):
            raise ValueError("root ID must be nonnegative (seed, game, turn)")
        if self.split not in ("development", "heldout"):
            raise ValueError("split must be development or heldout")
        if self.pilot_regret is not None and (
            not math.isfinite(float(self.pilot_regret)) or float(self.pilot_regret) < 0
        ):
            raise ValueError("pilot regret must be finite and nonnegative")
        if self.split == "heldout" and self.pilot_regret is not None:
            raise ValueError("heldout candidates cannot contain pilot values")
        if (len(self.descriptor) != 4 or not 0 <= self.descriptor[0] < 2
                or not 0 <= self.descriptor[1] < 2 or not 0 <= self.descriptor[2] < 3
                or not 0 <= self.descriptor[3] < 2):
            raise ValueError("descriptor is outside the fixed 24-cell grid")
        _check_public(self.public_state)


class QuotaBoundedCapture:
    """Capture exactly 20 dev then 20 heldout roots per bag, never over quota."""

    def __init__(self) -> None:
        self._counts = {1: 0, 2: 0}
        self._roots: list[RootCandidate] = []
        self._ids: set[RootId] = set()

    @property
    def counts(self) -> dict[int, int]:
        return dict(self._counts)

    @property
    def complete(self) -> bool:
        return self._counts == {1: PER_BAG_QUOTA, 2: PER_BAG_QUOTA}

    @property
    def roots(self) -> tuple[RootCandidate, ...]:
        return tuple(self._roots)

    def offer(self, *, root_id: RootId, bag_count: int, descriptor: Descriptor,
              public_state: Any) -> str:
        if self.complete:
            return "STOP_COMPLETE"
        if bag_count not in self._counts:
            return "REJECT_INVALID_STRATUM"
        if descriptor[0] != bag_count - 1:
            raise ValueError("descriptor bag band does not match source stratum")
        current = self._counts[bag_count]
        if current >= PER_BAG_QUOTA:
            return "SKIP_STRATUM_FULL"
        if root_id in self._ids:
            raise ValueError("duplicate root identity")
        split = "development" if current < DEVELOPMENT_PER_BAG else "heldout"
        candidate = RootCandidate(root_id, descriptor, split, None, public_state)
        self._roots.append(candidate)
        self._ids.add(root_id)
        self._counts[bag_count] += 1
        if self._counts[bag_count] > PER_BAG_QUOTA:
            raise AssertionError("quota invariant violated")
        return "CAPTURED_" + split.upper()


class MAPElitesArchive:
    """Retain highest pilot-regret development root in each descriptor cell."""

    def __init__(self) -> None:
        self._cells: dict[Descriptor, RootCandidate] = {}

    @property
    def cells(self) -> dict[Descriptor, RootCandidate]:
        return dict(self._cells)

    def offer(self, candidate: RootCandidate) -> bool:
        if candidate.split != "development" or candidate.pilot_regret is None:
            raise ValueError("MAP-Elites accepts development roots with pilot values only")
        incumbent = self._cells.get(candidate.descriptor)
        if incumbent is None or (
            float(candidate.pilot_regret), tuple(-x for x in candidate.root_id)
        ) > (
            float(incumbent.pilot_regret), tuple(-x for x in incumbent.root_id)
        ):
            self._cells[candidate.descriptor] = candidate
            return True
        return False


def select_heldout_pairs(
    archive: MAPElitesArchive,
    heldout: Iterable[RootCandidate],
    *, minimum_cells: int = 16, maximum_cells: int = 24,
    seed: int = 7401901,
) -> tuple[tuple[RootCandidate, RootCandidate], ...]:
    if not 1 <= minimum_cells <= maximum_cells <= 24:
        raise ValueError("invalid M740 paired-cell bounds")
    controls_by_cell: dict[Descriptor, list[RootCandidate]] = {}
    for candidate in heldout:
        if candidate.split != "heldout" or candidate.pilot_regret is not None:
            raise ValueError("heldout controls cannot carry pilot values")
        controls_by_cell.setdefault(candidate.descriptor, []).append(candidate)
    eligible_cells = sorted(
        cell for cell in archive.cells if controls_by_cell.get(cell)
    )
    if len(eligible_cells) < minimum_cells:
        raise RuntimeError(f"M740 paired descriptor coverage failed: {len(eligible_cells)}")
    rng = random.Random(int(seed))
    pairs = []
    used_controls: set[RootId] = set()
    for cell in eligible_cells[:maximum_cells]:
        elite = archive.cells[cell]
        choices = sorted(
            (item for item in controls_by_cell[cell] if item.root_id not in used_controls),
            key=lambda item: item.root_id,
        )
        if not choices:
            raise RuntimeError(f"M740 heldout cell has no unused control: {cell}")
        control = choices[rng.randrange(len(choices))]
        used_controls.add(control.root_id)
        pairs.append((elite, control))
    return tuple(pairs)
