"""Exact finite-pool refill values for Scrabble decision diagnostics.

A pool can be the known bag or the public unseen multiset under a uniform
opponent-rack assumption. In the latter case a bag draw is marginally a
sample without replacement from unseen tiles. Exchanged tiles are returned
AFTER drawing, so they must not be added to that pool.

This is an experimental evaluation component, not a production move policy.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import comb, fsum, isfinite
from typing import Callable, Mapping, Sequence


@dataclass(frozen=True)
class RefillExpectation:
    value: float | None
    outcomes: int
    complete: bool


def exact_refill_expectation(
    kept: Sequence[str],
    pool: Mapping[str, int],
    draw_count: int,
    rack_value: Callable[[tuple[str, ...]], float],
    *,
    max_outcomes: int = 512,
) -> RefillExpectation:
    """Weight distinct refill multisets by physical-tile multiplicity.

    Enumerate before evaluating: an outcome cap causes zero value callbacks
    and returns value=None. No partial probability mass is renormalized.
    Callback input is a sorted rack of uppercase letters and '?' blanks.
    """
    if type(draw_count) is not int or draw_count < 0:
        raise ValueError('draw_count must be a nonnegative integer')
    if type(max_outcomes) is not int or max_outcomes < 1:
        raise ValueError('max_outcomes must be a positive integer')

    def token(tile):
        if tile != '?' and (len(tile) != 1 or not 'A' <= tile <= 'Z'):
            raise ValueError('rack and pool require uppercase A-Z or ?')
        return tile

    kept = tuple(sorted(token(t) for t in kept))
    if len(kept) + draw_count > 7:
        raise ValueError('refilled rack exceeds seven tiles')
    counts = Counter()
    for tile, count in pool.items():
        token(tile)
        if type(count) is not int or count < 0:
            raise ValueError('pool counts must be nonnegative integers')
        if count:
            counts[tile] = count
    if draw_count > sum(counts.values()):
        raise ValueError('draw exceeds pool size')
    faces = sorted(counts.items())
    suffix = [0] * (len(faces) + 1)
    for i in range(len(faces) - 1, -1, -1):
        suffix[i] = suffix[i+1] + faces[i][1]
    outcomes: list[tuple[tuple[str, ...], int]] = []

    def enumerate_draws(i, remaining, drawn, weight):
        if remaining == 0:
            outcomes.append((tuple(sorted(kept + drawn)), weight))
            return len(outcomes) <= max_outcomes
        if i == len(faces) or suffix[i] < remaining:
            return True
        face, available = faces[i]
        for n in range(max(0, remaining-suffix[i+1]), min(available, remaining)+1):
            if not enumerate_draws(i+1, remaining-n, drawn+(face,)*n, weight*comb(available,n)):
                return False
        return True

    if not enumerate_draws(0, draw_count, (), 1):
        return RefillExpectation(None, len(outcomes), False)
    denominator = comb(sum(counts.values()), draw_count)
    assert sum(weight for _, weight in outcomes) == denominator
    terms = []
    for rack, weight in outcomes:
        value = float(rack_value(rack))
        if not isfinite(value):
            raise ValueError('rack value must be finite')
        terms.append(value * (weight / denominator))
    return RefillExpectation(fsum(terms), len(outcomes), True)
