"""Compute-capped live adapter for M673's frozen minimax-regret selector."""
from __future__ import annotations

import random
import time
from collections import defaultdict
from collections.abc import Callable, Sequence

from .game import PublicView
from .moves import Move
from .robust_reply_diagnostic import M673_REPLY_MODELS, evaluate_reply_model_world
from .robust_reply_policy import RobustReplyDecision, minimax_regret_action
from .search_sampling import mix_seed
from .tiles import Tile


def choose_minimax_regret_reply(
    view: PublicView,
    moves: Sequence[Move],
    *,
    seed: int,
    decision_index: int,
    budget_ms: float,
    sampler: Callable[[dict[str, int], int, random.Random], list[Tile]],
    now: Callable[[], float] = time.perf_counter,
) -> tuple[Move, dict]:
    """Evaluate complete shared-world batches, discarding any incomplete batch.

    Every batch scores the same rack world for every action and reply model. The
    static-equity-ranked first legal action is the fail-safe until a complete
    batch exists. Candidate insertion order supplies the frozen tie order.
    """
    if not moves:
        raise ValueError("moves")
    if len(moves) > 12:
        raise ValueError("M673 reply selection is frozen to at most 12 root actions")
    if budget_ms <= 0:
        raise ValueError("budget_ms")
    action_ids = [repr(move.placement_key()) for move in moves]
    if len(set(action_ids)) != len(action_ids):
        raise ValueError("duplicate action support")

    started = now()
    deadline = started + budget_ms / 1000.0
    decision_rng = random.Random(mix_seed(seed, decision_index, 0x0695))
    accumulated: dict[str, dict[str, float]] = {
        model: defaultdict(float) for model in M673_REPLY_MODELS
    }
    completed_batches = 0
    attempted_calls = 0
    discarded_calls = 0
    max_call_seconds = 0.0
    overrun_seconds = 0.0
    selected = moves[0]
    selected_decision: RobustReplyDecision | None = None

    # Reserve 150 ms for the return path. The individual native call is not
    # preemptible, so the runtime gate must bound its observed tail as well.
    reserve_seconds = 0.150
    while now() + reserve_seconds < deadline:
        batch_started = now()
        rack = sampler(view.unseen, view.opponent_rack_size, decision_rng)
        staged: dict[str, dict[str, float]] = {
            model: {} for model in M673_REPLY_MODELS
        }
        batch_calls = 0
        complete = True
        for action_id, move in zip(action_ids, moves, strict=True):
            for model_index, model in enumerate(M673_REPLY_MODELS):
                if now() + reserve_seconds >= deadline:
                    complete = False
                    break
                call_started = now()
                value = evaluate_reply_model_world(
                    view,
                    move,
                    rack,
                    reply_model=model,
                    rng_seed=mix_seed(seed, decision_index, completed_batches, model_index),
                )
                call_elapsed = now() - call_started
                max_call_seconds = max(max_call_seconds, call_elapsed)
                if not isinstance(value, (float, int)):
                    raise TypeError("reply utility must be numeric")
                staged[model][action_id] = float(value)
                batch_calls += 1
                attempted_calls += 1
            if not complete:
                break
        if not complete:
            discarded_calls += batch_calls
            break

        for model in M673_REPLY_MODELS:
            for action_id in action_ids:
                accumulated[model][action_id] += staged[model][action_id]
        completed_batches += 1
        model_means = {
            model: {
                action_id: accumulated[model][action_id] / completed_batches
                for action_id in action_ids
            }
            for model in M673_REPLY_MODELS
        }
        selected_decision = minimax_regret_action(
            model_means,
            reference_model="max_score",
            tie_order=action_ids,
        )
        selected = moves[action_ids.index(selected_decision.action)]
        # Avoid spending the entire budget if round-to-round compute is volatile.
        batch_elapsed = now() - batch_started
        remaining = deadline - now()
        if completed_batches >= 1 and remaining < max(0.150, batch_elapsed * 1.25):
            break

    elapsed = now() - started
    overrun_seconds = max(0.0, elapsed - budget_ms / 1000.0)
    return selected, {
        "completed_batches": completed_batches,
        "actions_evaluated": len(moves),
        "attempted_model_world_calls": attempted_calls,
        "discarded_incomplete_batch_calls": discarded_calls,
        "max_native_call_ms": max_call_seconds * 1000.0,
        "elapsed_ms": elapsed * 1000.0,
        "deadline_overrun_ms": overrun_seconds * 1000.0,
        "fallback_used": completed_batches == 0,
        "action_id": repr(selected.placement_key()),
        "selected_action_id": None if selected_decision is None else selected_decision.action,
    }
