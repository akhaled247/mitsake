"""M673 root-level evaluator with deterministic serial/process-pool execution."""
from __future__ import annotations

import hashlib
import multiprocessing
import random
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .board import Board
from .evaluate import equity
from .game import PublicView
from .lexicon import Lexicon, default_lexicon_path, get_cached_lexicon
from .moves import generate_plays, tie_key
from .native_bridge import _ensure_trie
from .robust_reply_diagnostic import M673_REPLY_MODELS, evaluate_reply_model_world
from .tiles import DISTRIBUTION, Tile

FULL_BUDGET = {"baseline_worlds": 96, "treatment_worlds": 32, "reference_worlds": 256}
_WORKER_LEXICON: Lexicon | None = None


def _tile_from_token(token: str) -> Tile:
    if token == "?":
        return Tile("?", True)
    if token.islower():
        return Tile(token.upper(), True)
    return Tile(token)


@dataclass(frozen=True)
class Budget:
    baseline_worlds: int = 96
    treatment_worlds: int = 32
    reference_worlds: int = 256

    def __post_init__(self) -> None:
        if min(self.baseline_worlds, self.treatment_worlds, self.reference_worlds) < 1:
            raise ValueError("M673 world counts must be positive")


def initialize_worker(lexicon_path: str | None = None) -> None:
    global _WORKER_LEXICON
    path = Path(lexicon_path) if lexicon_path else default_lexicon_path()
    _WORKER_LEXICON = get_cached_lexicon(str(path.resolve()))
    _ensure_trie(_WORKER_LEXICON)


def _seed(position_id: str, stream: str, action_index: int = 0, world_index: int = 0, model_index: int = 0) -> int:
    raw = f"M673|{position_id}|{stream}|{action_index}|{world_index}|{model_index}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")


def _public_view(state: dict[str, Any], lexicon: Lexicon) -> PublicView:
    board = Board()
    rows = state["board_rows"]
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise ValueError("M673 state board must be 15x15")
    for row_idx, row in enumerate(rows):
        for col_idx, char in enumerate(row):
            if char == ".":
                continue
            if char == "?":
                raise ValueError("board telemetry must encode a blank by its designated letter")
            board.place(row_idx, col_idx, Tile(char.upper(), char.islower()))
    rack = tuple(_tile_from_token(str(token)) for token in state["rack"])
    unseen = Counter({str(token): int(count) for token, count in state["unseen"].items() if int(count)})
    view = PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=int(state["opponent_rack_size"]),
        bag_count=int(state["bag_count"]),
        scores=tuple(map(int, state["scores"])),
        player=int(state["player"]),
        lexicon=lexicon,
        endgame_mode=str(state.get("endgame_mode", "wespa_double")),
        consecutive_zeros=int(state.get("consecutive_zeros", 0)),
    )
    if len(view.rack) != 7:
        raise ValueError("M673 root must have a seven-tile own rack")
    if sum(unseen.values()) != view.opponent_rack_size + view.bag_count:
        raise ValueError("M673 unseen multiset does not match opponent rack plus bag")
    remaining = Counter(DISTRIBUTION)
    for row in board.grid:
        for tile in row:
            if tile is not None:
                remaining["?" if tile.is_blank else tile.letter] -= 1
    for tile in rack:
        remaining["?" if tile.is_blank else tile.letter] -= 1
    if any(remaining[token] != count for token, count in unseen.items()) or any(
        count != unseen.get(token, 0) for token, count in remaining.items()
    ):
        raise ValueError("M673 public state violates the tile-distribution invariant")
    return view


def _worlds(view: PublicView, count: int, position_id: str, stream: str) -> list[list[Tile]]:
    pool = [token for token, n in view.unseen.items() for _ in range(int(n))]
    if len(pool) != view.opponent_rack_size + view.bag_count:
        raise ValueError("invalid unseen tile pool")
    worlds: list[list[Tile]] = []
    for world_index in range(count):
        rng = random.Random(_seed(position_id, stream, world_index=world_index))
        sampled = rng.sample(pool, view.opponent_rack_size)
        worlds.append([_tile_from_token(token) for token in sampled])
    return worlds


def evaluate_root_task(task: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one root's exact support, selection matrices, and independent reference."""
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    lexicon = _WORKER_LEXICON
    if lexicon is None:
        initialize_worker()
        lexicon = _WORKER_LEXICON
    assert lexicon is not None
    budget_data = task.get("budget", {})
    budget = Budget(**{key: int(value) for key, value in budget_data.items()})
    position_id = str(task["position_id"])
    view = _public_view(task["state"], lexicon)
    legal = generate_plays(view.board, view.rack, lexicon)
    ranked = sorted(
        legal,
        key=lambda move: (
            equity(view.board, view.rack, move, lexicon_name=lexicon.name),
            move.score,
            tie_key(move),
        ),
        reverse=True,
    )[:12]
    if len(ranked) != 12 or any(move.kind != "play" for move in ranked):
        raise ValueError(f"{position_id}: root has fewer than 12 legal play actions")
    action_ids = [repr(move.placement_key()) for move in ranked]
    if len(set(action_ids)) != 12:
        raise RuntimeError(f"{position_id}: duplicate root action IDs")

    baseline_worlds = _worlds(view, budget.baseline_worlds, position_id, "selection-baseline")
    treatment_worlds = _worlds(view, budget.treatment_worlds, position_id, "selection-treatment")
    reference_worlds = _worlds(view, budget.reference_worlds, position_id, "independent-reference")

    baseline = {action: [] for action in action_ids}
    treatment = {model: {action: [] for action in action_ids} for model in M673_REPLY_MODELS}
    reference = {model: {action: [] for action in action_ids} for model in M673_REPLY_MODELS}
    calls = {"baseline": 0, "treatment": 0, "reference": 0}
    for action_index, (action_id, move) in enumerate(zip(action_ids, ranked, strict=True)):
        for world_index, rack in enumerate(baseline_worlds):
            baseline[action_id].append(evaluate_reply_model_world(
                view, move, rack, reply_model="max_score",
                rng_seed=_seed(position_id, "baseline-utility", action_index, world_index),
            ))
            calls["baseline"] += 1
        for world_index, rack in enumerate(treatment_worlds):
            for model_index, model in enumerate(M673_REPLY_MODELS):
                treatment[model][action_id].append(evaluate_reply_model_world(
                    view, move, rack, reply_model=model,
                    rng_seed=_seed(position_id, "treatment-utility", action_index, world_index, model_index),
                ))
                calls["treatment"] += 1
        for world_index, rack in enumerate(reference_worlds):
            for model_index, model in enumerate(M673_REPLY_MODELS):
                reference[model][action_id].append(evaluate_reply_model_world(
                    view, move, rack, reply_model=model,
                    rng_seed=_seed(position_id, "reference-utility", action_index, world_index, model_index),
                ))
                calls["reference"] += 1

    baseline_means = {action: sum(values) / len(values) for action, values in baseline.items()}
    treatment_means = {
        model: {action: sum(values) / len(values) for action, values in rows.items()}
        for model, rows in treatment.items()
    }
    reference_means = {
        model: {action: sum(values) / len(values) for action, values in rows.items()}
        for model, rows in reference.items()
    }
    tie_rank = {action: index for index, action in enumerate(action_ids)}
    baseline_action = min(action_ids, key=lambda a: (-baseline_means[a], tie_rank[a]))
    model_best = {model: max(reference_means[model].values()) for model in M673_REPLY_MODELS}

    def regret(action: str, model: str) -> float:
        return model_best[model] - reference_means[model][action]

    # Regret selection uses the treatment selection matrix, not the reference matrix.
    selection_best = {model: max(treatment_means[model].values()) for model in M673_REPLY_MODELS}
    selection_regrets = {
        model: {action: selection_best[model] - treatment_means[model][action] for action in action_ids}
        for model in M673_REPLY_MODELS
    }
    treatment_worst = {
        action: max(selection_regrets[model][action] for model in M673_REPLY_MODELS)
        for action in action_ids
    }
    treatment_action = min(action_ids, key=lambda a: (treatment_worst[a], tie_rank[a]))
    baseline_loss = max(regret(baseline_action, model) for model in M673_REPLY_MODELS)
    treatment_loss = max(regret(treatment_action, model) for model in M673_REPLY_MODELS)
    result = {
        "position_id": position_id,
        "source_game_id": str(task["source_game_id"]),
        "profile": str(task["profile"]),
        "split": str(task["split"]),
        "root_action_ids": action_ids,
        "root_scores": {action: move.score for action, move in zip(action_ids, ranked, strict=True)},
        "baseline_action": baseline_action,
        "treatment_action": treatment_action,
        "baseline_reference_regret_by_model": {
            model: regret(baseline_action, model) for model in M673_REPLY_MODELS
        },
        "treatment_reference_regret_by_model": {
            model: regret(treatment_action, model) for model in M673_REPLY_MODELS
        },
        "baseline_worst_case_regret": baseline_loss,
        "treatment_worst_case_regret": treatment_loss,
        "paired_loss_delta": treatment_loss - baseline_loss,
        "calls": calls,
        "expected_calls": {
            "baseline": 12 * budget.baseline_worlds,
            "treatment": 12 * budget.treatment_worlds * len(M673_REPLY_MODELS),
            "reference": 12 * budget.reference_worlds * len(M673_REPLY_MODELS),
        },
        "baseline_selection_means": baseline_means,
        "treatment_selection_means": treatment_means,
        "reference_means": reference_means,
        "wall_seconds": time.perf_counter() - started_wall,
        "process_cpu_seconds": time.process_time() - started_cpu,
    }
    if calls != result["expected_calls"]:
        raise RuntimeError(f"{position_id}: call count mismatch {calls} != {result['expected_calls']}")
    return result


def run_serial(tasks: list[dict[str, Any]], lexicon_path: str | None = None) -> list[dict[str, Any]]:
    initialize_worker(lexicon_path)
    return [evaluate_root_task(task) for task in tasks]


def run_parallel(
    tasks: list[dict[str, Any]], *, workers: int = 4, lexicon_path: str | None = None
) -> list[dict[str, Any]]:
    if workers != 4:
        raise ValueError("M673 amendment 03 freezes exactly four workers")
    context = multiprocessing.get_context("spawn")
    with ProcessPoolExecutor(
        max_workers=workers,
        mp_context=context,
        initializer=initialize_worker,
        initargs=(lexicon_path,),
    ) as pool:
        return list(pool.map(evaluate_root_task, tasks, chunksize=1))
