"""Deterministic seed-free synthetic cases for the frozen M745 study."""
from __future__ import annotations

import numpy as np

from .m742_subgame import Chance, Decision, Node, Terminal


def make_case(index: int) -> Node:
    if not 0 <= index < 120:
        raise ValueError("M745 case index must be in [0, 119]")
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([74501, index])))
    sparse = index < 60
    depth_limit = int(rng.integers(2, 5))
    branching = 2 if sparse else int(rng.integers(2, 5))
    chance_count = int(rng.integers(2, 4))
    probs = np.full(chance_count, 1.0 / chance_count)

    def expand(depth: int, history: tuple[int, ...], world: int) -> Node:
        if depth == depth_limit:
            if sparse:
                target = tuple(0 for _ in range(depth_limit))
                payoff = (8.0 if history == target else -1.0) + float(world) * 0.125
            else:
                payoff = float(rng.integers(-10, 11))
            return Terminal(payoff)
        player = depth % 2
        actions = []
        for action in range(branching):
            actions.append((action, expand(depth + 1, history + (action,), world)))
        # Same public history across chance worlds means identical information sets.
        return Decision(player, (player, depth, history), tuple(actions))

    return Chance(tuple(
        (float(prob), expand(0, (), world))
        for world, prob in enumerate(probs)
    ))
