"""Fresh local runtime gate for M706 profile-conditioned reply modes."""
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


SEEDS = tuple(range(7060201, 7060221))
ARMS = {
    "max_score": ("max_score", 10.0),
    "shared_t4": ("equity_softmax_stream", 4.0),
    "hasty_t2": ("equity_softmax_hasty_stream", 10.0),
    "simming_t6": ("equity_softmax_simming_stream", 10.0),
}


def make_position(seed: int, lexicon):
    game = Game.new(lexicon, seed=seed)
    for _ in range(10):
        if game.over:
            raise RuntimeError(f"unexpected terminal fixture at seed {seed}")
        game.apply(GreedyAgent().choose(game.public_view()))
    game.assert_tile_invariant()
    return game.to_dict()


def run():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    results = []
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
                rollout_depth_ms_cap=1200.0,
                exact_endgame=False,
                candidate_pool="equity_score_union",
                reply_eval=reply_eval,
                depth2_reply_tau=tau,
            )
            started = time.perf_counter()
            move = agent.choose(view)
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            legal = native_list_plays(view.board, view.rack, view.lexicon)
            legal_keys = {item.placement_key() for item in legal}
            if move.kind == "play" and move.placement_key() not in legal_keys:
                raise AssertionError((seed, arm, move))
            results.append({
                "seed": seed,
                "arm": arm,
                "reply_eval": reply_eval,
                "elapsed_ms": elapsed_ms,
                "legal": True,
                "depth2_trials_full": agent.last_stats.depth2_trials_full,
                "depth2_cap_hit": agent.last_stats.depth2_cap_hit,
                "depth2_trials_fallback_depth1": agent.last_stats.depth2_trials_fallback_depth1,
                "bag_count": view.bag_count,
            })
    controls = {row["seed"]: row for row in results if row["arm"] == "max_score"}
    ratios = {
        arm: [row["depth2_trials_full"] / max(1, controls[row["seed"]]["depth2_trials_full"])
              for row in results if row["arm"] == arm]
        for arm in ("shared_t4", "hasty_t2", "simming_t6")
    }
    summary = {
        "experiment_id": "M706",
        "stage": "Tier2 local runtime feasibility",
        "seeds": list(SEEDS),
        "arms": list(ARMS),
        "position_count": len(SEEDS),
        "run_count": len(results),
        "all_legal": all(row["legal"] for row in results),
        "deadline_overrun_fraction": sum(row["elapsed_ms"] > 1200.0 for row in results) / len(results),
        "median_trial_throughput_ratio_vs_max_score": {
            arm: statistics.median(values) for arm, values in ratios.items()
        },
        "rows": results,
    }
    summary["tier2_pass"] = (
        summary["all_legal"]
        and summary["deadline_overrun_fraction"] <= 0.01
        and all(value >= 0.80 for value in summary["median_trial_throughput_ratio_vs_max_score"].values())
    )
    output = AI_VAULT_ROOT / "experiments" / "M-706_runtime_preflight.json"
    output.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in summary.items() if key != "rows"}, indent=2))
    print(f"artifact={output}")


if __name__ == "__main__":
    run()
