"""M1469 outcome-blind preflight: focused depth-2 top-3 x 8 vs champion."""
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
OUT = EXP / "M1469_development_preflight.json"
N_GAMES = 60


def move_key(move):
    return (move.kind, tuple(move.placements), move.exchange)


def agent(seed, *, depth, candidates, trials):
    return SearchAgent(
        seed=seed,
        candidates=candidates,
        trials=trials,
        rollout_depth=depth,
        rollout_depth_ms_cap=1800.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    changed = 0
    control_times, candidate_times = [], []
    for offset in range(N_GAMES):
        seed = 914700001 + offset
        game = Game.new(lex, seed=seed)
        greedy = GreedyAgent()
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        raw = game.public_view()
        unseen = Counter({key: raw.unseen[key] for key in sorted(raw.unseen)})
        view = raw.__class__(
            board=raw.board,
            rack=raw.rack,
            unseen=unseen,
            opponent_rack_size=raw.opponent_rack_size,
            bag_count=raw.bag_count,
            scores=raw.scores,
            player=raw.player,
            lexicon=raw.lexicon,
            endgame_mode=raw.endgame_mode,
            consecutive_zeros=raw.consecutive_zeros,
        )
        agent_seed = seed ^ 0xA1469
        t0 = time.perf_counter()
        control_move = agent(agent_seed, depth=1, candidates=6, trials=4).choose(view)
        control_times.append((time.perf_counter() - t0) * 1000.0)
        t0 = time.perf_counter()
        candidate_move = agent(agent_seed, depth=2, candidates=3, trials=8).choose(view)
        candidate_times.append((time.perf_counter() - t0) * 1000.0)
        changed += int(move_key(control_move) != move_key(candidate_move))
        control_check = agent(agent_seed, depth=1, candidates=6, trials=4).choose(view)
        candidate_check = agent(agent_seed, depth=2, candidates=3, trials=8).choose(view)
        if move_key(control_check) != move_key(control_move):
            raise SystemExit("control repeat non-deterministic")
        if move_key(candidate_check) != move_key(candidate_move):
            raise SystemExit("candidate repeat non-deterministic")
    q = sorted(candidate_times)
    qc = sorted(control_times)
    result = {
        "experiment": "M1469",
        "stage": "outcome_blind_preflight_complete",
        "fresh_games": len(control_times),
        "action_changes_champion_vs_focused_depth2": changed,
        "deterministic_repeat_pairs": len(control_times),
        "control_ms": {
            "mean": statistics.fmean(control_times),
            "p95": qc[int(0.95 * (len(qc) - 1))],
            "max": max(control_times),
        },
        "candidate_ms": {
            "mean": statistics.fmean(candidate_times),
            "p95": q[int(0.95 * (len(q) - 1))],
            "max": max(candidate_times),
            "over_2000": sum(v > 2000 for v in candidate_times),
            "over_2100": sum(v > 2100 for v in candidate_times),
        },
        "outcome_fields_read": False,
        "strength_inference_permitted": False,
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
