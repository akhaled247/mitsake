"""Frozen RECOVERY-111 recovery-pricing constants and world estimator (default-off).

Estimates restricted time to a legal 25-point play under a disposal over
public worlds, exactly as frozen in RECOVERY111_TIER01_PREREG_2026-12-29.md
(screen-tool semantics): apply the action, intervening max-score replies,
then up to three own turns with static-equity disposal; stop at the first
turn whose legal maximum reaches 25 (censored 4); accumulate foregone
points max(0, 25 - own_actual_score) on failed turns including misses.
"""
from __future__ import annotations

SELECTION_WORLDS = 12
WORLD_SEED_BASE = 4249000001
RECOVERY_THRESHOLD = 25
WEAK_MAX = 20
RECOVERY_TURNS = 3


def foregone_one_world(view, move, world_seed: int, actor: int) -> float:
    from .native_bridge import native_best_play, native_max_play_score
    from .terminal_rollout import make_public_world, static_equity_continuation

    g = make_public_world(view, world_seed)
    g.apply(move)
    fore = 0.0
    for _t in (1, 2, 3):
        while not g.over and int(g.turn) != actor:
            pv = g.public_view()
            rep = native_best_play(pv.board, pv.rack, pv.lexicon).best
            if rep is None:
                rep = static_equity_continuation(g)
            g.apply(rep)
        if g.over:
            break
        pv = g.public_view()
        mx = int(native_max_play_score(pv.board, pv.rack, pv.lexicon).max_score)
        if mx >= RECOVERY_THRESHOLD:
            break
        mv = static_equity_continuation(g)
        score_t = int(mv.score) if mv.kind == "play" else 0
        fore += max(0.0, float(RECOVERY_THRESHOLD - score_t))
        g.apply(mv)
    return fore
