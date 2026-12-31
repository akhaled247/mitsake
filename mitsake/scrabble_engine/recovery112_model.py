"""Frozen RECOVERY-112 joint duplicate-clearance pricing (default-off).

Retained-duplicate estimator over public worlds, exactly as frozen in
RECOVERY112_TIER01_PREREG_2026-12-29.md (screen-tool semantics): apply the
action, follow static-equity continuation for both seats, and sum the
duplicate excess (natural letters excluding S/E/blank) recorded at the
start of each of the next three own turns.
"""
from __future__ import annotations

from collections import Counter

SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4251000001
PENALTY = 3.0
EXCLUDED = frozenset({"S", "E", "?"})


def rack_tokens(rack) -> list[str]:
    return ["?" if t.is_blank else str(t.letter).upper() for t in rack]


def dup_excess(tokens) -> int:
    counts = Counter(t for t in tokens if t not in EXCLUDED)
    return int(sum(max(0, c - 1) for c in counts.values()))


def retained_one_world(view, move, world_seed: int, actor: int) -> float:
    from .terminal_rollout import make_public_world, static_equity_continuation

    game = make_public_world(view, world_seed)
    game.apply(move)
    recorded: list[int] = []
    guard = 0
    while len(recorded) < 3 and not game.over and guard < 40:
        if int(game.turn) != actor:
            game.apply(static_equity_continuation(game))
        else:
            toks = rack_tokens(game.racks[actor])
            recorded.append(dup_excess(toks))
            game.apply(static_equity_continuation(game))
        guard += 1
    return float(sum(recorded))
