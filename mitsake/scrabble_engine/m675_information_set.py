"""Exact hidden rack/bag partitions for the M675 diagnostic only."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import comb
from typing import Mapping


@dataclass(frozen=True, slots=True)
class HiddenWorld:
    """One opponent-rack / bag split and its exact prior probability."""

    opponent_rack: tuple[str, ...]
    bag: tuple[str, ...]
    probability: Fraction


def enumerate_hidden_worlds(
    unseen: Mapping[str, int], *, opponent_rack_size: int, bag_count: int
) -> tuple[HiddenWorld, ...]:
    """Enumerate multiset splits with hypergeometric physical-tile weights.

    Letter tokens are tile identities for the unseen multiset; ``?`` denotes
    blanks. Distinct physical tiles with the same token contribute binomial
    multiplicity. The rack is a uniformly selected subset of the combined
    unseen tiles, and the remaining tiles form the bag.
    """
    counts = {str(tile): int(count) for tile, count in unseen.items() if count}
    if any(count < 0 for count in counts.values()):
        raise ValueError("unseen tile counts cannot be negative")
    if opponent_rack_size < 0 or bag_count < 0:
        raise ValueError("rack and bag sizes cannot be negative")
    total = sum(counts.values())
    if total != opponent_rack_size + bag_count:
        raise ValueError("unseen total must equal opponent rack plus bag")
    if not 0 <= opponent_rack_size <= total:
        raise ValueError("opponent rack size is outside unseen support")

    tokens = sorted(counts)
    selected: list[str] = []
    worlds: list[HiddenWorld] = []
    denominator = comb(total, opponent_rack_size)

    def visit(index: int, remaining: int, multiplicity: int) -> None:
        if index == len(tokens):
            if remaining:
                return
            rack_counts = {token: selected.count(token) for token in tokens}
            rack = tuple(token for token in tokens for _ in range(rack_counts[token]))
            bag = tuple(
                token
                for token in tokens
                for _ in range(counts[token] - rack_counts[token])
            )
            worlds.append(HiddenWorld(rack, bag, Fraction(multiplicity, denominator)))
            return

        token = tokens[index]
        maximum = min(counts[token], remaining)
        for take in range(maximum + 1):
            selected.extend([token] * take)
            visit(index + 1, remaining - take, multiplicity * comb(counts[token], take))
            if take:
                del selected[-take:]

    visit(0, opponent_rack_size, 1)
    if sum((world.probability for world in worlds), Fraction()) != 1:
        raise AssertionError("hidden-world probabilities do not sum to one")
    return tuple(worlds)


def public_observation_key(
    *,
    board_tokens: tuple[tuple[str | None, ...], ...],
    scores: tuple[int, int],
    player: int,
    rack_tokens: tuple[str, ...],
    bag_count: int,
    consecutive_zeros: int,
    public_history: tuple[tuple[str, int], ...],
) -> tuple:
    """Canonical root information-state key; hidden rack/bag are excluded."""
    return (
        board_tokens,
        scores,
        player,
        tuple(sorted(rack_tokens)),
        bag_count,
        consecutive_zeros,
        public_history,
    )
