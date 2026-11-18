"""Exact rack-support bitsets for shared hidden-rack path traversal research."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True, slots=True)
class RackSupportIndex:
    """Bitset index for racks that can supply a growing tile-use multiset.

    Rack indices are bit positions. Consuming a natural letter and consuming a
    blank are distinct transitions, even when the blank represents that same
    letter on the board.
    """

    racks: tuple[tuple[str, ...], ...]
    all_racks_mask: int
    at_least_masks: Mapping[str, tuple[int, ...]]

    @classmethod
    def build(cls, racks: Iterable[Iterable[str]]) -> "RackSupportIndex":
        canonical = tuple(tuple(sorted(str(token) for token in rack)) for rack in racks)
        if not canonical:
            raise ValueError("rack support cannot be empty")
        if len(set(canonical)) != len(canonical):
            raise ValueError("rack support must not contain duplicate multisets")
        if any(token != "?" and (len(token) != 1 or not token.isalpha())
               for rack in canonical for token in rack):
            raise ValueError("rack tokens must be one letter or blank '?'")
        alphabet = sorted({token for rack in canonical for token in rack})
        max_count = max(map(len, canonical))
        masks: dict[str, tuple[int, ...]] = {}
        for token in alphabet:
            thresholds = [0] * (max_count + 1)
            thresholds[0] = (1 << len(canonical)) - 1
            for required in range(1, max_count + 1):
                mask = 0
                for index, rack in enumerate(canonical):
                    if rack.count(token) >= required:
                        mask |= 1 << index
                thresholds[required] = mask
            masks[token] = tuple(thresholds)
        return cls(canonical, (1 << len(canonical)) - 1, masks)

    def compatible_mask(self, required: Mapping[str, int]) -> int:
        """Return exactly racks containing every required physical tile token."""
        active = self.all_racks_mask
        for token, amount in required.items():
            if amount < 0:
                raise ValueError("required tile counts cannot be negative")
            if amount == 0:
                continue
            thresholds = self.at_least_masks.get(token)
            if thresholds is None or amount >= len(thresholds):
                return 0
            active &= thresholds[amount]
            if not active:
                return 0
        return active

    def advance(self, active_mask: int, token: str, used_count: int) -> int:
        """Filter a path frontier after consuming another exact rack token."""
        if used_count <= 0:
            raise ValueError("used_count must be positive")
        thresholds = self.at_least_masks.get(token)
        if thresholds is None or used_count >= len(thresholds):
            return 0
        return active_mask & thresholds[used_count]

    @staticmethod
    def indices(mask: int) -> tuple[int, ...]:
        """Decode active rack indices in increasing order."""
        if mask < 0:
            raise ValueError("support mask cannot be negative")
        indices = []
        while mask:
            least = mask & -mask
            indices.append(least.bit_length() - 1)
            mask ^= least
        return tuple(indices)


def naive_compatible_indices(
    racks: Iterable[Iterable[str]], required: Mapping[str, int]
) -> tuple[int, ...]:
    """Independent Counter oracle used by tests and diagnostics."""
    out = []
    for index, rack in enumerate(racks):
        available = Counter(rack)
        if all(amount >= 0 and available[token] >= amount
               for token, amount in required.items()):
            out.append(index)
    return tuple(out)
