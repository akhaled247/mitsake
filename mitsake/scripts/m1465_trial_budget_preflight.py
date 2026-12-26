"""M1465 outcome-blind development preflight: 6x16 vs 6x4 depth-1 trials."""
from __future__ import annotations

import json
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MITS = ROOT / "mitsake"
if str(MITS) not in sys.path:
    sys.path.insert(0, str(MITS))

from scrabble_engine.agents import GreedyAgent, SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1465_development_preflight.json"
N_GAMES = 60


def move_key(move):
    return (move.kind, tuple(move.placements), move.exchange)


def agent(seed, trials):
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=trials,
        rollout_depth=1,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    changed = 0
    control_times, candidate_times, pair_times = [], [], []
    for offset in range(N_GAMES):
        seed = 914650001 + offset
        game = Game.new(lex, seed=seed)
        greedy = GreedyAgent()
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        view = game.public_view()
        # Canonicalize Counter key order at this preflight boundary so both
        # arms see identical public input (avoids M1461 order confounding).
        unseen = Counter(
            {key: view.unseen[key] for key in sorted(view.unseen)}
        )
        view = view.__class__(
            board=view.board,
            rack=view.rack,
            unseen=unseen,
            opponent_rack_size=view.opponent_rack_size,
            bag_count=view.bag_count,
            scores=view.scores,
            player=view.player,
            lexicon=view.lexicon,
            endgame_mode=view.endgame_mode,
            consecutive_zeros=view.consecutive_zeros,
        )
        agent_seed = seed ^ 0xA1465
        t0 = time.perf_counter()
        control_move = agent(agent_seed, 4).choose(view)
        control_times.append((time.perf_counter() - t0) * 1000.0)
        t0 = time.perf_counter()
        candidate_move = agent(agent_seed, 16).choose(view)
        candidate_times.append((time.perf_counter() - t0) * 1000.0)
        t0 = time.perf_counter()
        control_check = agent(agent_seed, 4).choose(view)
        candidate_check = agent(agent_seed, 16).choose(view)
        pair_times.append((time.perf_counter() - t0) * 1000.0)
        changed += int(move_key(control_move) != move_key(candidate_move))
        if move_key(control_check) != move_key(control_move):
            raise SystemExit("control repeat non-deterministic")
        if move_key(candidate_check) != move_key(candidate_move):
            raise SystemExit("candidate repeat non-deterministic")
    q = sorted(candidate_times)
    result = {
        "experiment": "M1465",
        "stage": "outcome_blind_preflight_complete",
        "fresh_games": len(control_times),
        "action_changes_6x4_vs_6x16": changed,
        "deterministic_repeat_pairs": len(pair_times),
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
