"""Exact finite-support action-conditioned rack posterior for M676.

This diagnostic implementation is independent of the M675 search oracle and
is not wired into production agents.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from math import comb, prod
from typing import Mapping


@dataclass(frozen=True, slots=True)
class ExactRackBelief:
    """Normalized posterior over current opponent rack multisets."""

    probabilities: tuple[tuple[tuple[str, ...], Fraction], ...]
    prior_rack_worlds: int
    refill_branches: int
    action_supported_worlds: int
    effective_sample_size: float


def _submultisets(
    counts: Mapping[str, int], choose: int, *, max_worlds: int
) -> tuple[tuple[tuple[str, ...], Fraction], ...]:
    """Return all size-``choose`` multisets and their physical-subset masses."""
    tokens = tuple(sorted(counts))
    total = sum(counts.values())
    if not 0 <= choose <= total:
        raise ValueError("subset size is outside the available tile pool")
    denominator = comb(total, choose)
    selected: list[str] = []
    worlds: list[tuple[tuple[str, ...], Fraction]] = []

    def visit(index: int, remaining: int, multiplicity: int) -> None:
        if len(worlds) > max_worlds:
            raise OverflowError("exact rack support exceeded max_worlds")
        if index == len(tokens):
            if remaining == 0:
                worlds.append((tuple(selected), Fraction(multiplicity, denominator)))
            return
        token = tokens[index]
        for take in range(min(counts[token], remaining) + 1):
            selected.extend([token] * take)
            visit(index + 1, remaining - take, multiplicity * comb(counts[token], take))
            if take:
                del selected[-take:]

    visit(0, choose, 1)
    if sum((probability for _, probability in worlds), Fraction()) != 1:
        raise AssertionError("multiset subset probabilities do not sum to one")
    return tuple(worlds)


def exact_action_conditioned_belief(
    *,
    remaining_pool: Mapping[str, int],
    played: Mapping[str, int],
    old_rack_size: int,
    refill_count: int,
    action_likelihood: Mapping[tuple[str, ...], Fraction | float],
    max_worlds: int = 250_000,
) -> ExactRackBelief:
    """Enumerate every old-rack and refill branch, weighting by action choice.

    ``remaining_pool`` is the unseen multiset after removing the observer's
    known draw and the opponent's public played tiles. The residual old rack
    is drawn uniformly without replacement from this pool. After weighting
    each complete old rack by ``action_likelihood``, the opponent refills from
    the residual bag without replacement. Equal current racks are aggregated.
    The likelihood must be the probability of the exact observed legal action
    under a normalized policy for that old rack; missing keys mean zero.
    """
    pool = {str(tile): int(count) for tile, count in remaining_pool.items() if count}
    played_counts = {str(tile): int(count) for tile, count in played.items() if count}
    if max_worlds <= 0:
        raise ValueError("max_worlds must be positive")
    if any(count < 0 for count in pool.values()) or any(count < 0 for count in played_counts.values()):
        raise ValueError("tile counts cannot be negative")
    if old_rack_size < 0 or refill_count < 0:
        raise ValueError("rack and refill sizes cannot be negative")
    residual_rack_size = old_rack_size - sum(played_counts.values())
    if not 0 <= residual_rack_size <= sum(pool.values()):
        raise ValueError("observed play is incompatible with old rack/pool sizes")
    if refill_count > sum(pool.values()) - residual_rack_size:
        raise ValueError("refill exceeds the residual bag")

    old_residual_worlds = _submultisets(
        pool, residual_rack_size, max_worlds=max_worlds
    )
    mass: dict[tuple[str, ...], Fraction] = {}
    refill_branches = 0
    supported = 0
    for residual_rack, prior_probability in old_residual_worlds:
        old_rack = tuple(sorted((*residual_rack, *(
            tile for tile, count in played_counts.items() for _ in range(count)
        ))))
        raw_likelihood = action_likelihood.get(old_rack, Fraction())
        if isinstance(raw_likelihood, Fraction):
            likelihood = raw_likelihood
        else:
            numeric_likelihood = float(raw_likelihood)
            if not math.isfinite(numeric_likelihood):
                raise ValueError("action likelihood must be finite")
            likelihood = Fraction(str(numeric_likelihood))
        if likelihood < 0:
            raise ValueError("action likelihood cannot be negative")
        if likelihood == 0:
            continue
        if likelihood > 1:
            raise ValueError("action likelihood cannot exceed one")
        supported += 1

        residual_bag = Counter(pool)
        residual_bag.subtract(Counter(residual_rack))
        if any(count < 0 for count in residual_bag.values()):
            raise AssertionError("residual rack is not contained in pool")
        residual_bag += Counter()  # remove zero and negative entries
        draws = _submultisets(
            residual_bag, refill_count, max_worlds=max_worlds
        )
        refill_branches += len(draws)
        for refill, refill_probability in draws:
            current_rack = tuple(sorted((*residual_rack, *refill)))
            weight = prior_probability * likelihood * refill_probability
            mass[current_rack] = mass.get(current_rack, Fraction()) + weight

    evidence = sum(mass.values(), Fraction())
    if evidence <= 0:
        raise ValueError("observed action has zero probability under every hidden rack")
    posterior = tuple((rack, weight / evidence) for rack, weight in sorted(mass.items()))
    ess = 1.0 / sum(float(weight) ** 2 for _, weight in posterior)
    return ExactRackBelief(
        posterior, len(old_residual_worlds), refill_branches, supported, ess
    )


def normalized_tile_composition(
    belief: ExactRackBelief, *, rack_size: int
) -> dict[str, Fraction]:
    """Return posterior expected per-rack tile composition."""
    if rack_size <= 0:
        raise ValueError("rack_size must be positive")
    totals: Counter[str] = Counter()
    for rack, probability in belief.probabilities:
        if len(rack) != rack_size:
            raise ValueError("posterior rack has inconsistent size")
        for tile, count in Counter(rack).items():
            totals[tile] += probability * Fraction(count, rack_size)
    return dict(totals)


def exact_expected_current_composition(
    *,
    remaining_pool: Mapping[str, int],
    played: Mapping[str, int],
    old_rack_size: int,
    refill_count: int,
    action_likelihood: Mapping[tuple[str, ...], Fraction | float],
    max_worlds: int = 250_000,
    residual_worlds: tuple[tuple[tuple[str, ...], Fraction], ...] | None = None,
) -> tuple[dict[str, float], int, int]:
    """Return the exact posterior mean composition without enumerating refills.

    The action is conditioned on the pre-play rack. Its prior mass is therefore
    the full-rack physical-subset multiplicity from ``remaining_pool + played``;
    removing the observed play does not make residual racks uniformly drawn
    from the smaller pool. Conditional on each old rack, each refill tile's
    expectation is its hypergeometric mean.
    Linearity therefore gives the same current-rack composition as summing
    every refill multiset in ``exact_action_conditioned_belief`` while avoiding
    the refill branch expansion. The return values are composition, number of
    old-rack hypotheses, and number with positive action likelihood.
    """
    pool = {str(tile): int(count) for tile, count in remaining_pool.items() if count}
    played_counts = {str(tile): int(count) for tile, count in played.items() if count}
    if max_worlds <= 0:
        raise ValueError("max_worlds must be positive")
    if any(count < 0 for count in pool.values()) or any(count < 0 for count in played_counts.values()):
        raise ValueError("tile counts cannot be negative")
    if old_rack_size < 0 or refill_count < 0:
        raise ValueError("rack and refill sizes cannot be negative")
    residual_size = old_rack_size - sum(played_counts.values())
    if not 0 <= residual_size <= sum(pool.values()):
        raise ValueError("observed play is incompatible with old rack/pool sizes")
    pool_size = sum(pool.values())
    original_pool = Counter(pool)
    original_pool.update(played_counts)
    if any(played_counts[token] > original_pool[token] for token in played_counts):
        raise ValueError("observed play is outside the pre-play unseen pool")
    if refill_count > pool_size - residual_size:
        raise ValueError("refill exceeds the residual bag")
    current_size = residual_size + refill_count
    if current_size <= 0:
        raise ValueError("current opponent rack must be nonempty")

    worlds = residual_worlds or _submultisets(pool, residual_size, max_worlds=max_worlds)
    if len(worlds) > max_worlds:
        raise OverflowError("exact rack support exceeded max_worlds")
    weighted: list[tuple[Counter[str], float, float]] = []
    # Enumerate residuals from the post-play pool, but weight the complete
    # pre-play rack by its actual hypergeometric multiplicity from original_pool.
    for residual, _ in worlds:
        old_rack = tuple(sorted((
            *residual,
            *(tile for tile, count in played_counts.items() for _ in range(count)),
        )))
        raw = action_likelihood.get(old_rack, 0.0)
        likelihood = float(raw)
        if not math.isfinite(likelihood) or likelihood < 0.0 or likelihood > 1.0:
            raise ValueError("action likelihood must be finite and in [0, 1]")
        if likelihood == 0.0:
            continue
        residual_counts = Counter(residual)
        residual_bag = Counter(pool)
        residual_bag.subtract(residual_counts)
        if any(count < 0 for count in residual_bag.values()):
            raise AssertionError("residual rack is not contained in pool")
        residual_bag += Counter()
        full_rack = Counter(residual_counts)
        full_rack.update(played_counts)
        multiplicity = prod(comb(original_pool[token], count)
                           for token, count in full_rack.items())
        weight = float(multiplicity) * likelihood
        weighted.append((residual_counts, weight, float(sum(residual_bag.values()))))

    evidence = math.fsum(weight for _, weight, _ in weighted)
    if evidence <= 0.0:
        raise ValueError("observed action has zero probability under every hidden rack")

    totals: Counter[str] = Counter()
    for residual, weight, residual_bag_size in weighted:
        posterior_weight = weight / evidence
        for token, count in residual.items():
            totals[token] += posterior_weight * count
        if refill_count:
            if residual_bag_size <= 0:
                raise ValueError("refill requested from an empty residual bag")
            residual_bag = Counter(pool)
            residual_bag.subtract(residual)
            residual_bag += Counter()
            for token, count in residual_bag.items():
                totals[token] += posterior_weight * refill_count * count / residual_bag_size

    composition = {token: count / current_size for token, count in totals.items()}
    if not math.isclose(math.fsum(composition.values()), 1.0, rel_tol=0.0, abs_tol=1e-12):
        raise AssertionError("expected current-rack composition does not sum to one")
    return composition, len(worlds), len(weighted)
