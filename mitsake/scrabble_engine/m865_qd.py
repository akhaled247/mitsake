"""M865 root descriptors and seed-free-of-outcomes feasibility bookkeeping."""
from __future__ import annotations

from dataclasses import dataclass

Descriptor = tuple[int, int, int, int]
TARGET_CELLS = 16


def root_descriptor(*, bag_count: int, hidden_world_count: int,
                    legal_play_count: int, board_occupancy: int) -> Descriptor:
    if bag_count not in (1, 2):
        raise ValueError("M865 roots require bag count 1 or 2")
    if not 2 <= hidden_world_count <= 32:
        raise ValueError("M865 roots require 2..32 hidden worlds")
    if not 12 <= legal_play_count <= 120 or board_occupancy < 0:
        raise ValueError("M865 root complexity is outside registered bounds")
    branch = 0 if legal_play_count <= 32 else 1 if legal_play_count <= 64 else 2
    return (bag_count - 1, int(hidden_world_count > 8), branch,
            int(board_occupancy > 35))


@dataclass(frozen=True)
class Eligibility:
    eligible: bool
    descriptor: Descriptor | None
    reason: str


def check_eligibility(*, bag_count: int, rack_sizes: tuple[int, int],
                      hidden_world_count: int, legal_play_count: int,
                      board_occupancy: int) -> Eligibility:
    if bag_count not in (1, 2):
        return Eligibility(False, None, "bag_count")
    if rack_sizes != (7, 7):
        return Eligibility(False, None, "rack_sizes")
    if not 2 <= hidden_world_count <= 32:
        return Eligibility(False, None, "hidden_world_count")
    if not 12 <= legal_play_count <= 120:
        return Eligibility(False, None, "legal_play_count")
    return Eligibility(True, root_descriptor(
        bag_count=bag_count,
        hidden_world_count=hidden_world_count,
        legal_play_count=legal_play_count,
        board_occupancy=board_occupancy,
    ), "eligible")


def represented_both_partitions(cells_by_parity: dict[int, set[Descriptor]]) -> set[Descriptor]:
    if set(cells_by_parity) != {0, 1}:
        raise ValueError("both even and odd source partitions are required")
    return cells_by_parity[0] & cells_by_parity[1]


def feasibility_reached(cells_by_parity: dict[int, set[Descriptor]]) -> bool:
    return len(represented_both_partitions(cells_by_parity)) >= TARGET_CELLS


def event_record(seed: int, game_index: int, turn_index: int,
                 eligibility: Eligibility) -> dict:
    """Return metadata only; never serialize a root, rack, or action here."""
    return {
        "seed": int(seed),
        "game_index": int(game_index),
        "turn_index": int(turn_index),
        "eligible": bool(eligibility.eligible),
        "descriptor": list(eligibility.descriptor) if eligibility.descriptor else None,
        "reason": eligibility.reason,
    }
