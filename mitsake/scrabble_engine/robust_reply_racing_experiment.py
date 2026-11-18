"""M674 equal-call fixed-versus-adaptive regret experiment."""

from __future__ import annotations

import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from . import robust_reply_experiment as m673
from .evaluate import equity
from .lexicon import Lexicon, default_lexicon_path, get_cached_lexicon
from .moves import generate_plays, tie_key
from .native_bridge import _ensure_trie
from .robust_reply_diagnostic import M673_REPLY_MODELS, evaluate_reply_model_world
from .robust_reply_racing import regret_bound_racing_from_evaluator

CONTROL_WORLDS = 32
TREATMENT_BLOCKS = 384
PILOT_WORLDS = 8
REFERENCE_WORLDS = 256
_LEXICON: Lexicon | None = None


def initialize_worker(lexicon_path: str | None = None) -> None:
    global _LEXICON
    path = Path(lexicon_path) if lexicon_path else default_lexicon_path()
    _LEXICON = get_cached_lexicon(str(path.resolve()))
    _ensure_trie(_LEXICON)


def evaluate_root_task(task: dict[str, Any]) -> dict[str, Any]:
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    if _LEXICON is None:
        initialize_worker()
    assert _LEXICON is not None
    position_id = str(task["position_id"])
    isolated_id = f"M674-{position_id}"
    view = m673._public_view(task["state"], _LEXICON)
    legal = generate_plays(view.board, view.rack, _LEXICON)
    ranked = sorted(
        legal,
        key=lambda move: (
            equity(view.board, view.rack, move, lexicon_name=_LEXICON.name),
            move.score,
            tie_key(move),
        ),
        reverse=True,
    )[:12]
    if len(ranked) != 12 or any(move.kind != "play" for move in ranked):
        raise ValueError(f"{position_id}: root has fewer than 12 legal play actions")
    action_ids = [repr(move.placement_key()) for move in ranked]
    if len(set(action_ids)) != 12:
        raise RuntimeError(f"{position_id}: duplicate action IDs")

    selection_worlds = m673._worlds(
        view, TREATMENT_BLOCKS, isolated_id, "selection-shared"
    )
    reference_worlds = m673._worlds(
        view, REFERENCE_WORLDS, isolated_id, "independent-reference"
    )
    fixed: dict[str, dict[str, list[float]]] = {
        model: {action: [] for action in action_ids} for model in M673_REPLY_MODELS
    }
    reference: dict[str, dict[str, list[float]]] = {
        model: {action: [] for action in action_ids} for model in M673_REPLY_MODELS
    }
    control_calls = 0
    treatment_calls = 0
    reference_calls = 0

    for action_index, (action_id, move) in enumerate(zip(action_ids, ranked, strict=True)):
        for world_index in range(CONTROL_WORLDS):
            rack = selection_worlds[world_index]
            for model_index, model in enumerate(M673_REPLY_MODELS):
                fixed[model][action_id].append(evaluate_reply_model_world(
                    view,
                    move,
                    rack,
                    reply_model=model,
                    rng_seed=m673._seed(
                        isolated_id, "selection-shared-utility", action_index, world_index, model_index
                    ),
                ))
                control_calls += 1

        for world_index, rack in enumerate(reference_worlds):
            for model_index, model in enumerate(M673_REPLY_MODELS):
                reference[model][action_id].append(evaluate_reply_model_world(
                    view,
                    move,
                    rack,
                    reply_model=model,
                    rng_seed=m673._seed(
                        isolated_id, "independent-reference", action_index, world_index, model_index
                    ),
                ))
                reference_calls += 1

    action_index_by_id = {action_id: i for i, action_id in enumerate(action_ids)}

    def treatment_block(action_index: int, world_index: int) -> tuple[float, ...]:
        move = ranked[action_index]
        rack = selection_worlds[world_index]
        values = []
        for model_index, model in enumerate(M673_REPLY_MODELS):
            values.append(evaluate_reply_model_world(
                view,
                move,
                rack,
                reply_model=model,
                rng_seed=m673._seed(
                    isolated_id, "selection-shared-utility", action_index, world_index, model_index
                ),
            ))
        return tuple(values)

    racing = regret_bound_racing_from_evaluator(
        action_count=len(action_ids),
        model_count=len(M673_REPLY_MODELS),
        world_count=TREATMENT_BLOCKS,
        evaluator_calls=TREATMENT_BLOCKS * len(M673_REPLY_MODELS),
        evaluate_block=treatment_block,
        pilot_worlds=PILOT_WORLDS,
    )
    treatment_calls = racing.evaluator_calls

    control_means = {
        model: {
            action: sum(values) / len(values)
            for action, values in by_action.items()
        }
        for model, by_action in fixed.items()
    }
    reference_means = {
        model: {
            action: sum(values) / len(values)
            for action, values in by_action.items()
        }
        for model, by_action in reference.items()
    }
    control_regrets = {
        action: max(
            max(control_means[model].values()) - control_means[model][action]
            for model in M673_REPLY_MODELS
        )
        for action in action_ids
    }
    control_action = min(
        action_ids, key=lambda action: (control_regrets[action], action_index_by_id[action])
    )
    treatment_action = action_ids[racing.selected_action]
    reference_best = {
        model: max(reference_means[model].values()) for model in M673_REPLY_MODELS
    }
    control_reference_regret = {
        model: reference_best[model] - reference_means[model][control_action]
        for model in M673_REPLY_MODELS
    }
    treatment_reference_regret = {
        model: reference_best[model] - reference_means[model][treatment_action]
        for model in M673_REPLY_MODELS
    }
    control_worst = max(control_reference_regret.values())
    treatment_worst = max(treatment_reference_regret.values())
    expected = {
        "control": 12 * CONTROL_WORLDS * len(M673_REPLY_MODELS),
        "treatment": TREATMENT_BLOCKS * len(M673_REPLY_MODELS),
        "reference": 12 * REFERENCE_WORLDS * len(M673_REPLY_MODELS),
    }
    actual = {
        "control": control_calls,
        "treatment": treatment_calls,
        "reference": reference_calls,
    }
    if actual != expected:
        raise RuntimeError(f"{position_id}: call-count mismatch {actual} != {expected}")
    return {
        "position_id": position_id,
        "source_game_id": str(task["source_game_id"]),
        "profile": str(task["profile"]),
        "split": str(task["split"]),
        "root_action_ids": action_ids,
        "control_action": control_action,
        "treatment_action": treatment_action,
        "allocation_by_action": racing.allocation_by_action,
        "treatment_estimated_regret_by_action": racing.estimated_regret_by_action,
        "control_selection_means": control_means,
        "reference_means": reference_means,
        "control_reference_regret_by_model": control_reference_regret,
        "treatment_reference_regret_by_model": treatment_reference_regret,
        "control_worst_case_regret": control_worst,
        "treatment_worst_case_regret": treatment_worst,
        "paired_loss_delta": treatment_worst - control_worst,
        "calls": actual,
        "expected_calls": expected,
        "wall_seconds": time.perf_counter() - started_wall,
        "process_cpu_seconds": time.process_time() - started_cpu,
    }


def run_serial(
    tasks: list[dict[str, Any]], lexicon_path: str | None = None
) -> list[dict[str, Any]]:
    initialize_worker(lexicon_path)
    return [evaluate_root_task(task) for task in tasks]


def run_parallel(
    tasks: list[dict[str, Any]], *, workers: int = 4, lexicon_path: str | None = None
) -> list[dict[str, Any]]:
    if workers != 4:
        raise ValueError("M674 freezes exactly four root workers")
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(
        max_workers=workers,
        mp_context=context,
        initializer=initialize_worker,
        initargs=(lexicon_path,),
    ) as pool:
        return list(pool.map(evaluate_root_task, tasks, chunksize=1))
