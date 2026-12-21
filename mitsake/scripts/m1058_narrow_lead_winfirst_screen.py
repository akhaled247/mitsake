"""Compare exact W/D/L action categories on frozen narrow-lead positions."""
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
FROZEN = EXP / "M-1058_frozen_positions.json"
OUT = EXP / "M-1058_profile.json"
PROGRESS = EXP / "M-1058_progress.jsonl"
BUDGET_MS = 1500


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def category(score):
    return 1 if score > 0 else 0 if score == 0 else -1


def assess_action(game, move, root, prove, log, index, arm):
    child = copy.deepcopy(game)
    child.apply(move)
    if child.over:
        value = child.scores[root] - child.scores[1-root]
        return {"complete": True, "category": category(value), "terminal_margin": value,
                "nodes": 0, "wall_ms": 0.0}
    log({"event": "call_start", "index": index, "arm": arm + "_action_value",
         "timestamp": time.time()})
    t0 = time.perf_counter()
    result, nodes, complete, native_ms = prove(
        child, root_player=root, time_budget_ms=BUDGET_MS, max_rack_tiles=10,
    )
    wall_ms = (time.perf_counter() - t0) * 1000
    log({"event": "call_done", "index": index, "arm": arm + "_action_value",
         "complete": bool(complete), "wall_ms": wall_ms, "timestamp": time.time()})
    return {"complete": bool(complete), "category": result if complete else None,
            "nodes": int(nodes), "native_ms": float(native_ms), "wall_ms": wall_ms}


def main():
    if OUT.exists() or PROGRESS.exists():
        raise SystemExit("refusing to overwrite M1058 profile/progress")
    sys.path.insert(0, str(ROOT / "mitsake"))
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.endgame import game_from_public_view
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import (
        _ensure_trie, native_prove_endgame_outcome_bounded,
        native_solve_endgame_outcome_bounded,
    )

    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(str((ROOT / "mitsake/lexicons/nwl23.txt").resolve()))
    _ensure_trie(lex)
    warm_view = deserialize_view(frozen["positions"][0]["public_view"], lex)
    game_from_public_view(warm_view)
    rng = random.Random(10580027)
    rows = []
    with PROGRESS.open("x", encoding="utf-8") as progress:
        def log(event):
            progress.write(json.dumps(event) + "\n")
            progress.flush()

        for index, item in enumerate(frozen["positions"]):
            view_data = item["public_view"]
            if digest(view_data) != item["view_sha256"]:
                raise RuntimeError("frozen public-view digest mismatch")
            view = deserialize_view(view_data, lex)
            game = game_from_public_view(view)
            game.assert_tile_invariant()
            order = ["winfirst", "champion"]
            rng.shuffle(order)
            choices, measurements = {}, {}
            for arm in order:
                log({"event": "call_start", "index": index, "arm": arm,
                     "seed": item["seed"], "turn": item["turn_index"], "timestamp": time.time()})
                if arm == "winfirst":
                    t0 = time.perf_counter()
                    proof, move, complete, nodes, native_ms = native_solve_endgame_outcome_bounded(
                        game, time_budget_ms=BUDGET_MS, root_player=view.player,
                        max_rack_tiles=10,
                    )
                    wall_ms = (time.perf_counter() - t0) * 1000
                    measurements[arm] = {
                        "category": proof if complete else None, "complete": bool(complete),
                        "nodes": int(nodes), "native_ms": float(native_ms), "wall_ms": wall_ms,
                        "fallback_origin": None if complete else "immediate_score_legal_fallback",
                    }
                else:
                    agent = SearchAgent(seed=int(item["seed"]) ^ int(item["turn_index"]),
                                        candidates=6, trials=4, rollout_depth=1,
                                        exact_endgame=True, exact_endgame_tile_threshold=6)
                    t0 = time.perf_counter()
                    move = agent.choose(view)
                    wall_ms = (time.perf_counter() - t0) * 1000
                    measurements[arm] = {"complete": True, "wall_ms": wall_ms,
                                         "settings": "champion depth1 6x4 exact threshold6"}
                child = copy.deepcopy(game)
                child.apply(move)
                measurements[arm]["action"] = repr(move)
                measurements[arm]["legal"] = True
                choices[arm] = move
                log({"event": "call_done", "index": index, "arm": arm,
                     "complete": measurements[arm]["complete"],
                     "wall_ms": measurements[arm]["wall_ms"], "timestamp": time.time()})

            winfirst_value = assess_action(game, choices["winfirst"], view.player,
                                           native_prove_endgame_outcome_bounded, log,
                                           index, "winfirst")
            champion_value = assess_action(game, choices["champion"], view.player,
                                           native_prove_endgame_outcome_bounded, log,
                                           index, "champion")
            proof_category = measurements["winfirst"]["category"]
            row = {
                "seed": int(item["seed"]), "turn_index": int(item["turn_index"]),
                "rack_total": int(item["rack_total"]), "public_lead": int(item["public_lead"]),
                "view_sha256": item["view_sha256"], "arm_order": order,
                "winfirst": measurements["winfirst"], "champion": measurements["champion"],
                "winfirst_action_value": winfirst_value, "champion_action_value": champion_value,
                "root_proof_matches_action_value": (
                    proof_category == winfirst_value["category"]
                    if proof_category is not None and winfirst_value["complete"] else None
                ),
            }
            rows.append(row)
            log({"event": "position_complete", "index": index,
                 "winfirst_category": proof_category,
                 "winfirst_action_category": winfirst_value["category"],
                 "champion_action_category": champion_value["category"],
                 "timestamp": time.time()})
            print(json.dumps({"seed": row["seed"], "turn": row["turn_index"],
                              "lead": row["public_lead"], "rack_total": row["rack_total"],
                              "proof": proof_category,
                              "proof_ms": round(measurements["winfirst"]["wall_ms"], 1),
                              "winfirst_action": winfirst_value["category"],
                              "champion_action": champion_value["category"]}), flush=True)

    pair_complete = [r for r in rows if r["winfirst_action_value"]["complete"]
                     and r["champion_action_value"]["complete"]]
    upgrades = [r for r in pair_complete if r["winfirst_action_value"]["category"]
                > r["champion_action_value"]["category"]]
    regressions = [r for r in pair_complete if r["winfirst_action_value"]["category"]
                   < r["champion_action_value"]["category"]]
    root_matches = [r for r in rows if r["root_proof_matches_action_value"] is not None]
    gates = {
        "root_proofs_at_least_6_of_8": sum(r["winfirst"]["complete"] for r in rows) >= 6,
        "paired_action_value_proofs_at_least_6_of_8": len(pair_complete) >= 6,
        "root_proof_matches_its_action_value": all(r["root_proof_matches_action_value"] for r in root_matches),
        "two_or_more_wd_upgrades": len(upgrades) >= 2,
        "zero_wd_regressions": len(regressions) == 0,
        "all_actions_legal": all(r["winfirst"]["legal"] and r["champion"]["legal"] for r in rows),
    }
    payload = {
        "experiment_id": "M-1058", "status": "LOCAL_SCREEN_COMPLETE",
        "frozen_positions": str(FROZEN.relative_to(ROOT)),
        "progress": str(PROGRESS.relative_to(ROOT)), "budget_ms_per_proof": BUDGET_MS,
        "rows": rows, "paired_action_value_n": len(pair_complete),
        "wd_upgrades": len(upgrades), "wd_regressions": len(regressions),
        "gates": gates, "authorize_opt_in": all(gates.values()),
        "games_invoked": 0, "default_changed": False,
        "m1038": "held_reserved_not_invoked",
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"profile": str(OUT), "gates": gates,
                      "authorize_opt_in": payload["authorize_opt_in"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
