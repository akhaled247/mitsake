"""M767 same-position benchmark for paired-halving worker reuse."""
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
os.environ.pop("MITSAKE_SEARCH_TRACE_ROOT_WORK_NS", None)

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, pass_move
from scrabble_engine.search_sampling import stable_candidate_id

SEEDS = tuple(range(970000, 970024))
ARMS = ("spawn_per_round", "persistent_workers")
EXPECTED_VISITS = [2] * 6 + [6] * 3 + [14] + [26] * 2


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clone(game: Game) -> Game:
    result = Game(game.lexicon, seed=game.seed, endgame_mode=game.endgame_mode)
    result.rng.setstate(game.rng.getstate())
    result.board = game.board.copy()
    result.bag = list(game.bag)
    result.racks = [list(game.racks[0]), list(game.racks[1])]
    result.scores = list(game.scores)
    result.turn = game.turn
    result.consecutive_zeros = game.consecutive_zeros
    result.over = game.over
    result.end_reason = game.end_reason
    result.adjustment = dict(game.adjustment) if game.adjustment else None
    result.history = list(game.history)
    return result


def snapshot_states(lexicon):
    states, manifest = [], []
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


def run_one(state: Game, seed: int, arm: str):
    os.environ["MITSAKE_SEARCH_PAIRED_PERSISTENT_WORKERS"] = (
        "1" if arm == "persistent_workers" else "0"
    )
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
        search_depth2_allocator="parallel_paired_sequential_halving",
    )
    started_wall = time.perf_counter()
    started_cpu = time.process_time()
    move = agent.choose(state.public_view())
    wall = time.perf_counter() - started_wall
    cpu = time.process_time() - started_cpu
    stats = agent.last_stats
    record = agent.depth2_decision_budget_records[-1]
    return {
        "wall_seconds": wall,
        "process_cpu_seconds": cpu,
        "move_id": stable_candidate_id(move) if move is not None else None,
        "legal_move": move is not None,
        "root_ids": list(stats.depth2_candidate_root_ids),
        "visits": list(stats.depth2_candidate_visits),
        "root_visits": list(stats.parallel_root_visits),
        "full": int(stats.depth2_trials_full),
        "fallback": int(stats.depth2_trials_fallback_depth1),
        "cap_hit": bool(stats.depth2_cap_hit),
        "worker_jobs": list(stats.parallel_worker_jobs),
        "active": bool(record.get("allocator_active")),
        "requested_calls": int(record.get("requested_calls", 0)),
    }


def valid_call(row):
    return bool(
        row["legal_move"]
        and row["active"]
        and len(row["root_ids"]) == 12
        and row["requested_calls"] == 96
        and sorted(row["visits"]) == EXPECTED_VISITS
        and sorted(row["root_visits"]) == EXPECTED_VISITS
        and row["full"] == 96
        and row["fallback"] == 0
        and not row["cap_hit"]
        and len(row["worker_jobs"]) == 16
        and sum(row["worker_jobs"]) == 96
    )


def geo(values):
    return math.exp(statistics.mean(math.log(value) for value in values)) if values else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    states, manifest = snapshot_states(lexicon)

    for seed in (969998, 969999):
        for arm in ARMS:
            run_one(Game.new(lexicon, seed=seed), seed, arm)

    pairs = []
    for index, (seed, state) in enumerate(states):
        blocks = []
        first_order = ARMS if index % 2 == 0 else tuple(reversed(ARMS))
        for block_index, order in enumerate((first_order, tuple(reversed(first_order)))):
            block_seed = seed + block_index * 100000
            calls = {arm: run_one(clone(state), block_seed, arm) for arm in order}
            calls_valid = all(valid_call(calls[arm]) for arm in ARMS)
            same_roots = calls[ARMS[0]]["root_ids"] == calls[ARMS[1]]["root_ids"]
            same_moves = calls[ARMS[0]]["move_id"] == calls[ARMS[1]]["move_id"]
            blocks.append({
                "order": list(order),
                "valid": calls_valid and same_roots and same_moves,
                "same_ordered_roots": same_roots,
                "same_move": same_moves,
                "calls": calls,
                "wall_ratio": calls[ARMS[1]]["wall_seconds"] / calls[ARMS[0]]["wall_seconds"],
                "cpu_ratio": calls[ARMS[1]]["process_cpu_seconds"] / calls[ARMS[0]]["process_cpu_seconds"],
            })
        arm_means = {}
        for arm in ARMS:
            arm_means[arm] = {
                key: statistics.mean(block["calls"][arm][key] for block in blocks)
                for key in ("wall_seconds", "process_cpu_seconds")
            }
        ratios = {
            key: arm_means[ARMS[1]][key] / arm_means[ARMS[0]][key]
            for key in ("wall_seconds", "process_cpu_seconds")
        }
        valid = all(block["valid"] for block in blocks)
        pairs.append({
            "seed": seed,
            "ply": 20,
            "valid": valid,
            "order_blocks": blocks,
            "same_ordered_roots_all_blocks": all(block["same_ordered_roots"] for block in blocks),
            "same_move_all_blocks": all(block["same_move"] for block in blocks),
            "arm_mean_seconds": arm_means,
            "persistent_over_spawn_ratio": ratios,
        })

    valid = [pair for pair in pairs if pair["valid"]]
    wall_ratios = [pair["persistent_over_spawn_ratio"]["wall_seconds"] for pair in valid]
    cpu_ratios = [pair["persistent_over_spawn_ratio"]["process_cpu_seconds"] for pair in valid]
    out = {
        "experiment_id": "M-767",
        "status": "DIAGNOSTIC_COMPLETE" if len(valid) >= 16 else "INCONCLUSIVE_FEASIBILITY",
        "strength_claim": False,
        "valid_positions": len(valid),
        "invalid_positions": len(pairs) - len(valid),
        "minimum_valid_positions": 16,
        "wall_geometric_ratio": geo(wall_ratios),
        "wall_faster_positions": sum(value < 1 for value in wall_ratios),
        "cpu_geometric_ratio": geo(cpu_ratios),
        "cpu_faster_positions": sum(value < 1 for value in cpu_ratios),
        "practical_gate_pass": bool(
            len(valid) >= 16
            and geo(wall_ratios) is not None and geo(wall_ratios) <= 0.95
            and geo(cpu_ratios) is not None and geo(cpu_ratios) <= 0.95
            and sum(value < 1 for value in wall_ratios) >= 15
            and sum(value < 1 for value in cpu_ratios) >= 15
        ),
        "pairs": pairs,
        "state_manifest": manifest,
        "runtime": {
            "platform": platform.platform(),
            "python": sys.version,
            "logical_cpus": os.cpu_count(),
            "source_hashes": {
                "agents": sha(ROOT / "scrabble_engine" / "agents.py"),
                "native_search": sha(ROOT / "scrabble_native" / "src" / "search.rs"),
                "native_library": sha(ROOT / "scrabble_native" / "src" / "lib.rs"),
                "lexicon": sha(default_lexicon_path()),
            },
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": out["status"],
        "valid_positions": len(valid),
        "invalid_positions": len(pairs) - len(valid),
        "wall_geometric_ratio": out["wall_geometric_ratio"],
        "cpu_geometric_ratio": out["cpu_geometric_ratio"],
        "practical_gate_pass": out["practical_gate_pass"],
        "out": str(args.out),
    }, indent=2))
    return 0 if len(valid) >= 16 else 1


if __name__ == "__main__":
    raise SystemExit(main())
