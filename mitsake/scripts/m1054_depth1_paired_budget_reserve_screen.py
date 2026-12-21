"""Measure paired-world depth-1 native search under a whole-decision budget."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import random
import statistics
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-1054_profile.json"
BUDGET_MS = 300.0
SCREEN = ((10551007, "early", 4), (10551017, "mid", 10), (10551027, "late", None))
REFERENCE = ((10552007, "early", 4), (10552017, "mid", 10), (10552027, "late", None))
CONFIGS = {
    "champion_6x4": dict(candidates=6, trials=4),
    "paired_budget_6x64": dict(
        candidates=6, trials=64, depth1_paired_world_budget_ms=BUDGET_MS,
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
        raise RuntimeError("late fixture missed the bag window")
    return game


def run(game, name: str, seed: int):
    from scrabble_engine.agents import SearchAgent, _rank_search_candidates
    from scrabble_engine.moves import generate_plays

    config = CONFIGS[name]
    view = game.public_view(game.turn)
    legal_plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        legal_plays, view,
        candidates=config["candidates"], candidate_pool="equity",
    )
    started = time.perf_counter()
    agent = SearchAgent(seed=seed, exact_endgame=True, **config)
    action = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    if action is None or not any(repr(move) == repr(action) for move in ranked):
        raise RuntimeError("native depth-1 selection was not a legal admitted root")
    copy.deepcopy(game).apply(action)
    if not agent._rust_rollout_eligible():
        raise RuntimeError("depth-1 screen unexpectedly left native backend")
    return {
        "action": repr(action), "action_digest": digest(action), "legal": True,
        "native_backend": True, "whole_choose_wall_ms": wall_ms,
        "within_300ms_budget": wall_ms <= BUDGET_MS,
        "root_legal_moves": len(legal_plays), "root_actions": [repr(move) for move in ranked],
        "admitted_roots": len(ranked),
        "full_trials_per_root": config["trials"] if "depth1_paired_world_budget_ms" not in config else None,
        "scheduled_full_trials": len(ranked) * config["trials"] if "depth1_paired_world_budget_ms" not in config else None,
        "completed_by_root": list(agent.last_stats.depth1_candidate_visits),
        "paired_selection_rounds": int(agent.last_stats.depth1_paired_selection_rounds),
        "deadline_hit": bool(agent.last_stats.depth1_deadline_hit),
        "deadline_reserve_ms": float(agent.last_stats.depth1_deadline_reserve_ms),
        "completed_full_trials": int(agent.last_stats.simulations),
        "deadline_overrun_ms": float(agent.last_stats.decision_deadline_overrun_ms),
    }


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    import sys
    sys.path.insert(0, str(ROOT / "mitsake"))
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import GreedyAgent, diagnostic_shared_trial_racks
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.native_bridge import _ensure_trie, native_diagnostic_depth2_trial_value

    lexicon = get_cached_lexicon(str((ROOT / "mitsake/lexicons/nwl23.txt").resolve()))
    _ensure_trie(lexicon)
    # Warm native initialization on a separate position, excluded from profile.
    warm = Game.new(lexicon, seed=10530001)
    GreedyAgent().choose(warm.public_view(warm.turn))
    from scrabble_engine.agents import SearchAgent
    for index, config in enumerate(CONFIGS.values()):
        SearchAgent(seed=10530002 + index, **config).choose(warm.public_view(warm.turn))

    order_rng = random.Random(10530039)
    screen_rows = []
    for seed, phase, plies in SCREEN:
        game = make_game(lexicon, seed, phase, plies)
        order = list(CONFIGS)
        order_rng.shuffle(order)
        results = {}
        for index, name in enumerate(order):
            results[name] = run(game, name, seed ^ (0x10530000 + index))
            print(f"screen {phase} {name}: {results[name]['whole_choose_wall_ms']:.1f}ms; roots={results[name]['admitted_roots']}", flush=True)
        screen_rows.append({"seed": seed, "phase": phase, "plies": len(game.history),
                            "bag_count": len(game.bag), "view_digest": digest(game.public_view(game.turn)),
                            "order": order, "configs": results})

    reference_rows = []
    for seed, phase, plies in REFERENCE:
        game = make_game(lexicon, seed, phase, plies)
        view = game.public_view(game.turn)
        results = {}
        for index, name in enumerate(CONFIGS):
            results[name] = run(game, name, seed ^ (0x10540000 + index))
        actions = []
        legal_plays = generate_plays(view.board, view.rack, view.lexicon)
        for name in CONFIGS:
            action = next((move for move in legal_plays if repr(move) == results[name]["action"]), None)
            if action is None:
                raise RuntimeError("reference action absent from legal public move list")
            actions.append(action)
        worlds = diagnostic_shared_trial_racks(dict(view.unseen), view.opponent_rack_size, 48, seed ^ 0x10550000)
        values = []
        for action in actions:
            values.append([
                native_diagnostic_depth2_trial_value(
                    view, action, rack, seed=seed ^ (0x10560000 + world_index), transition="legacy"
                )
                for world_index, rack in enumerate(worlds)
            ])
        means = [statistics.mean(row) for row in values]
        paired = {
            name: [candidate - baseline for candidate, baseline in zip(row, values[0])]
            for name, row in zip(CONFIGS, values)
        }
        paired_ci = {}
        for index, name in enumerate(CONFIGS):
            deltas = paired[name]
            rng = random.Random(seed ^ (0x10570000 + index))
            boot = sorted(
                statistics.mean(deltas[rng.randrange(len(deltas))] for _ in deltas)
                for _ in range(1000)
            )
            paired_ci[name] = [boot[24], boot[974]]
        reference_rows.append({
            "seed": seed, "phase": phase, "plies": len(game.history),
            "bag_count": len(game.bag), "view_digest": digest(view), "world_count": len(worlds),
            "world_rack_digests": [digest(world) for world in worlds],
            "actions": results, "mean_legacy_depth2_value": dict(zip(CONFIGS, means)),
            "paired_delta_vs_champion": dict(zip(CONFIGS, [statistics.mean(paired[n]) for n in CONFIGS])),
            "paired_delta_95pct_bootstrap_ci": paired_ci,
            "paired_delta_values": paired,
        })
        print(f"reference {phase} paired worlds scored", flush=True)

    payload = {"experiment_id": "M-1054", "status": "LOCAL_SCREEN_COMPLETE",
               "budget_ms": BUDGET_MS, "local_only": True, "no_games": True,
               "no_official_seeds": True, "m1038": "held_reserved_not_invoked",
               "configs": CONFIGS, "screen_positions": screen_rows,
               "independent_reference_positions": reference_rows}
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(OUT),
                      "screen_walls": {n: [round(r["configs"][n]["whole_choose_wall_ms"], 1) for r in screen_rows] for n in CONFIGS},
                      "reference_deltas": {n: [round(r["paired_delta_vs_champion"][n], 2) for r in reference_rows] for n in CONFIGS}}), flush=True)


if __name__ == "__main__":
    main()
