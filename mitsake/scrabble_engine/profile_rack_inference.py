"""M697 exact low-bag rack enumeration and profile-conditioned likelihoods.

Research-only helpers. They retain a finite joint rack/style posterior and do
not change any production belief or agent defaults.
"""
from __future__ import annotations

import itertools
import math
from collections import Counter
from collections.abc import Mapping, Sequence

from .joint_policy_belief import marginal_log_weights, update_joint_log_posterior
from .tiles import LETTERS, Tile


def enumerate_physical_racks(
    unseen: Mapping[str, int], rack_size: int,
) -> tuple[tuple[tuple[Tile, ...], ...], tuple[float, ...]]:
    """Enumerate unique rack multisets with exact physical-subset priors."""
    if rack_size <= 0 or not unseen or any(int(count) < 0 for count in unseen.values()):
        raise ValueError("unseen pool and rack size must be positive")
    pool: list[str] = []
    for token, count in sorted(unseen.items()):
        if token != "?" and token not in LETTERS:
            raise ValueError(f"invalid tile token {token!r}")
        pool.extend([str(token)] * int(count))
    if len(pool) < rack_size:
        raise ValueError("unseen pool is smaller than the target rack")
    counts: Counter[tuple[str, ...]] = Counter(
        tuple(sorted(draw)) for draw in itertools.combinations(pool, rack_size)
    )
    total = math.comb(len(pool), rack_size)
    racks = tuple(
        tuple(Tile("?", True) if token == "?" else Tile(token) for token in key)
        for key in sorted(counts)
    )
    weights = tuple(counts[key] / total for key in sorted(counts))
    if abs(sum(weights) - 1.0) > 1e-12:
        raise AssertionError("physical rack prior did not normalize")
    return racks, weights


def contract_rack_support_for_move(
    racks: Sequence[Sequence[Tile]],
    rack_prior: Sequence[float],
    observed_move,
) -> tuple[tuple[tuple[Tile, ...], ...], tuple[float, ...]]:
    """Drop impossible racks using the physical tiles required by an observed play.

    Every dropped rack has exactly zero action likelihood. Renormalizing the
    remaining prior changes evidence by a constant but leaves the posterior
    unchanged, and can shrink expensive full-support likelihood evaluation.
    """
    if len(racks) != len(rack_prior) or not racks:
        raise ValueError("rack support and priors must be nonempty and aligned")
    if any(not math.isfinite(float(weight)) or float(weight) < 0.0 for weight in rack_prior):
        raise ValueError("rack priors must be finite and nonnegative")
    required = Counter("?" if placement.is_blank else placement.letter
                       for placement in observed_move.placements)
    if not required:
        raise ValueError("observed move must consume at least one physical tile")
    supported = []
    support_mass = 0.0
    for rack, weight in zip(racks, rack_prior):
        counts = Counter("?" if tile.is_blank else tile.letter for tile in rack)
        if required - counts:
            continue
        supported.append((tuple(rack), float(weight)))
        support_mass += float(weight)
    if support_mass <= 0.0:
        raise ValueError("observed move has no positive-prior rack support")
    return (tuple(item[0] for item in supported),
            tuple(item[1] / support_mass for item in supported))


def native_equity_softmax_likelihoods(
    board, racks: Sequence[Sequence[Tile]], observed_move, lexicon, temperatures: Sequence[float],
) -> tuple[tuple[float, ...], ...]:
    """Return rack-major full-legal-action likelihoods for each temperature."""
    from .native_bridge import (
        native_softmax_action_probabilities_shared_superrack_multi_temperature,
    )

    if not racks or not temperatures or any(not math.isfinite(float(t)) or float(t) <= 0
                                             for t in temperatures):
        raise ValueError("rack and positive finite temperature supports must be nonempty")
    values = native_softmax_action_probabilities_shared_superrack_multi_temperature(
        board, list(racks), observed_move, lexicon, tuple(float(t) for t in temperatures)
    )
    if len(values) != len(racks):
        raise AssertionError("native rack likelihood batch length mismatch")
    output = []
    for probabilities, legal_count in values:
        if (len(probabilities) != len(temperatures) or legal_count < 0
                or any(not math.isfinite(probability) or not 0.0 <= probability <= 1.0
                       for probability in probabilities)):
            raise AssertionError("native action probability/count is invalid")
        output.append(tuple(float(probability) for probability in probabilities))
    return tuple(output)


def infer_rack_tile_probabilities(
    racks: Sequence[Sequence[Tile]],
    rack_prior: Sequence[float],
    action_likelihoods: Sequence[Sequence[float]],
    style_prior: Sequence[float],
    rack_size: int,
) -> tuple[tuple[float, ...], tuple[float, ...], tuple[tuple[float, ...], ...], float]:
    """Return tile probabilities, style marginal, joint posterior, and log evidence."""
    if (not racks or len(racks) != len(rack_prior) or len(racks) != len(action_likelihoods)
            or rack_size <= 0 or any(len(rack) != rack_size for rack in racks)):
        raise ValueError("rack values, priors, likelihoods, and rack size must align")
    if any(not math.isfinite(float(p)) or float(p) <= 0.0 for p in rack_prior):
        raise ValueError("enumerated physical rack priors must be positive and finite")
    if abs(sum(float(p) for p in rack_prior) - 1.0) > 1e-10:
        raise ValueError("rack prior must be normalized")
    if any(not math.isfinite(float(p)) or float(p) <= 0.0 for p in style_prior):
        raise ValueError("style prior must be positive and finite")
    if abs(sum(float(p) for p in style_prior) - 1.0) > 1e-10:
        raise ValueError("style prior must be normalized")

    joint, evidence = update_joint_log_posterior(
        tuple(math.log(float(p)) for p in rack_prior),
        tuple(math.log(float(p)) for p in style_prior),
        tuple(tuple(math.log(float(p)) if p > 0.0 else -math.inf for p in row)
              for row in action_likelihoods),
    )
    rack_marginal, style_marginal = marginal_log_weights(joint)
    tile_probabilities = [0.0] * (len(LETTERS) + 1)
    for rack, log_weight in zip(racks, rack_marginal):
        weight = math.exp(log_weight)
        counts = Counter("?" if tile.is_blank else tile.letter for tile in rack)
        for index, token in enumerate((*LETTERS, "?")):
            tile_probabilities[index] += weight * counts[token] / rack_size
    if abs(sum(tile_probabilities) - 1.0) > 1e-10:
        raise AssertionError("rack composition marginal did not normalize")
    return tuple(tile_probabilities), tuple(math.exp(x) for x in style_marginal), joint, evidence
