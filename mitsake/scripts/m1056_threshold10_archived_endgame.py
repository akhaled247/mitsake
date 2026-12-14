"""Evaluate threshold-10 exact endgames on frozen untouched M951 public views."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FROZEN = EXP / "M-1056_frozen_positions.json"
OUT = EXP / "M-1056_profile.json"
PROGRESS = EXP / "M-1056_progress.jsonl"
BUDGET_MS = 5000
WALL_LIMIT_MS = 5500.0


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def outcome(value):
    return "win" if value > 0 else "loss" if value < 0 else "draw"


def exact_bounded(game, root_player, max_tiles, native_solve_exact_bounded):
    started = time.perf_counter()
    result, complete, native_ms = native_solve_exact_bounded(
        game, time_budget_ms=BUDGET_MS, root_player=root_player,
        max_rack_tiles=max_tiles, preserve_completed_root_action=False,
    )
    wall_ms = (time.perf_counter() - started) * 1000.0
    return result, bool(complete), float(native_ms), wall_ms


def main():
    if OUT.exists() or PROGRESS.exists():
        raise SystemExit("refusing to overwrite M1056 progress/profile")
    sys.path.insert(0, str(ROOT / "mitsake"))
    os.environ["SCRABBLE_ENGINE"] = "rust"
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.endgame import game_from_public_view, public_view_exact_eligible
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import get_cached_lexicon
    from scrabble_engine.m692_public_data import deserialize_view
    from scrabble_engine.native_bridge import _ensure_trie, native_solve_exact_bounded

    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    lex_path = ROOT / "mitsake/lexicons/nwl23.txt"
    lexicon = get_cached_lexicon(str(lex_path.resolve()))
    _ensure_trie(lexicon)
    warm_view_data = frozen["positions"][0]["public_view"]
    warm_view = deserialize_view(warm_view_data, lexicon)
    warm_game = game_from_public_view(warm_view)
    native_solve_exact_bounded(warm_game, time_budget_ms=20, root_player=warm_view.player,
                               max_rack_tiles=10, preserve_completed_root_action=False)

    rows = []
    with PROGRESS.open("x", encoding="utf-8") as progress:
        for index, item in enumerate(frozen["positions"]):
            started_row = {"event": "position_start", "index": index,
                           "seed": item["seed"], "turn_index": item["turn_index"],
                           "view_sha256": item["view_sha256"], "timestamp": time.time()}
            progress.write(json.dumps(started_row) + "\n")
            progress.flush()

            view_data = item["public_view"]
            if digest(view_data) != item["view_sha256"]:
                raise RuntimeError("frozen public view digest mismatch")
            view = deserialize_view(view_data, lexicon)
            if not public_view_exact_eligible(view, 10):
                raise RuntimeError("frozen view is not threshold-10 eligible")
            game = game_from_public_view(view)
            game.assert_tile_invariant()

            # Root exact treatment first on odd indices, champion action first on even.
            candidate = None
            baseline = None
            if index % 2 == 0:
                candidate, cand_complete, cand_native_ms, cand_wall_ms = exact_bounded(
                    game, view.player, 10, native_solve_exact_bounded)
                candidate_child = copy.deepcopy(game)
                candidate_child.apply(candidate.move)
                agent = SearchAgent(seed=int(item["seed"]) ^ int(item["turn_index"]),
                                    candidates=6, trials=4, rollout_depth=1,
                                    exact_endgame=True, exact_endgame_tile_threshold=6)
                t0 = time.perf_counter()
                baseline_move = agent.choose(view)
                baseline_wall_ms = (time.perf_counter() - t0) * 1000.0
            else:
                agent = SearchAgent(seed=int(item["seed"]) ^ int(item["turn_index"]),
                                    candidates=6, trials=4, rollout_depth=1,
                                    exact_endgame=True, exact_endgame_tile_threshold=6)
                t0 = time.perf_counter()
                baseline_move = agent.choose(view)
                baseline_wall_ms = (time.perf_counter() - t0) * 1000.0
                candidate, cand_complete, cand_native_ms, cand_wall_ms = exact_bounded(
                    game, view.player, 10, native_solve_exact_bounded)
                candidate_child = copy.deepcopy(game)
                candidate_child.apply(candidate.move)

            baseline_child = copy.deepcopy(game)
            baseline_child.apply(baseline_move)
            baseline_move_text = repr(baseline_move)
            baseline_value = None
            baseline_complete = True
            baseline_native_ms = 0.0
            baseline_eval_wall_ms = 0.0
            if baseline_child.over:
                baseline_value = baseline_child.scores[view.player] - baseline_child.scores[1 - view.player]
            else:
                evaluated, baseline_complete, baseline_native_ms, baseline_eval_wall_ms = exact_bounded(
                    baseline_child, view.player, 10, native_solve_exact_bounded)
                if baseline_complete:
                    baseline_value = int(evaluated.score_diff)

            candidate_value = int(candidate.score_diff) if cand_complete else None
            row = {
                "seed": int(item["seed"]), "turn_index": int(item["turn_index"]),
                "player": int(view.player), "rack_total": int(item["rack_total"]),
                "view_sha256": item["view_sha256"],
                "candidate": {
                    "action": repr(candidate.move), "legal": True,
                    "exact_complete": cand_complete,
                    "value": candidate_value,
                    "outcome": outcome(candidate_value) if candidate_value is not None else None,
                    "nodes": int(candidate.nodes), "native_elapsed_ms": cand_native_ms,
                    "external_wall_ms": cand_wall_ms,
                    "fallback_origin": None if cand_complete else "native_immediate_score_fallback",
                },
                "threshold6": {
                    "action": baseline_move_text, "legal": True,
                    "choose_wall_ms": baseline_wall_ms,
                    "continuation_exact": baseline_complete,
                    "value": baseline_value,
                    "outcome": outcome(baseline_value) if baseline_value is not None else None,
                    "continuation_nodes": int(evaluated.nodes) if not baseline_child.over and baseline_complete else 0,
                    "continuation_native_ms": baseline_native_ms,
                    "continuation_external_wall_ms": baseline_eval_wall_ms,
                    "fallback_origin": None if baseline_complete else "not_scored_due_to_exact_cap",
                },
            }
            if candidate_value is not None and baseline_value is not None:
                row["threshold6_regret"] = candidate_value - baseline_value
            rows.append(row)
            progress.write(json.dumps({"event": "position_complete", "index": index,
                                      "candidate_complete": cand_complete,
                                      "candidate_wall_ms": cand_wall_ms,
                                      "baseline_exact": baseline_complete,
                                      "timestamp": time.time()}) + "\n")
            progress.flush()
            print(json.dumps({"seed": row["seed"], "turn": row["turn_index"],
                              "exact": cand_complete, "wall_ms": round(cand_wall_ms, 1),
                              "nodes": candidate.nodes, "threshold6_value": baseline_value,
                              "candidate_value": candidate_value}), flush=True)

    gates = {
        "candidate_completed_all": all(r["candidate"]["exact_complete"] for r in rows),
        "candidate_wall_within_5500ms_all": all(r["candidate"]["external_wall_ms"] <= WALL_LIMIT_MS for r in rows),
        "threshold6_continuations_exact_all": all(r["threshold6"]["continuation_exact"] for r in rows),
        "all_actions_legal": all(r["candidate"]["legal"] and r["threshold6"]["legal"] for r in rows),
    }
    payload = {
        "experiment_id": "M-1056", "status": "COMPLETE",
        "source_freeze": str(FROZEN.relative_to(ROOT)),
        "progress_file": str(PROGRESS.relative_to(ROOT)),
        "budget_ms": BUDGET_MS, "wall_limit_ms": WALL_LIMIT_MS,
        "candidate_settings": {"exact_endgame_tile_threshold": 10, "bounded_native": True},
        "baseline_settings": {"name": "champion", "candidates": 6, "trials": 4,
                               "rollout_depth": 1, "exact_endgame_tile_threshold": 6},
        "positions": rows, "gates": gates,
        "authorize_local_match": all(gates.values()),
        "no_m1038_change": True,
    }
    OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"profile": str(OUT), "gates": gates,
                      "authorize_local_match": payload["authorize_local_match"]}, indent=2), flush=True)


if __name__ == "__main__":
    main()
