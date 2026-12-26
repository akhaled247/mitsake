"""M1463 outcome-blind preflight for canonical unseen-order candidate."""
from __future__ import annotations

import json
import statistics
import sys
import time
from collections import Counter
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))

from scrabble_engine.agents import GreedyAgent, SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.m1462_canonical_unseen import (  # noqa: E402
    install_canonical_unseen,
    restore_original_unseen,
)

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1463_development_preflight.json"
N_GAMES = 60


def move_key(move):
    return (move.kind, move.placements, move.exchange)


def agent(seed):
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    changed = 0
    invariance_matches = 0
    control_times, candidate_times = [], []
    trial_counts = []
    for offset in range(N_GAMES):
        seed = 914630001 + offset
        game = Game.new(lex, seed=seed)
        greedy = GreedyAgent()
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        live = game.public_view()
        sorted_unseen = Counter({k: live.unseen[k] for k in sorted(live.unseen)})
        sorted_view = replace(live, unseen=sorted_unseen)
        agent_seed = seed ^ 0xA1463
        t0 = time.perf_counter()
        control_move = agent(agent_seed).choose(live)
        control_times.append((time.perf_counter() - t0) * 1000.0)
        install_canonical_unseen()
        t0 = time.perf_counter()
        candidate_live = agent(agent_seed).choose(live)
        candidate_times.append((time.perf_counter() - t0) * 1000.0)
        candidate = agent(agent_seed)
        candidate_move = agent(agent_seed).choose(live)
        trial_counts.append(int(getattr(candidate.last_stats if candidate.last_stats else agent(agent_seed).last_stats, "simulations", -1)))
        sorted_move = agent(agent_seed).choose(sorted_view)
        restore_original_unseen()
        changed += int(move_key(control_move) != move_key(candidate_live))
        invariance_matches += int(move_key(candidate_live) == move_key(sorted_move))
    q = sorted(candidate_times)
    result = {
        "experiment": "M1463",
        "stage": "outcome_blind_preflight_complete",
        "fresh_games": N_GAMES,
        "action_changes_control_vs_canonical": changed,
        "canonical_live_vs_sorted_invariance_matches": invariance_matches,
        "control_ms": {
            "mean": statistics.fmean(control_times),
            "p95": sorted(control_times)[int(0.95 * (len(control_times) - 1))],
            "max": max(control_times),
        },
        "candidate_ms": {
            "mean": statistics.fmean(candidate_times),
            "p95": q[int(0.95 * (len(q) - 1))],
            "max": max(q),
            "over_2000": sum(v > 2000 for v in candidate_times),
        },
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
