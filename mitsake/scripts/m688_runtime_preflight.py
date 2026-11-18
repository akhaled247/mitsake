"""Collect six public-only phase fixtures and profile M688 choose-call latency."""
from __future__ import annotations

import json
import math
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M-688_runtime_preflight.json"


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M688 runtime preflight: {OUT}")
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.m688_public_search import M688PublicSearchAgent
    from scrabble_engine.moves import generate_plays
    lexicon = get_cached_lexicon(default_lexicon_path())
    quotas = {"opening": 0, "midgame": 0, "low_bag": 0}
    observations = []
    started = time.monotonic()
    for seed in range(6880001, 6880041):
        if all(count >= 2 for count in quotas.values()):
            break
        game = Game.new(lexicon, seed=seed)
        random_agents = [RandomAgent(seed=seed * 2 + player) for player in range(2)]
        while not game.over and len(game.history) < 120:
            view = game.public_view(game.turn)
            if len(view.rack) == 7:
                category = ("opening" if view.bag_count >= 70 else
                            "midgame" if view.bag_count >= 20 else
                            "low_bag" if view.bag_count > 0 else None)
                if category and quotas[category] < 2:
                    legal_count = len(generate_plays(view.board, view.rack, lexicon))
                    agent = M688PublicSearchAgent(
                        game, seed=seed * 1000 + len(game.history),
                        budget_ms=950.0, max_simulations=96,
                    )
                    move = agent.choose(view)
                    if move not in generate_plays(view.board, view.rack, lexicon):
                        raise AssertionError("M688 preflight returned an illegal play")
                    observations.append({
                        "source_seed": seed, "turn_index": len(game.history),
                        "phase": category, "bag_count": view.bag_count,
                        "legal_play_count": legal_count,
                        "elapsed_ms": agent.m688_wall_ms_by_decision[0],
                        "simulations": agent.m688_simulations_by_decision[0],
                        "within_1200ms": agent.m688_wall_ms_by_decision[0] <= 1200.0,
                    })
                    quotas[category] += 1
            game.apply(random_agents[game.turn].choose(game.public_view(game.turn)))
        game.assert_tile_invariant()
        if not game.over:
            raise RuntimeError(f"M688 runtime source game did not terminate: {seed}")
    if not all(count >= 2 for count in quotas.values()):
        raise RuntimeError(f"M688 local phase fixture floor failed: {quotas}")
    elapsed = [row["elapsed_ms"] for row in observations]
    ordered = sorted(elapsed)
    p95 = ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]
    payload = {
        "experiment": "M688", "status": "PASS" if max(elapsed) <= 1200.0 and p95 <= 1000.0 else "FAIL",
        "kind": "local runtime and legality only; no action values or game outcomes",
        "seed_range_used": [6880001, 6880001 + max(row["source_seed"] - 6880001 for row in observations)],
        "eligible_decisions": len(observations), "phase_counts": quotas,
        "max_elapsed_ms": max(elapsed), "p95_elapsed_ms": p95,
        "median_elapsed_ms": statistics.median(elapsed),
        "max_simulations": 96, "simulation_counts": [row["simulations"] for row in observations],
        "deadline_misses": sum(not row["within_1200ms"] for row in observations),
        "source_games_completed": max(row["source_seed"] for row in observations)
                                   - min(row["source_seed"] for row in observations) + 1,
        "elapsed_seconds": round(time.monotonic() - started, 6),
        "rows": observations,
        "no_moves_or_scores_persisted": True,
    }
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in payload.items() if key != "rows"}, indent=2))
    if payload["status"] != "PASS":
        raise SystemExit("M688 runtime preflight failed; do not reserve Macondo seeds")


if __name__ == "__main__":
    main()
