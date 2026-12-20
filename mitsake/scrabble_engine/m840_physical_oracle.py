"""Independent physical-tile-index oracle for the M840 exchange posterior."""
from __future__ import annotations

import itertools
import math
import time
from collections import Counter
from fractions import Fraction
from typing import Mapping

from .m840_latent_exchange_policy import (
    TYPES,
    TYPE_PRIOR,
    action_probability,
)


def _remove_action(rack_ids: tuple[int, ...], faces: tuple[str, ...], action: tuple[str, ...]):
    needed = Counter(action)
    returned = []
    kept = []
    for tile_id in rack_ids:
        face = faces[tile_id]
        if needed[face]:
            needed[face] -= 1
            returned.append(tile_id)
        else:
            kept.append(tile_id)
    if any(needed.values()):
        return None
    return tuple(kept), tuple(returned)


def physical_instance_posterior(
    unseen: Mapping[str, int],
    rack_size: int,
    observed: tuple[tuple[str, ...], ...],
    *,
    persistent_type: bool,
    deadline: float | None = None,
):
    """Enumerate physical tile identities at every rack and redraw boundary."""
    faces = tuple(face for face, count in sorted(unseen.items()) for _ in range(int(count)))
    if len(faces) - rack_size < 7:
        raise ValueError("M840 physical oracle requires an exchange-legal bag")
    evidence = tuple(tuple(sorted(action)) for action in observed)
    rack_prior_denominator = math.comb(len(faces), rack_size)
    joint: dict[tuple[str, tuple[str, ...]], Fraction] = {}
    rack_mass: dict[tuple[str, ...], Fraction] = {}
    for rack_ids in itertools.combinations(range(len(faces)), rack_size):
        if deadline is not None and time.perf_counter() > deadline:
            raise TimeoutError("M840 physical-instance oracle exceeded its deadline")
        rack = tuple(faces[i] for i in rack_ids)
        bag_ids = tuple(i for i in range(len(faces)) if i not in set(rack_ids))
        for type1 in TYPES:
            selected1 = _remove_action(rack_ids, faces, evidence[0])
            if selected1 is None:
                continue
            keep1, returned1 = selected1
            likelihood1 = action_probability(rack, evidence[0], type1)
            if not likelihood1:
                continue
            # Scrabble draws before returning exchanged tiles.
            exchange_bag1 = bag_ids
            branch1 = Fraction(1, rack_prior_denominator) * TYPE_PRIOR * likelihood1
            for draw_ids in itertools.combinations(exchange_bag1, len(evidence[0])):
                draw_set = set(draw_ids)
                rack1_ids = tuple((*keep1, *draw_ids))
                rack1 = tuple(sorted(faces[i] for i in rack1_ids))
                draw_probability1 = Fraction(
                    1, math.comb(len(exchange_bag1), len(evidence[0]))
                )
                first_weight = branch1 * draw_probability1
                if len(evidence) == 1:
                    if persistent_type:
                        key = (type1, rack1)
                        joint[key] = joint.get(key, Fraction(0)) + first_weight
                    else:
                        rack_mass[rack1] = rack_mass.get(rack1, Fraction(0)) + first_weight
                    continue

                bag1_ids = tuple(
                    i for i in exchange_bag1 if i not in draw_set
                ) + returned1
                second_types = ((type1, Fraction(1)),) if persistent_type else tuple(
                    (type2, TYPE_PRIOR) for type2 in TYPES
                )
                for type2, type2_prior in second_types:
                    selected2 = _remove_action(rack1_ids, faces, evidence[1])
                    if selected2 is None:
                        continue
                    keep2, returned2 = selected2
                    likelihood2 = action_probability(rack1, evidence[1], type2)
                    if not likelihood2:
                        continue
                    exchange_bag2 = bag1_ids
                    branch2 = first_weight * type2_prior * likelihood2
                    draw_probability2 = Fraction(
                        1, math.comb(len(exchange_bag2), len(evidence[1]))
                    )
                    for draw2_ids in itertools.combinations(
                        exchange_bag2, len(evidence[1])
                    ):
                        rack2 = tuple(sorted(faces[i] for i in (*keep2, *draw2_ids)))
                        weight = branch2 * draw_probability2
                        if persistent_type:
                            key = (type1, rack2)
                            joint[key] = joint.get(key, Fraction(0)) + weight
                        else:
                            rack_mass[rack2] = rack_mass.get(rack2, Fraction(0)) + weight
    mass = sum(joint.values(), Fraction(0)) if persistent_type else sum(
        rack_mass.values(), Fraction(0)
    )
    if mass <= 0:
        raise ValueError("physical oracle observed sequence has zero probability")
    source = joint if persistent_type else rack_mass
    return {key: probability / mass for key, probability in source.items()}, mass
