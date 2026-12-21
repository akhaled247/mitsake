"""M-1050 local three-config common-clock screen; no games or official seeds."""
from __future__ import annotations

import hashlib
import json
import os
import random
import statistics
import time
import copy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-1050_profile.json"
CAP_MS = 1200.0
SCREEN = ((10501007, "early", 4), (10501017, "mid", 10), (10501027, "late", None))
REFERENCE = ((10502007, "early", 4), (10502017, "mid", 10), (10502027, "late", None))
CONFIGS = {
    "champion_depth1_6x4": dict(rollout_depth=1, candidates=6, trials=4),
    "paired_depth2_12x64": dict(
        rollout_depth=2, candidates=12, trials=64, rollout_depth_ms_cap=CAP_MS,
        pair_trial_samples=True, search_cooperative_movegen_deadline=True,
        candidate_pool="equity_score_union", depth2_inner_eval="score",
        depth2_objective="spread", depth2_transition="legacy",
        search_depth2_allocator="uniform", reply_eval="max_score",
        rollout_utility="legacy",
    ),
    "workers_depth2_12x64": dict(
        rollout_depth=2, candidates=12, trials=64, rollout_depth_ms_cap=CAP_MS,
        search_depth2_parallel_inner_movegen=True,
        search_cooperative_movegen_deadline=True,
        candidate_pool="equity_score_union", depth2_inner_eval="score",
        depth2_objective="spread", depth2_transition="legacy",
        search_depth2_allocator="uniform", reply_eval="max_score",
        rollout_utility="legacy",
    ),
}


def digest(value) -> str:
    return hashlib.sha256(repr(value).encode()).hexdigest()


def make_game(lexicon, seed: int, phase: str, plies: int | None):
    from scrabble_engine.agents import GreedyAgent
    from scrabble_engine.game import Game

    game = Game.new(lexicon, seed=seed)
    greedy = GreedyAgent()
    for ply in range(100):
        if phase != "late" and ply >= plies:
            break
        if phase == "late" and 7 <= len(game.bag) <= 14:
            break
        game.apply(greedy.choose(game.public_view(game.turn)))
    if phase == "late" and not 7 <= len(game.bag) <= 14:
        raise RuntimeError("late fixture missed the frozen bag window")
    return game


def choose(game, name: str, seed: int, *, trace: bool):
    from scrabble_engine.agents import SearchAgent

    agent = SearchAgent(seed=seed, exact_endgame=True, decision_trace=trace, **CONFIGS[name])
    before = time.perf_counter()
    action = agent.choose(game.public_view(game.turn))
    wall_ms = (time.perf_counter() - before) * 1000.0
    if action is None:
        raise RuntimeError(f"{name} returned no move")
    check = copy.deepcopy(game)
    check.apply(action)
    stats = agent.last_stats
    rows = agent.last_decision_diagnostics or {}
    root_ids = list(stats.depth2_candidate_root_ids) if stats else []
    per_root_ms = list(stats.depth2_candidate_trial_elapsed_ms) if stats else []
    per_root_completed = [len(values) for values in per_root_ms]
    return {
        "action": repr(action), "action_digest": digest(action), "legal": True,
        "wall_ms": wall_ms, "cap_ms": CAP_MS if CONFIGS[name]["rollout_depth"] == 2 else None,
        "cap_overrun_ms": max(0.0, wall_ms - CAP_MS) if CONFIGS[name]["rollout_depth"] == 2 else None,
        "root_legal_moves": int(stats.root_legal_moves) if stats else None,
        "root_ids": [str(value) for value in root_ids],
        "root_support": len(root_ids), "completed_full_trials": int(stats.depth2_trials_full) if stats else None,
        "completed_by_root": per_root_completed,
        "fallback_trials": int(stats.depth2_trials_fallback_depth1) if stats else None,
        "cap_hit": bool(stats.depth2_cap_hit) if stats else False,
        "root_interrupted": bool(stats.root_movegen_interrupted) if stats else False,
        "selected_root_index": stats.depth2_selected_candidate_index if stats else None,
        "trace_schema": rows.get("schema"),
        "per_root_trial_elapsed_ms": per_root_ms,
    }


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    import sys
    sys.path.insert(0, str(ROOT / "mitsake"))
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value
    from scrabble_engine.agents import diagnostic_shared_trial_racks
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.game import Game
    from scrabble_engine.agents import GreedyAgent

    lexicon = get_cached_lexicon(str((ROOT / "mitsake/lexicons/nwl23.txt").resolve()))
    _ensure_trie(lexicon)
    # Warm every actual backend once on a separate opening position.
    warm = Game.new(lexicon, seed=10500001)
    warm_positions = {}
    for name in CONFIGS:
        choose(warm, name, 10500002 + len(warm_positions), trace=CONFIGS[name]["rollout_depth"] == 2)
        warm_positions[name] = "opening trie/backend warmup; excluded from results"
        print(f"warm {name} complete", flush=True)

    rng = random.Random(10500039)
    screen_rows = []
    for seed, phase, plies in SCREEN:
        game = make_game(lexicon, seed, phase, plies)
        order = list(CONFIGS)
        rng.shuffle(order)
        rows = {}
        for index, name in enumerate(order):
            rows[name] = choose(game, name, seed ^ (0x10500000 + index), trace=CONFIGS[name]["rollout_depth"] == 2)
            print(f"screen {phase} {name}: {rows[name]['wall_ms']:.1f}ms, full={rows[name]['completed_full_trials']}", flush=True)
        screen_rows.append({"seed": seed, "phase": phase, "plies": len(game.history),
                            "bag_count": len(game.bag), "view_digest": digest(game.public_view(game.turn)),
                            "order": order, "configs": rows})

    # Held-out positions and fresh shared hidden racks are sampled after the
    # config screen; only the three observed actions are compared.
    ref_rows = []
    for seed, phase, plies in REFERENCE:
        game = make_game(lexicon, seed, phase, plies)
        view = game.public_view(game.turn)
        actions = {}
        for name in CONFIGS:
            actions[name] = choose(game, name, seed ^ (0x10510000 + len(actions)),
                                   trace=CONFIGS[name]["rollout_depth"] == 2)
            print(f"reference action {phase} {name}: {actions[name]['wall_ms']:.1f}ms", flush=True)
        moves = []
        for row in actions.values():
            # Recover action from the legal move list via the stable repr captured by choose.
            move = next((m for m in generate_plays(view.board, view.rack, view.lexicon)
                         if repr(m) == row["action"]), None)
            if move is None:
                raise RuntimeError("selected action missing from legal public root list")
            moves.append(move)
        racks = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, 24, seed ^ 0x10520000)
        matrix = []
        for move in moves:
            matrix.append([
                native_diagnostic_depth2_trial_value(
                    view, move, rack, seed=seed ^ (0x10530000 + world_index),
                    transition="legacy",
                )
                for world_index, rack in enumerate(racks)
            ])
        mean_values = [statistics.mean(values) for values in matrix]
        ref_rows.append({"seed": seed, "phase": phase, "plies": len(game.history),
                         "bag_count": len(game.bag), "view_digest": digest(view),
                         "world_count": len(racks), "world_rack_digests": [digest(rack) for rack in racks],
                         "actions": actions, "paired_reference_values": dict(zip(CONFIGS, mean_values)),
                         "paired_action_deltas_vs_champion": dict(zip(CONFIGS,
                             [value - mean_values[0] for value in mean_values]))})

    payload = {"experiment_id": "M-1050", "status": "LOCAL_SCREEN_COMPLETE",
               "local_only": True, "no_games": True, "no_official_seeds": True,
               "m1038": "held_reserved_not_invoked", "clock_ms": CAP_MS,
               "configs": CONFIGS, "warmup": warm_positions,
               "screen_positions": screen_rows, "independent_reference_positions": ref_rows}
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(OUT), "screen": len(screen_rows), "reference": len(ref_rows),
                      "screen_wall_ms": {n: [round(r["configs"][n]["wall_ms"], 1) for r in screen_rows] for n in CONFIGS},
                      "reference_delta": {n: [round(r["paired_action_deltas_vs_champion"][n], 2) for r in ref_rows] for n in CONFIGS}}), flush=True)


if __name__ == "__main__":
    main()
