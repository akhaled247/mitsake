"""One-shot paired local benchmark for the M752 native worker override."""

from __future__ import annotations

import argparse
import copy
import json
import os
import platform
import sys
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation

FIXTURE_SEEDS = (7520001, 7520002, 7520003, 7520004)


def fixture_game(lexicon, seed: int) -> Game:
    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for _ in range(4):
        game.apply(greedy.choose(game.public_view()))
    return game


def run_arm(game: Game, seed: int, workers: int) -> dict:
    os.environ["SCRABBLE_ENGINE"] = "rust"
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = str(workers)
    agent = SearchAgent(
        seed=seed,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
        search_parallel_root_policy="legacy_fixed",
    )
    view = game.public_view(0)
    wall_start = time.perf_counter()
    cpu_start = time.process_time()
    move = agent.choose(view)
    wall = time.perf_counter() - wall_start
    cpu = time.process_time() - cpu_start
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("missing SearchStats")
    return {
        "requested_workers": workers,
        "observed_worker_slots": len(stats.parallel_worker_jobs),
        "worker_jobs": list(stats.parallel_worker_jobs),
        "full_trials": stats.depth2_trials_full,
        "fallback_trials": stats.depth2_trials_fallback_depth1,
        "candidate_visits": list(stats.depth2_candidate_visits),
        "candidate_ids": list(stats.depth2_candidate_root_ids),
        "selected_move": notation(view.board, move),
        "move_legal": bool((lambda clone: (clone.apply(move), True)[1])(copy.deepcopy(game))),
        "decision_wall_seconds": wall,
        "decision_process_cpu_seconds": cpu,
        "cap_hit": stats.depth2_cap_hit,
        "rss_bytes_after_decision": psutil.Process().memory_info().rss,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json-out", required=True, type=Path)
    args = parser.parse_args()
    lexicon = get_cached_lexicon(str((ROOT / "lexicons" / "nwl23.txt").resolve()))
    records = []
    for seed in FIXTURE_SEEDS:
        game = fixture_game(lexicon, seed)
        legal_root_count = len(generate_plays(game.board, game.racks[0], lexicon))
        arms = {}
        order = (4, 16) if seed % 2 else (16, 4)
        for workers in order:
            arms[str(workers)] = run_arm(game, seed ^ 0x752, workers)
        records.append({"fixture_seed": seed, "turn_player": game.turn,
                        "bag_count": len(game.bag), "root_legal_moves": legal_root_count,
                        "arm_order": list(order), "arms": arms})
    report = {
        "experiment_id": "M-752",
        "classification": "fixed-work throughput and action-parity feasibility; no strength inference",
        "host": {"platform": platform.platform(), "logical_cpus": psutil.cpu_count(logical=True)},
        "configuration": {"candidate_count": 12, "trials": 8, "rollout_depth": 2,
                          "root_policy": "legacy_fixed", "decision_cap_ms": 6000,
                          "candidate_pool": "equity_score_union"},
        "positions": records,
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-752", "positions": len(records),
                      "json": str(args.json_out)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
