"""Decision-local opponent-rack sampling for SearchAgent (EX-016).

Sampling uses explicit seeds derived from the agent search seed and a decision
counter. It does not use Python's salted ``hash()`` and does not touch game-level
RNG or the agent's legacy ``self.rng`` stream.
"""

from __future__ import annotations

import hashlib
import random
from typing import TYPE_CHECKING

from .tiles import Tile

if TYPE_CHECKING:
    from .moves import Move


def mix_seed(*parts: int) -> int:
    """Deterministic 31-bit seed from integer parts (splitmix-style fold)."""
    state = 0x9E3779B97F4A7C15
    mask = (1 << 64) - 1
    for part in parts:
        state = (state ^ (int(part) & mask)) & mask
        state = (state * 0xBF58476D1CE4E5B9) & mask
        state = (state ^ (state >> 27)) & mask
        state = (state * 0x94D049BB133111EB) & mask
        state = (state ^ (state >> 31)) & mask
    return int(state % (2**31 - 1))


def decision_sampling_seed(search_seed: int, decision_index: int) -> int:
    return mix_seed(search_seed, decision_index, 0xE016)


def stable_candidate_id(move: Move) -> int:
    """Stable integer id for a root candidate move (evaluation-order independent)."""
    from .evaluate import tie_key

    digest = hashlib.sha256(repr(tie_key(move)).encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big", signed=False) % (2**31 - 1)


def sample_opponent_rack(unseen: dict[str, int], size: int, rng: random.Random) -> list[Tile]:
    """Draw ``size`` tiles uniformly from the unseen multiset without replacement."""
    pool: list[str] = []
    for letter, count in sorted(unseen.items()):
        pool.extend([letter] * count)
    if size > len(pool):
        raise ValueError(f"cannot sample {size} tiles from pool of {len(pool)}")
    if size < 0:
        raise ValueError(size)
    rng.shuffle(pool)
    chosen = pool[:size]
    tiles: list[Tile] = []
    for letter in chosen:
        if letter == "?":
            tiles.append(Tile("?", True))
        else:
            tiles.append(Tile(letter, False))
    return tiles


def paired_trial_racks(
    unseen: dict[str, int],
    opponent_rack_size: int,
    trials: int,
    decision_seed: int,
) -> list[list[Tile]]:
    """Common racks per trial index across all candidates (CRN)."""
    racks: list[list[Tile]] = []
    for trial_index in range(trials):
        rng = random.Random(mix_seed(decision_seed, 1, trial_index))
        racks.append(sample_opponent_rack(unseen, opponent_rack_size, rng))
    return racks


def independent_candidate_trial_rack(
    unseen: dict[str, int],
    opponent_rack_size: int,
    decision_seed: int,
    candidate_id: int,
    trial_index: int,
) -> list[Tile]:
    """One opponent rack for a single (candidate, trial) pair (isolated control)."""
    rng = random.Random(mix_seed(decision_seed, 2, candidate_id, trial_index))
    return sample_opponent_rack(unseen, opponent_rack_size, rng)


def multiset_legal_sample(unseen: dict[str, int], sampled: list[Tile]) -> bool:
    """True if ``sampled`` is a sub-multiset of ``unseen``."""
    need: dict[str, int] = {}
    for tile in sampled:
        key = "?" if tile.is_blank else tile.letter
        need[key] = need.get(key, 0) + 1
    for letter, count in need.items():
        if unseen.get(letter, 0) < count:
            return False
    return True
