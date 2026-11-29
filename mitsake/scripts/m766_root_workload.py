"""M766 per-root rollout workload diagnostic; no strength claim."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ["SCRABBLE_ENGINE"] = "rust"
os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = "16"
os.environ["MITSAKE_SEARCH_TRACE_ROOT_WORK_NS"] = "1"

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.search_sampling import stable_candidate_id

ARMS = ("parallel_uniform_fixed12", "parallel_paired_sequential_halving")
SEEDS = tuple(range(960000, 960024))
EXPECTED_VISITS = {
    ARMS[0]: [8] * 12,
    ARMS[1]: [2] * 6 + [6] * 3 + [14] + [26] * 2,
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clone(game: Game) -> Game:
    copy = Game(game.lexicon, seed=game.seed, endgame_mode=game.endgame_mode)
    copy.rng.setstate(game.rng.getstate())
    copy.board = game.board.copy()
    copy.bag = list(game.bag)
    copy.racks = [list(game.racks[0]), list(game.racks[1])]
    copy.scores = list(game.scores)
    copy.turn = game.turn
    copy.consecutive_zeros = game.consecutive_zeros
    copy.over = game.over
    copy.end_reason = game.end_reason
    copy.adjustment = dict(game.adjustment) if game.adjustment else None
    copy.history = list(game.history)
    return copy


def snapshot_states(lexicon):
    states = []
    manifest = []
    for seed in SEEDS:
        game = Game.new(lexicon, seed=seed)
        captured = False
        for ply in range(1, 21):
            plays = generate_plays(game.board, game.racks[game.turn], lexicon)
            move = max(plays, key=lambda item: (item.score, stable_candidate_id(item))) if plays else pass_move()
            game.apply(move)
            if game.over:
                break
            if ply == 20:
                states.append((seed, clone(game)))
                captured = True
        manifest.append({
            "seed": seed,
            "target_ply": 20,
            "status": "CAPTURED" if captured else "MISSING",
            "reason": None if captured else "trajectory_ended_or_failed_before_target",
        })
    return states, manifest


def run_one(game: Game, seed: int, arm: str):
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        depth2_objective="spread",
        depth2_transition="legacy",
        search_parallel_rollouts=True,
        search_parallel_root_policy="legacy_fixed",
        search_depth2_allocator=arm,
    )
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    move = agent.choose(game.public_view())
    wall_seconds = time.perf_counter() - started_wall
    process_cpu_seconds = time.process_time() - started_cpu
    stats = agent.last_stats
    record = agent.depth2_decision_budget_records[-1]
    return {
        "wall_seconds": wall_seconds,
        "process_cpu_seconds": process_cpu_seconds,
        "move_id": stable_candidate_id(move),
        "legal_move": move is not None,
        "root_ids": list(stats.depth2_candidate_root_ids),
        "visits": list(stats.depth2_candidate_visits),
        "root_visits": list(stats.parallel_root_visits),
        "root_task_elapsed_ns": [list(row) for row in stats.depth2_candidate_trial_elapsed_ns],
        "full": int(stats.depth2_trials_full),
        "fallback": int(stats.depth2_trials_fallback_depth1),
        "cap_hit": bool(stats.depth2_cap_hit),
        "worker_jobs": list(stats.parallel_worker_jobs),
        "active": bool(record.get("allocator_active")),
        "requested_calls": int(record.get("requested_calls", 0)),
    }


def validate(result, arm):
    if not result["legal_move"] or not result["active"]:
        return False, "illegal_move_or_inactive_allocator"
    if (len(result["root_ids"]) != 12 or result["requested_calls"] != 96
            or result["full"] != 96 or result["fallback"] != 0 or result["cap_hit"]):
        return False, "root_or_full_evaluation_accounting"
    if result["visits"] != EXPECTED_VISITS[arm] or result["root_visits"] != EXPECTED_VISITS[arm]:
        return False, "visit_schedule"
    if len(result["worker_jobs"]) != 16 or sum(result["worker_jobs"]) != 96:
        return False, "worker_accounting"
    if len(result["root_task_elapsed_ns"]) != 12:
        return False, "root_trace_missing"
    for visits, samples in zip(result["visits"], result["root_task_elapsed_ns"]):
        if len(samples) != visits or not all(sample > 0 for sample in samples):
            return False, "root_trace_visit_mapping"
    return True, None


def pearson(xs, ys):
    if len(xs) < 2:
        return None
    xbar, ybar = statistics.mean(xs), statistics.mean(ys)
    numerator = sum((x - xbar) * (y - ybar) for x, y in zip(xs, ys))
    xss = sum((x - xbar) ** 2 for x in xs)
    yss = sum((y - ybar) ** 2 for y in ys)
    return numerator / math.sqrt(xss * yss) if xss and yss else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states, manifest = snapshot_states(lexicon)

    # Warm the runtime on separate, non-study seeds.
    for seed in (949998, 949999):
        for arm in ARMS:
            run_one(Game.new(lexicon, seed=seed), seed, arm)

    pairs = []
    for index, (seed, state) in enumerate(states):
        order = ARMS if index % 2 == 0 else tuple(reversed(ARMS))
        results = {arm: run_one(clone(state), seed, arm) for arm in order}
        checks = {arm: validate(results[arm], arm) for arm in ARMS}
        roots_match = results[ARMS[0]]["root_ids"] == results[ARMS[1]]["root_ids"]
        roots = results[ARMS[0]]["root_ids"]
        root_rows = []
        for candidate_index, root_id in enumerate(roots):
            samples_by_arm = {
                arm: (results[arm]["root_task_elapsed_ns"][candidate_index]
                      if candidate_index < len(results[arm]["root_task_elapsed_ns"]) else [])
                for arm in ARMS
            }
            means = {
                arm: (statistics.mean(samples_by_arm[arm]) if samples_by_arm[arm] else None)
                for arm in ARMS
            }
            visits = {
                arm: (results[arm]["visits"][candidate_index]
                      if candidate_index < len(results[arm]["visits"]) else None)
                for arm in ARMS
            }
            all_samples = [
                sample for arm in ARMS for sample in samples_by_arm[arm]
            ]
            root_rows.append({
                "root_id": root_id,
                "visits": visits,
                "mean_task_elapsed_ns": means,
                "observed_task_elapsed_ns": {
                    arm: sum(samples_by_arm[arm]) for arm in ARMS
                },
                "pooled_mean_task_elapsed_ns": statistics.mean(all_samples) if all_samples else None,
                "paired_minus_uniform_visits": (
                    visits[ARMS[1]] - visits[ARMS[0]]
                    if visits[ARMS[1]] is not None and visits[ARMS[0]] is not None else None
                ),
            })
        estimates_available = bool(root_rows) and all(
            row["pooled_mean_task_elapsed_ns"] is not None
            and all(count is not None for count in row["visits"].values())
            for row in root_rows
        )
        uniform_estimated_ns = sum(
            row["pooled_mean_task_elapsed_ns"] * row["visits"][ARMS[0]] for row in root_rows
        ) if estimates_available else None
        paired_estimated_ns = sum(
            row["pooled_mean_task_elapsed_ns"] * row["visits"][ARMS[1]] for row in root_rows
        ) if estimates_available else None
        per_root_means = [row["pooled_mean_task_elapsed_ns"] for row in root_rows]
        complete_costs = bool(per_root_means) and all(value is not None for value in per_root_means)
        complete_visits = bool(root_rows) and all(
            row["paired_minus_uniform_visits"] is not None for row in root_rows
        )
        cv = statistics.pstdev(per_root_means) / statistics.mean(per_root_means) if complete_costs else None
        valid = roots_match and all(checks[arm][0] for arm in ARMS)
        pairs.append({
            "seed": seed,
            "ply": 20,
            "order": list(order),
            "valid": valid,
            "invalid_reasons": [checks[arm][1] for arm in ARMS if not checks[arm][0]]
                + ([] if roots_match else ["ordered_root_ids_mismatch"]),
            "root_cost_visit_correlation": pearson(
                per_root_means if complete_costs and complete_visits else [],
                [row["paired_minus_uniform_visits"] for row in root_rows]
                if complete_costs and complete_visits else [],
            ),
            "root_cost_coefficient_of_variation": cv,
            "observed_total_task_elapsed_ns": {
                arm: sum(sum(row) for row in results[arm]["root_task_elapsed_ns"])
                for arm in ARMS
            },
            "estimated_total_task_elapsed_ns": {
                ARMS[0]: uniform_estimated_ns,
                ARMS[1]: paired_estimated_ns,
            },
            "estimated_paired_minus_uniform_ns": (
                paired_estimated_ns - uniform_estimated_ns if estimates_available else None
            ),
            "wall_seconds": {arm: results[arm]["wall_seconds"] for arm in ARMS},
            "process_cpu_seconds": {arm: results[arm]["process_cpu_seconds"] for arm in ARMS},
            "arms": results,
            "per_root": root_rows,
        })

    valid = [pair for pair in pairs if pair["valid"]]
    workload_deltas = [
        pair["estimated_paired_minus_uniform_ns"] for pair in valid
        if pair["estimated_paired_minus_uniform_ns"] is not None
    ]
    out = {
        "experiment_id": "M-766",
        "status": "DIAGNOSTIC_COMPLETE" if len(valid) >= 16 else "INCONCLUSIVE_FEASIBILITY",
        "strength_claim": False,
        "valid_states": len(valid),
        "invalid_states": len(pairs) - len(valid),
        "state_count": len(states),
        "minimum_valid_states": 16,
        "estimated_workload_increase_states": sum(delta > 0 for delta in workload_deltas),
        "mean_estimated_paired_minus_uniform_ns": statistics.mean(workload_deltas) if workload_deltas else None,
        "median_root_cost_visit_correlation": statistics.median(
            [pair["root_cost_visit_correlation"] for pair in valid
             if pair["root_cost_visit_correlation"] is not None]
        ) if any(pair["root_cost_visit_correlation"] is not None for pair in valid) else None,
        "median_root_cost_coefficient_of_variation": statistics.median(
            [pair["root_cost_coefficient_of_variation"] for pair in valid
             if pair["root_cost_coefficient_of_variation"] is not None]
        ) if valid else None,
        "pairs": pairs,
        "state_manifest": manifest,
        "runtime": {
            "platform": platform.platform(),
            "python": sys.version,
            "logical_cpus": os.cpu_count(),
            "agents_sha256": sha(ROOT / "scrabble_engine" / "agents.py"),
            "native_search_sha256": sha(ROOT / "scrabble_native" / "src" / "search.rs"),
            "lexicon_sha256": sha(default_lexicon_path()),
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": out["status"],
        "valid_states": len(valid),
        "invalid_states": len(pairs) - len(valid),
        "workload_increase_states": out["estimated_workload_increase_states"],
        "mean_estimated_delta_ns": out["mean_estimated_paired_minus_uniform_ns"],
        "out": str(args.out),
    }, indent=2))
    return 0 if len(valid) >= 16 else 1


if __name__ == "__main__":
    raise SystemExit(main())
