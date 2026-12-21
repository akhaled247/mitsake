"""Screen exact endgame threshold 10 on reachable bag-empty states."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import random
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-1055_profile.json"
SEEDS = range(10561007, 10561298, 10)
BUDGET_MS = 300.0


def digest(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()


def find_positions(Game, RandomAgent, lexicon):
    selected = []
    for seed in SEEDS:
        print(f"fixture seed {seed}", flush=True)
        game = Game.new(lexicon, seed=seed)
        random_agent = RandomAgent(seed=seed ^ 0x1055A11)
        for _ in range(200):
            if game.over:
                break
            if not game.bag and 7 <= sum(map(len, game.racks)) <= 10:
                selected.append((seed, copy.deepcopy(game)))
                if len(selected) == 3:
                    return selected
            game.apply(random_agent.choose(game.public_view(game.turn)))
    return selected


def choose(game, threshold, seed):
    from scrabble_engine.agents import SearchAgent

    agent = SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1,
                        exact_endgame=True, exact_endgame_tile_threshold=threshold)
    started = time.perf_counter()
    move = agent.choose(game.public_view(game.turn))
    wall_ms = (time.perf_counter() - started) * 1000
    after = copy.deepcopy(game)
    after.apply(move)
    stats = agent.last_stats
    return {"move": repr(move), "wall_ms": wall_ms,
            "exact_solves": int(stats.exact_solves), "exact_nodes": int(stats.exact_nodes),
            "legal": True}, after


def main():
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite {OUT}")
    import sys
    sys.path.insert(0, str(ROOT / "mitsake"))
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.game import Game
    from scrabble_engine.agents import RandomAgent
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.native_bridge import _ensure_trie, native_solve_exact

    lexicon = get_cached_lexicon(str((ROOT / "mitsake/lexicons/nwl23.txt").resolve()))
    _ensure_trie(lexicon)
    positions = find_positions(Game, RandomAgent, lexicon)
    rows = []
    rng = random.Random(10559991)
    for index, (seed, game) in enumerate(positions):
        view = game.public_view(game.turn)
        order = [6, 10]
        rng.shuffle(order)
        results = {}
        after_states = {}
        for threshold in order:
            results[str(threshold)], after_states[threshold] = choose(
                game, threshold, seed ^ (threshold * 7919))
        oracle = native_solve_exact(
            __import__("scrabble_engine.endgame", fromlist=["game_from_public_view"])
            .game_from_public_view(view), root_player=view.player, max_rack_tiles=10)
        oracle_values = {}
        for threshold in (6, 10):
            child = after_states[threshold]
            value = native_solve_exact(child, root_player=view.player,
                                       max_rack_tiles=10).score_diff
            oracle_values[str(threshold)] = int(value)
        optimal = int(oracle.score_diff)
        for threshold in (6, 10):
            results[str(threshold)]["oracle_value"] = oracle_values[str(threshold)]
            results[str(threshold)]["oracle_regret"] = optimal - oracle_values[str(threshold)]
            results[str(threshold)]["within_300ms"] = results[str(threshold)]["wall_ms"] <= BUDGET_MS
        row = {"seed": seed, "ply": len(game.history), "player": view.player,
               "rack_tiles_total": sum(map(len, game.racks)), "bag_count": len(game.bag),
               "view_digest": digest(view), "order": order,
               "oracle_move": repr(oracle.move), "oracle_value": optimal,
               "configs": results}
        rows.append(row)
        print(json.dumps({"seed": seed, "oracle_nodes": oracle.nodes,
                          "wall6": results["6"]["wall_ms"], "wall10": results["10"]["wall_ms"],
                          "solves10": results["10"]["exact_solves"]}), flush=True)

    gates = {
        "three_positions_found": len(rows) == 3,
        "candidate_exact_completed_each": all(r["configs"]["10"]["exact_solves"] > 0 for r in rows),
        "both_legal_each": all(r["configs"][k]["legal"] for r in rows for k in ("6", "10")),
        "candidate_within_300ms_each": all(r["configs"]["10"]["within_300ms"] for r in rows),
    }
    payload = {"experiment_id": "M-1055", "status": "LOCAL_SCREEN_COMPLETE",
               "local_only": True, "no_games": True, "no_official_seeds": True,
               "m1038": "held_reserved_not_invoked", "budget_ms": BUDGET_MS,
               "thresholds": [6, 10], "positions": rows, "gates": gates,
               "authorize_exploratory_match": all(gates.values())}
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"out": str(OUT), "gates": gates,
                      "authorize_exploratory_match": payload["authorize_exploratory_match"]}), flush=True)


if __name__ == "__main__":
    main()
