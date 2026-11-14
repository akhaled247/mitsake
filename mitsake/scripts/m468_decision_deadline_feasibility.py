"""Fixed-state feasibility diagnostic for the SearchAgent total-decision clock."""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation


def build_views(seed: int, count: int = 8):
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    views = []
    while not game.over and len(views) < count:
        if game.turn == 0:
            views.append((game.turn_index if hasattr(game, "turn_index") else len(game.history), game.public_view()))
        game.apply(greedy.choose(game.public_view()))
        if game.turn == 0 and len(views) < count:
            # The state is sampled once per complete two-ply greedy cycle.
            continue
        if len(views) < count and game.turn == 1:
            game.apply(greedy.choose(game.public_view()))
    if len(views) != count:
        raise RuntimeError(f"only generated {len(views)} of {count} fixed states")
    return views


def new_agent(seed: int, reserve_ms: float) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=12,
        trials=8,
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame_tile_threshold=6,
        exact_endgame_keep_completed_action=True,
        exact_endgame_root_order=0,
        reject_score_sacrifice_override=True,
        candidate_pool="equity_score_union",
        total_decision_deadline_ms=1200.0,
        search_decision_deadline_reserve_ms=reserve_ms,
    )


def run(seed: int, out: Path) -> dict:
    os.environ["SCRABBLE_ENGINE"] = "rust"
    views = build_views(seed)
    rows = []
    arms = (0.0, 250.0)
    for state_index, (source_turn, view) in enumerate(views):
        for repetition in range(2):
            order = list(arms)
            if (state_index + repetition) % 2:
                order.reverse()
            for reserve_ms in order:
                agent_seed = seed + state_index * 100 + repetition
                agent = new_agent(agent_seed, reserve_ms)
                started = time.perf_counter()
                move = agent.choose(view)
                elapsed_ms = (time.perf_counter() - started) * 1000.0
                stats = agent.last_stats
                rows.append(
                    {
                        "state_index": state_index,
                        "source_turn": source_turn,
                        "repetition": repetition,
                        "reserve_ms": reserve_ms,
                        "decision_elapsed_ms": elapsed_ms,
                        "move": notation(view.board, move),
                        "legal_count": stats.root_legal_moves if stats else None,
                        "root_movegen_ms": stats.root_movegen_ms if stats else None,
                        "native_search_call_ms": stats.native_search_call_ms if stats else None,
                        "depth2_effective_cap_ms": stats.depth2_effective_cap_ms if stats else None,
                        "depth2_cap_hit": stats.depth2_cap_hit if stats else None,
                        "movegen_deadline_interrupted": stats.movegen_deadline_interrupted if stats else None,
                        "exact_seconds": stats.exact_seconds if stats else None,
                        "exact_solves": stats.exact_solves if stats else None,
                        "deadline_overrun_ms": stats.decision_deadline_overrun_ms if stats else None,
                    }
                )
    result = {
        "experiment": "M-468",
        "seed": seed,
        "state_count": len(views),
        "repetitions_per_state": 2,
        "arms_reserve_ms": list(arms),
        "decision_deadline_ms": 1200,
        "rows": rows,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=20268130)
    parser.add_argument("--json-out", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.seed, args.json_out)
    print(json.dumps({"states": result["state_count"], "decisions": len(result["rows"]), "out": str(args.json_out)}))
