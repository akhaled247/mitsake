"""Seed-free M732 legality and matched-trial runtime gate."""
from __future__ import annotations

import json
import os
import statistics
import sys
import time
from pathlib import Path

os.environ["SCRABBLE_ENGINE"] = "rust"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.repo_layout import AI_VAULT_ROOT

SEEDS = tuple(range(7320001, 7320021))
ARMS = {
    "max_score": ("max_score", 10.0),
    "shared_t4": ("equity_softmax_stream", 4.0),
    "hasty_t2": ("equity_softmax_hasty_stream", 10.0),
    "simming_t6": ("equity_softmax_simming_stream", 10.0),
}
CAP_MS = 6000.0


def make_position(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed)
    for _ in range(10):
        if game.over:
            raise RuntimeError(f"terminal seed-free fixture {seed}")
        game.apply(GreedyAgent().choose(game.public_view()))
    game.assert_tile_invariant()
    return game.to_dict()


def main() -> int:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = []
    started = time.perf_counter()
    for seed in SEEDS:
        snapshot = make_position(seed, lexicon)
        for arm, (reply_eval, tau) in ARMS.items():
            game = Game.from_dict(snapshot, lexicon)
            view = game.public_view(game.turn)
            agent = SearchAgent(
                seed=seed,
                candidates=12,
                trials=8,
                rollout_depth=2,
                rollout_depth_ms_cap=CAP_MS,
                exact_endgame=False,
                candidate_pool="equity_score_union",
                reply_eval=reply_eval,
                depth2_reply_tau=tau,
            )
            decision_started = time.perf_counter()
            move = agent.choose(view)
            elapsed_ms = (time.perf_counter() - decision_started) * 1000.0
            legal = native_list_plays(view.board, view.rack, view.lexicon)
            legal_keys = {play.placement_key() for play in legal}
            is_legal = move.kind != "play" or move.placement_key() in legal_keys
            if not is_legal:
                raise AssertionError(f"illegal {arm} move on fixture {seed}")
            rows.append({
                "seed": seed,
                "arm": arm,
                "reply_eval": reply_eval,
                "elapsed_ms": elapsed_ms,
                "legal": is_legal,
                "depth2_trials_full": agent.last_stats.depth2_trials_full,
                "depth2_cap_hit": agent.last_stats.depth2_cap_hit,
                "depth2_trials_fallback_depth1": agent.last_stats.depth2_trials_fallback_depth1,
                "bag_count": view.bag_count,
            })

    control = {row["seed"]: row for row in rows if row["arm"] == "max_score"}
    throughput = {
        arm: statistics.median(
            row["depth2_trials_full"] / max(1, control[row["seed"]]["depth2_trials_full"])
            for row in rows if row["arm"] == arm
        )
        for arm in ("shared_t4", "hasty_t2", "simming_t6")
    }
    over_cap = [row for row in rows if row["elapsed_ms"] > CAP_MS]
    result = {
        "experiment": "M732",
        "stage": "Tier2 local runtime feasibility",
        "seeds": list(SEEDS),
        "arms": list(ARMS),
        "decision_cap_ms": CAP_MS,
        "run_count": len(rows),
        "all_legal": all(row["legal"] for row in rows),
        "over_cap_count": len(over_cap),
        "median_trial_throughput_ratio_vs_max_score": throughput,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "rows": rows,
    }
    result["tier2_pass"] = (
        result["run_count"] == len(SEEDS) * len(ARMS)
        and result["all_legal"]
        and result["over_cap_count"] == 0
        and all(value >= 0.80 for value in throughput.values())
    )
    output = AI_VAULT_ROOT / "experiments" / "M-732_tier2_runtime.json"
    if output.exists():
        raise FileExistsError(output)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "rows"}, indent=2))
    print(f"artifact={output}")
    return 0 if result["tier2_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

