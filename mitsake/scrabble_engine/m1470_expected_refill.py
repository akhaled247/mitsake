"""M1470 opt-in expected-refill leave utility for depth-1 search.

Replaces the legacy partial-leave KLV2 term with its expected full-rack
counterpart after drawing replacement tiles from the residual bag. Explicit
install/restore only; defaults unchanged when not installed.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import random

from . import agents as _agents
from .evaluate import leave_value, remaining_letters

_INSTALLED = False
_ORIGINAL_TRIAL_VALUE = _agents._rollout_trial_value
_ORIGINAL_RUST_ELIGIBLE = _agents.SearchAgent._rust_rollout_eligible


def _token(tile) -> str:
    return "?" if tile.is_blank else tile.letter.upper()


def _expected_refill_leave(view, move, sampled, draws: int = 2) -> float:
    leave = remaining_letters(view.rack, move.placements)
    need = 7 - len(leave)
    if need <= 0 or view.bag_count <= 0:
        return leave_value(leave, lexicon_name=view.lexicon.name)
    bag = Counter({str(k): int(v) for k, v in view.unseen.items()})
    for tile in sampled:
        tok = _token(tile)
        if bag.get(tok, 0) <= 0:
            return leave_value(leave, lexicon_name=view.lexicon.name)
        bag[tok] -= 1
    available = sum(max(0, v) for v in bag.values())
    if available <= 0:
        return leave_value(leave, lexicon_name=view.lexicon.name)
    draw_n = min(need, available)
    material = "|".join([
        "".join(sorted(leave)),
        "".join(sorted(_token(t) for t in sampled)),
        f"{move.kind}:{getattr(move, 'placement_key', lambda: ())()}",
        ",".join(f"{k}:{bag[k]}" for k in sorted(bag)),
    ])
    seed = int.from_bytes(hashlib.sha256(material.encode("utf-8")).digest()[:8], "little")
    rng = random.Random(seed)
    total = 0.0
    for _ in range(draws):
        pool = Counter({k: v for k, v in bag.items() if v > 0})
        picked = []
        for _ in range(draw_n):
            total_tiles = sum(pool.values())
            if total_tiles <= 0:
                break
            keys = sorted(pool)
            weights = [pool[k] for k in keys]
            choice = rng.choices(keys, weights=weights, k=1)[0]
            picked.append(choice)
            pool[choice] -= 1
            if pool[choice] <= 0:
                del pool[choice]
        total += leave_value(leave + picked, lexicon_name=view.lexicon.name)
    return total / draws


def _patched_trial_value(view, move, after, sampled, **kwargs):
    original = _ORIGINAL_TRIAL_VALUE(view, move, after, sampled, **kwargs)
    if (
        kwargs.get("reply_eval") != "max_score"
        or kwargs.get("rollout_utility", "legacy") != "legacy"
        or move.kind != "play"
    ):
        return original
    current_leave = leave_value(
        remaining_letters(view.rack, move.placements),
        lexicon_name=view.lexicon.name,
    )
    expected = _expected_refill_leave(view, move, sampled)
    return original - current_leave + expected


def install_expected_refill_leave() -> None:
    global _INSTALLED
    if _INSTALLED:
        return
    _agents._rollout_trial_value = _patched_trial_value
    _agents.SearchAgent._rust_rollout_eligible = lambda self: False
    _INSTALLED = True


def restore_expected_refill_leave() -> None:
    global _INSTALLED
    if not _INSTALLED:
        return
    _agents._rollout_trial_value = _ORIGINAL_TRIAL_VALUE
    _agents.SearchAgent._rust_rollout_eligible = _ORIGINAL_RUST_ELIGIBLE
    _INSTALLED = False
