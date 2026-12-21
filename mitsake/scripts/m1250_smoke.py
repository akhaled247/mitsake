"""Run the registered seedless M1250 12-position clock/work smoke."""
from __future__ import annotations

import json
import math
import os
import statistics
import time
from pathlib import Path

os.environ["SCRABBLE_ENGINE"] = "rust"

from scrabble_engine.agents import GreedyAgent, SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.game import Game
from scrabble_engine.moves import generate_plays, notation

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
OUTPUT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M1250_smoke.json"
SEEDS = tuple(range(12500100, 12500112))


def _agent(seed: int, paired: bool) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=1200.0,
        search_decision_deadline_reserve_ms=0.0,
        candidate_pool="equity",
        pair_trial_samples=paired,
        pair_trial_extra_roots=3 if paired else 0,
        reject_score_sacrifice_override=True,
    )


def run() -> dict:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    lexicon = get_cached_lexicon(default_lexicon_path())
    rows = []
    for ordinal, seed in enumerate(SEEDS):
        game = Game.new(lexicon, seed=seed)
        greedy = GreedyAgent()
        for _ in range(4):
            game.apply(greedy.choose(game.public_view()))
        view = game.public_view(game.turn)
        arms = {}
        for name, paired in (("independent", False), ("selective_common", True)):
            agent = _agent(12_500_001 + ordinal, paired)
            started = time.perf_counter()
            move = agent.choose(view)
            wall_ms = (time.perf_counter() - started) * 1000.0
            legal = move is not None and any(
                move.placement_key() == candidate.placement_key()
                for candidate in generate_plays(view.board, view.rack, view.lexicon)
            )
            stats = agent.last_stats
            if stats is None:
                raise RuntimeError(f"missing search stats for {name} on smoke seed {seed}")
            expected = 27 if paired else 24
            arms[name] = {
                "notation": notation(view.board, move) if move is not None else None,
                "wall_ms": wall_ms,
                "completed_trials": int(stats.completed_trials),
                "simulations": int(stats.simulations),
                "legal": bool(legal),
                "fallback": bool(
                    stats.movegen_deadline_interrupted
                    or stats.depth2_trials_fallback_depth1
                    or stats.exact_endgame_fallback
                    or stats.decision_deadline_overrun_ms > 0.0
                ),
                "expected_trials": expected,
            }
        rows.append({"smoke_seed": seed, "arms": arms})

    ratios = [row["arms"]["selective_common"]["wall_ms"] / row["arms"]["independent"]["wall_ms"] for row in rows]
    ratio_geo = math.exp(statistics.fmean(math.log(value) for value in ratios))
    passed = all(
        arm["legal"] and not arm["fallback"] and arm["completed_trials"] == arm["expected_trials"]
        and arm["simulations"] == arm["expected_trials"]
        for row in rows for arm in row["arms"].values()
    ) and ratio_geo <= 1.05
    result = {
        "experiment": "M1250",
        "stage": "seedless_smoke_pass" if passed else "seedless_smoke_fail",
        "seedless_smoke_seeds": list(SEEDS),
        "views": len(rows),
        "search_wall_geomean_ratio": ratio_geo,
        "action_changes": sum(
            row["arms"]["independent"]["notation"] != row["arms"]["selective_common"]["notation"]
            for row in rows
        ),
        "rows": rows,
        "no_game_outcomes": True,
        "no_strength_inference": True,
        "preregistration": "M1250_selective_common_world_confirmation_preregistration.md",
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "stage", "views", "search_wall_geomean_ratio", "action_changes", "no_strength_inference"
    )}))
    return result


if __name__ == "__main__":
    raise SystemExit(0 if run()["stage"] == "seedless_smoke_pass" else 1)
