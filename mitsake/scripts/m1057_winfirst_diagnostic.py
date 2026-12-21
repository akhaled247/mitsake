"""Compare bounded win-first proof with exact spread and champion choices."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FROZEN = EXP / "M-1057_frozen_positions.json"
OUT = EXP / "M-1057_profile.json"
PROGRESS = EXP / "M-1057_progress.jsonl"
BUDGET_MS = 5000


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def cat(value):
    return 1 if value > 0 else 0 if value == 0 else -1


def value_after(game, action, root, exact_bounded, progress, index, arm):
    child = copy.deepcopy(game)
    child.apply(action)
    if child.over:
        return {"complete": True, "margin": int(child.scores[root] - child.scores[1-root]),
                "nodes": 0, "wall_ms": 0.0}
    progress({"event": "call_start", "index": index, "arm": f"{arm}_continuation",
              "timestamp": time.time()})
    t0 = time.perf_counter()
    result, complete, native_ms = exact_bounded(
        child, time_budget_ms=BUDGET_MS, root_player=root, max_rack_tiles=10,
        preserve_completed_root_action=False,
    )
    wall = (time.perf_counter() - t0) * 1000
    progress({"event": "call_done", "index": index, "arm": f"{arm}_continuation",
              "complete": bool(complete), "wall_ms": wall, "timestamp": time.time()})
    return {"complete": bool(complete), "margin": int(result.score_diff) if complete else None,
            "nodes": int(result.nodes), "native_ms": float(native_ms), "wall_ms": wall}


def main():
    if OUT.exists() or PROGRESS.exists():
        raise SystemExit("refusing to overwrite M1057 profile/progress")
    sys.path.insert(0, str(ROOT / "mitsake"))
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.endgame import game_from_public_view
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import (
        _ensure_trie, native_solve_endgame_outcome_bounded, native_solve_exact_bounded,
    )

    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(str((ROOT / "mitsake/lexicons/nwl23.txt").resolve()))
    _ensure_trie(lex)
    warm_view = deserialize_view(frozen["positions"][0]["public_view"], lex)
    native_solve_endgame_outcome_bounded(game_from_public_view(warm_view), time_budget_ms=10,
                                         root_player=warm_view.player, max_rack_tiles=10)
    rng = random.Random(10570031)
    rows = []
    with PROGRESS.open("x", encoding="utf-8") as progress:
        def log(event):
            progress.write(json.dumps(event) + "\n")
            progress.flush()

        for index, item in enumerate(frozen["positions"]):
            view_data = item["public_view"]
            if digest(view_data) != item["view_sha256"]:
                raise RuntimeError("frozen view digest mismatch")
            view = deserialize_view(view_data, lex)
            game = game_from_public_view(view)
            game.assert_tile_invariant()
            order = ["winfirst", "champion"]
            rng.shuffle(order)
            actions = {}
            measurements = {}
            for arm in order:
                log({"event": "call_start", "index": index, "arm": arm,
                     "seed": item["seed"], "turn": item["turn_index"], "timestamp": time.time()})
                if arm == "winfirst":
                    t0 = time.perf_counter()
                    category, move, complete, nodes, native_ms = native_solve_endgame_outcome_bounded(
                        game, time_budget_ms=BUDGET_MS, root_player=view.player, max_rack_tiles=10,
                    )
                    wall = (time.perf_counter() - t0) * 1000
                    measurements[arm] = {"category": category, "complete": complete,
                                         "nodes": nodes, "native_ms": native_ms, "wall_ms": wall,
                                         "fallback_origin": None if complete else "immediate_score_legal_fallback"}
                else:
                    agent = SearchAgent(seed=int(item["seed"]) ^ int(item["turn_index"]),
                                        candidates=6, trials=4, rollout_depth=1,
                                        exact_endgame=True, exact_endgame_tile_threshold=6)
                    t0 = time.perf_counter()
                    move = agent.choose(view)
                    wall = (time.perf_counter() - t0) * 1000
                    measurements[arm] = {"complete": True, "wall_ms": wall,
                                         "settings": "champion depth1 6x4 exact threshold6"}
                legal_copy = copy.deepcopy(game)
                legal_copy.apply(move)
                actions[arm] = move
                measurements[arm]["action"] = repr(move)
                measurements[arm]["legal"] = True
                log({"event": "call_done", "index": index, "arm": arm,
                     "complete": measurements[arm]["complete"],
                     "wall_ms": measurements[arm]["wall_ms"], "timestamp": time.time()})
            for arm in order:
                if arm not in actions:
                    raise RuntimeError(f"missing action for {arm}")

            log({"event": "call_start", "index": index, "arm": "exact_oracle",
                 "timestamp": time.time()})
            t0 = time.perf_counter()
            oracle, oracle_complete, oracle_native_ms = native_solve_exact_bounded(
                game, time_budget_ms=BUDGET_MS, root_player=view.player,
                max_rack_tiles=10, preserve_completed_root_action=False,
            )
            oracle_wall = (time.perf_counter() - t0) * 1000
            log({"event": "call_done", "index": index, "arm": "exact_oracle",
                 "complete": oracle_complete, "wall_ms": oracle_wall, "timestamp": time.time()})

            candidate_value = value_after(game, actions["winfirst"], view.player,
                                          native_solve_exact_bounded, log, index, "winfirst")
            champion_value = value_after(game, actions["champion"], view.player,
                                         native_solve_exact_bounded, log, index, "champion")
            exact_margin = int(oracle.score_diff) if oracle_complete else None
            exact_category = cat(exact_margin) if exact_margin is not None else None
            proof_category = measurements["winfirst"]["category"]
            champion_category = cat(champion_value["margin"]) if champion_value["complete"] else None
            candidate_action_category = cat(candidate_value["margin"]) if candidate_value["complete"] else None
            row = {
                "seed": int(item["seed"]), "turn_index": int(item["turn_index"]),
                "stratum": item["stratum"], "rack_total": int(item["rack_total"]),
                "public_lead": int(item["public_lead"]), "view_sha256": item["view_sha256"],
                "arm_order": order, "winfirst": measurements["winfirst"],
                "champion": measurements["champion"],
                "exact_oracle": {"complete": bool(oracle_complete), "margin": exact_margin,
                                 "category": exact_category, "nodes": int(oracle.nodes),
                                 "native_ms": float(oracle_native_ms), "wall_ms": oracle_wall},
                "winfirst_action_value": candidate_value,
                "champion_action_value": champion_value,
                "proof_matches_exact_oracle": (proof_category == exact_category
                                                 if proof_category is not None and exact_category is not None
                                                 else None),
                "winfirst_action_category": candidate_action_category,
                "champion_action_category": champion_category,
                "winfirst_action_regret": (exact_margin - candidate_value["margin"]
                                             if exact_margin is not None and candidate_value["complete"] else None),
                "champion_action_regret": (exact_margin - champion_value["margin"]
                                            if exact_margin is not None and champion_value["complete"] else None),
            }
            rows.append(row)
            log({"event": "position_complete", "index": index, "proof_category": proof_category,
                 "oracle_category": exact_category, "timestamp": time.time()})
            print(json.dumps({"seed": row["seed"], "turn": row["turn_index"],
                              "stratum": row["stratum"], "proof": proof_category,
                              "proof_ms": round(measurements["winfirst"]["wall_ms"], 1),
                              "oracle": exact_category, "oracle_complete": oracle_complete,
                              "threshold6": champion_category,
                              "proof_action_category": candidate_action_category}), flush=True)

    critical = [r for r in rows if r["stratum"] == "competitive_can_flip"]
    comparable = [r for r in rows if r["winfirst_action_category"] is not None
                  and r["champion_action_category"] is not None]
    strict_upgrades = [r for r in critical if r["winfirst_action_category"] is not None
                       and r["champion_action_category"] is not None
                       and r["winfirst_action_category"] > r["champion_action_category"]]
    regressions = [r for r in comparable
                   if r["winfirst_action_category"] < r["champion_action_category"]]
    gates = {
        "competitive_proofs_complete_all": all(r["winfirst"]["complete"] for r in critical),
        "proof_oracle_agreement_all_observed": all(r["proof_matches_exact_oracle"] is not False for r in rows),
        "no_action_category_regressions": not regressions,
        "strict_competitive_category_upgrade": bool(strict_upgrades),
        "actions_legal": all(r["winfirst"]["legal"] and r["champion"]["legal"] for r in rows),
    }
    payload = {
        "experiment_id": "M-1057", "status": "LOCAL_SCREEN_COMPLETE",
        "positions_frozen": str(FROZEN.relative_to(ROOT)),
        "progress": str(PROGRESS.relative_to(ROOT)), "budget_ms": BUDGET_MS,
        "rows": rows, "critical_positions": len(critical), "comparable_action_categories": len(comparable),
        "strict_category_upgrades": len(strict_upgrades), "category_regressions": len(regressions),
        "gates": gates, "authorize_local_match": all(gates.values()),
        "default_changed": False, "m1038": "held_reserved_not_invoked",
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"profile": str(OUT), "gates": gates,
                      "authorize_local_match": payload["authorize_local_match"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
