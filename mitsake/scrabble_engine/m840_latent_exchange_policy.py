"""Exact research posterior for a persistent latent exchange-policy type."""
from __future__ import annotations

import itertools
import math
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Mapping


TYPES = ("DIVERSITY", "PAIR_RETENTION")
TYPE_PRIOR = Fraction(1, 2)
LAPSE = Fraction(1, 4)
MAX_EXCHANGE = 3


@dataclass(frozen=True, slots=True)
class RackPosterior:
    rack_probabilities: tuple[tuple[tuple[str, ...], Fraction], ...]
    type_rack_probabilities: tuple[tuple[str, tuple[str, ...], Fraction], ...]
    evidence_probability: Fraction


def _check_deadline(deadline: float | None) -> None:
    if deadline is not None and time.perf_counter() > deadline:
        raise TimeoutError("M840 exact posterior exceeded its wall deadline")


def _rack_multisets(counts: Mapping[str, int], size: int):
    faces = tuple(sorted(face for face, n in counts.items() if n))
    selected: list[str] = []

    def visit(index: int, left: int, physical_ways: int):
        if index == len(faces):
            if left == 0:
                yield tuple(selected), physical_ways
            return
        face = faces[index]
        for take in range(min(int(counts[face]), left) + 1):
            selected.extend([face] * take)
            yield from visit(
                index + 1,
                left - take,
                physical_ways * math.comb(int(counts[face]), take),
            )
            if take:
                del selected[-take:]

    yield from visit(0, size, 1)


def exchange_actions(rack: Iterable[str], max_size: int = MAX_EXCHANGE) -> tuple[tuple[str, ...], ...]:
    counts = Counter(rack)
    faces = tuple(sorted(counts))
    selected: list[str] = []
    actions = []

    def visit(index: int, left: int):
        if index == len(faces):
            if selected:
                actions.append(tuple(selected))
            return
        face = faces[index]
        for take in range(min(counts[face], max_size - left) + 1):
            selected.extend([face] * take)
            visit(index + 1, left + take)
            if take:
                del selected[-take:]

    if max_size < 1:
        return ()
    visit(0, 0)
    return tuple(sorted(set(actions)))


def preferred_action(rack: Iterable[str], policy_type: str) -> tuple[str, ...]:
    if policy_type not in TYPES:
        raise ValueError(f"unknown M840 policy type {policy_type!r}")
    rack_counts = Counter(rack)
    candidates = exchange_actions(rack)
    if not candidates:
        raise ValueError("M840 exchange policy requires a nonempty rack")

    def key(action: tuple[str, ...]):
        kept = rack_counts - Counter(action)
        retained = sum(kept.values())
        if policy_type == "DIVERSITY":
            objective = len(kept)
        else:
            objective = sum(math.comb(count, 2) for count in kept.values() if count >= 2)
        return (-objective, -retained, action)

    return min(candidates, key=key)


def action_probability(rack: Iterable[str], action: Iterable[str], policy_type: str) -> Fraction:
    rack_tuple = tuple(sorted(rack))
    action_tuple = tuple(sorted(action))
    actions = exchange_actions(rack_tuple)
    if action_tuple not in actions:
        return Fraction(0)
    uniform = Fraction(1, len(actions))
    return LAPSE * uniform + (1 - LAPSE if action_tuple == preferred_action(rack_tuple, policy_type) else 0)


def _draw_multisets(bag: Counter[str], size: int):
    total = sum(bag.values())
    if not 0 <= size <= total:
        return
    denominator = math.comb(total, size)
    for drawn, ways in _rack_multisets(bag, size):
        yield drawn, Fraction(ways, denominator)


def _normalize_joint(mass: Mapping[tuple[str, tuple[str, ...]], Fraction]) -> RackPosterior:
    evidence = sum(mass.values(), Fraction(0))
    if evidence <= 0:
        raise ValueError("observed exchange sequence has zero probability")
    joint = tuple(
        (policy_type, rack, probability / evidence)
        for (policy_type, rack), probability in sorted(mass.items())
        if probability
    )
    rack_mass: dict[tuple[str, ...], Fraction] = {}
    for _, rack, probability in joint:
        rack_mass[rack] = rack_mass.get(rack, Fraction(0)) + probability
    return RackPosterior(
        tuple(sorted(rack_mass.items())), joint, evidence
    )


def _normalize_racks(mass: Mapping[tuple[str, ...], Fraction]) -> RackPosterior:
    evidence = sum(mass.values(), Fraction(0))
    if evidence <= 0:
        raise ValueError("observed exchange sequence has zero probability")
    racks = tuple(
        (rack, probability / evidence)
        for rack, probability in sorted(mass.items())
        if probability
    )
    return RackPosterior(racks, (), evidence)


def exchange_sequence_posterior(
    unseen: Mapping[str, int],
    rack_size: int,
    observed: tuple[tuple[str, ...], ...],
    *,
    persistent_type: bool = True,
    deadline: float | None = None,
) -> RackPosterior:
    """Condition on one or two exchanges, marginalizing exact redraw chance.

    The public unseen multiset is invariant when only this player's exchanges
    and redraws intervene. Returned masses are exact rational probabilities.
    """
    pool = Counter({str(face): int(count) for face, count in unseen.items() if count})
    if any(n < 0 for n in pool.values()) or not 0 < rack_size <= sum(pool.values()):
        raise ValueError("invalid M840 unseen multiset or rack size")
    if not 1 <= len(observed) <= 2:
        raise ValueError("M840 supports one- or two-exchange evidence")
    evidence = tuple(tuple(sorted(action)) for action in observed)
    if any(not action or len(action) > MAX_EXCHANGE for action in evidence):
        raise ValueError("observed exchange is empty or exceeds the registered maximum")
    total = sum(pool.values())
    bag_size = total - rack_size
    if bag_size < 7:
        raise ValueError("M840 exchange requires at least seven bag tiles")
    rack_denominator = math.comb(total, rack_size)
    persistent_mass: dict[tuple[str, tuple[str, ...]], Fraction] = {}
    reset_mass: dict[tuple[str, ...], Fraction] = {}

    for rack, physical_ways in _rack_multisets(pool, rack_size):
        _check_deadline(deadline)
        old = Counter(rack)
        prior_rack = Fraction(physical_ways, rack_denominator)
        bag_before = pool - old
        for type1 in TYPES:
            prior = prior_rack * TYPE_PRIOR
            likelihood1 = action_probability(rack, evidence[0], type1)
            if not likelihood1:
                continue
            kept = old - Counter(evidence[0])
            if any(n < 0 for n in kept.values()):
                continue
            for draw1, draw1_probability in _draw_multisets(
                bag_before, len(evidence[0])
            ):
                rack1 = tuple(sorted((*kept.elements(), *draw1)))
                branch1 = prior * likelihood1 * draw1_probability
                if len(evidence) == 1:
                    if persistent_type:
                        key = (type1, rack1)
                        persistent_mass[key] = persistent_mass.get(key, Fraction(0)) + branch1
                    else:
                        reset_mass[rack1] = reset_mass.get(rack1, Fraction(0)) + branch1
                    continue

                types2 = ((type1, Fraction(1)),) if persistent_type else tuple(
                    (type2, TYPE_PRIOR) for type2 in TYPES
                )
                for type2, type2_probability in types2:
                    likelihood2 = action_probability(rack1, evidence[1], type2)
                    if not likelihood2:
                        continue
                    rack1_counts = Counter(rack1)
                    # Draw from the bag before this exchange's returned tiles
                    # are added. The public unseen pool is invariant.
                    bag2 = pool - rack1_counts
                    kept2 = rack1_counts - Counter(evidence[1])
                    if any(n < 0 for n in kept2.values()):
                        continue
                    for draw2, draw2_probability in _draw_multisets(
                        bag2, len(evidence[1])
                    ):
                        rack2 = tuple(sorted((*kept2.elements(), *draw2)))
                        branch2 = branch1 * type2_probability * likelihood2 * draw2_probability
                        if persistent_type:
                            key = (type1, rack2)
                            persistent_mass[key] = persistent_mass.get(key, Fraction(0)) + branch2
                        else:
                            reset_mass[rack2] = reset_mass.get(rack2, Fraction(0)) + branch2
        _check_deadline(deadline)

    return _normalize_joint(persistent_mass) if persistent_type else _normalize_racks(reset_mass)


def rack_brier(posterior: RackPosterior, actual_rack: Iterable[str]) -> Fraction:
    actual = tuple(sorted(actual_rack))
    probabilities = dict(posterior.rack_probabilities)
    support = set(probabilities) | {actual}
    return sum(
        (probabilities.get(rack, Fraction(0)) - int(rack == actual)) ** 2
        for rack in support
    )


def type_probability(posterior: RackPosterior, policy_type: str) -> Fraction:
    return sum(
        (probability for kind, _, probability in posterior.type_rack_probabilities
         if kind == policy_type),
        Fraction(0),
    )

