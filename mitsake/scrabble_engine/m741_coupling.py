"""Counter-based event keys for coupling stochastic Scrabble rollouts."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import TypeAlias

EventAtom: TypeAlias = str | int
EventKey: TypeAlias = tuple[EventAtom, ...]


def _encode_atom(value: EventAtom) -> bytes:
    if isinstance(value, bool):
        raise TypeError("boolean event-key atoms are ambiguous; use an integer")
    if isinstance(value, int):
        tag, payload = b"i", str(value).encode("ascii")
    elif isinstance(value, str):
        tag, payload = b"s", value.encode("utf-8")
    else:
        raise TypeError(f"unsupported event-key atom: {type(value).__name__}")
    return tag + len(payload).to_bytes(4, "big") + payload


def encode_event_key(key: EventKey) -> bytes:
    """Injectively encode a tuple of string/integer event labels."""
    if not isinstance(key, tuple) or not key:
        raise ValueError("event key must be a nonempty tuple")
    return len(key).to_bytes(4, "big") + b"".join(_encode_atom(atom) for atom in key)


@dataclass(frozen=True)
class EventKeyedRandom:
    """Stateless random variates keyed by stable public event identity.

    Root-action identity must be omitted from keys when the corresponding event
    should share randomness across counterfactual root actions. Include a world
    id, public ply, event kind, and event ordinal to separate unrelated events.
    """

    seed: int

    def __post_init__(self) -> None:
        if not 0 <= self.seed < 1 << 128:
            raise ValueError("seed must be an unsigned 128-bit integer")

    def _word(self, key: EventKey, counter: int) -> int:
        if counter < 0:
            raise ValueError("counter must be nonnegative")
        h = hashlib.blake2b(digest_size=16, key=self.seed.to_bytes(16, "big"))
        h.update(encode_event_key(key))
        h.update(counter.to_bytes(8, "big"))
        return int.from_bytes(h.digest(), "big")

    def randbelow(self, key: EventKey, upper: int) -> int:
        """Return a deterministic event-keyed integer in ``range(upper)``.

        Rejection sampling avoids modulo bias under the ideal uniform-word model.
        A repeated key intentionally returns the same value, independent of call
        order or other branches' random-number consumption.
        """
        if upper <= 0:
            raise ValueError("upper must be positive")
        if upper == 1:
            return 0
        space = 1 << 128
        limit = space - (space % upper)
        counter = 0
        while True:
            word = self._word(key, counter)
            if word < limit:
                return word % upper
            counter += 1

    def uniform53(self, key: EventKey) -> float:
        """Return a reproducible 53-bit uniform-grid variate in [0, 1)."""
        return (self._word(key, 0) >> 75) / float(1 << 53)


def fisher_yates(values: list[str], rng: EventKeyedRandom, *, world_id: int) -> list[str]:
    """Return a shuffled copy using world-keyed, index-keyed swap draws."""
    result = list(values)
    for index in range(len(result) - 1, 0, -1):
        other = rng.randbelow(("world", world_id, "tile_shuffle", index), index + 1)
        result[index], result[other] = result[other], result[index]
    return result
