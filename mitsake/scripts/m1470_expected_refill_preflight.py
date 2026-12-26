"""M1470 outcome-blind preflight: expected-refill leave utility vs champion."""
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
from scrabble_engine.m1470_expected_refill import (  # noqa: E402
    install_expected_refill_leave,
    restore_expected_refill_leave,
)

EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
OUT = EXP / "M1470_development_preflight.json"
N_GAMES = 60


def move_key(move):
    return (move.kind, tuple(move.placements), move.exchange)


def agent(seed):
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        exact_endgame=True, exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        search_cooperative_movegen_deadline=True,
    )


def scripted_view(game):
    raw = game.public_view()
    unseen = Counter({key: raw.unseen[key] for key in sorted(raw.unseen)})
    return raw.__class__(
        board=raw.board, rack=raw.rack, unseen=unseen,
        opponent_rack_size=raw.opponent_rack_size, bag_count=raw.bag_count,
        scores=raw.scores, player=raw.player, lexicon=raw.lexicon,
        endgame_mode=raw.endgame_mode, consecutive_zeros=raw.consecutive_zeros,
    )


def main() -> int:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    cases = []
    for offset in range(N_GAMES):
        seed = 914720001 + offset
        game = Game.new(lex, seed=seed)
        greedy = GreedyAgent()
        for _ in range(3):
            if game.over:
                break
            game.apply(greedy.choose(game.public_view()))
        if game.over:
            continue
        cases.append((seed, scripted_view(game)))

    control_moves = {}
    control_times = []
    for seed, view in cases:
        s = seed ^ 0xA1470
        t0 = time.perf_counter()
        control_moves[s] = move_key(agent(s).choose(view))
        control_times.append((time.perf_counter() - t0) * 1000.0)

    install_expected_refill_leave()
    try:
        candidate_times = []
        candidate_moves = {}
        for seed, view in cases:
            s = seed ^ 0xA1470
            t0 = time.perf_counter()
            candidate_moves[s] = move_key(agent(s).choose(view))
            candidate_times.append((time.perf_counter() - t0) * 1000.0)
        repeat_matches = 0
        for seed, view in cases:
            s = seed ^ 0xA1470
            if move_key(agent(s).choose(view)) == candidate_moves[s]:
                repeat_matches += 1
    finally:
        restore_expected_refill_leave()
    changed = sum(
        control_moves[seed ^ 0xA1470] != candidate_moves[seed ^ 0xA1470]
        for seed, _ in cases
    )
    q = sorted(candidate_times)
    qc = sorted(control_times)
    result = {
        "experiment": "M1470",
        "stage": "outcome_blind_preflight_complete",
        "fresh_games": len(cases),
        "action_changes_champion_vs_expected_refill": changed,
        "candidate_repeat_matches": repeat_matches,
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
