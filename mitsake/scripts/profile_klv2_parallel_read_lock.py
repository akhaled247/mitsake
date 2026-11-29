"""Profile NWL23 depth-2 worker scaling on one fixed public position."""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from profile_klv2_bridge_decision import _view_from_public_trace_row
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--public-turns-jsonl", type=Path, required=True)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=3)
    args = parser.parse_args()

    rows = [
        json.loads(line)
        for line in args.public_turns_jsonl.read_text(encoding="utf-8").splitlines()
        if line
    ]
    row = min(
        (item for item in rows if 20 <= int(item["bag_count_before"]) <= 50),
        key=lambda item: abs(int(item["bag_count_before"]) - 35),
    )
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = _view_from_public_trace_row(row, lexicon)
    os.environ["SCRABBLE_ENGINE"] = "rust"

    records: dict[str, list[dict]] = {"4": [], "16": []}
    trial_orders = [(4, 16) if i % 2 == 0 else (16, 4) for i in range(args.repetitions)]
    for order in trial_orders:
        for workers in order:
            os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = str(workers)
            agent = SearchAgent(
                seed=0,
                candidates=12,
                trials=8,
                rollout_depth=2,
                rollout_depth_ms_cap=6000.0,
                exact_endgame=False,
                candidate_pool="equity_score_union",
                search_parallel_rollouts=True,
                search_parallel_root_policy="legacy_fixed",
            )
            wall_start = time.perf_counter()
            cpu_start = time.process_time()
            move = agent.choose(view)
            wall = time.perf_counter() - wall_start
            cpu = time.process_time() - cpu_start
            stats = agent.last_stats
            if stats is None:
                raise RuntimeError("missing SearchStats")
            records[str(workers)].append(
                {
                    "wall_seconds": wall,
                    "process_cpu_seconds": cpu,
                    "move": notation(view.board, move),
                    "full_depth2_trials": stats.depth2_trials_full,
                    "fallback_depth1_trials": stats.depth2_trials_fallback_depth1,
                    "cap_hit": stats.depth2_cap_hit,
                    "worker_slots": len(stats.parallel_worker_jobs),
                }
            )

    summary = {
        workers: {
            metric: statistics.median(record[metric] for record in values)
            for metric in ("wall_seconds", "process_cpu_seconds", "full_depth2_trials", "fallback_depth1_trials")
        }
        for workers, values in records.items()
    }
    artifact = {
        "classification": "seedless fixed-position local worker-scaling profile; no strength inference",
        "extension_build": "release",
        "position_source": "public predecision fields only; synthetic inventory-valid rack",
        "bag_count": view.bag_count,
        "board_tiles": sum(tile is not None for row_cells in view.board.grid for tile in row_cells),
        "search": {"candidate_count": 12, "trials": 8, "rollout_depth": 2, "candidate_pool": "equity_score_union"},
        "workers": records,
        "median": summary,
        "worker_order": trial_orders,
        "selected_moves": {key: [record["move"] for record in values] for key, values in records.items()},
        "platform": platform.platform(),
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"json": str(args.json_out), "median": summary}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
