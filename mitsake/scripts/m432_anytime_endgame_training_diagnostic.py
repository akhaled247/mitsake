"""One-shot M432 training diagnostic; never reads validation traces."""
from __future__ import annotations

import json
import os
import statistics
import time
from collections import defaultdict
from pathlib import Path

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.native_bridge import native_solve_exact
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRACE = VAULT / "traces" / "M-432_training-01.jsonl"
SEEDS = set(range(20267255, 20267260))
ANALYSIS_CAP_SECONDS = 3600.0
os.environ["SCRABBLE_ENGINE"] = "rust"


def to_view(row, lex):
    s = row["public_state"]
    board = Board()
    for r, line in enumerate(s["board"]):
        for c, token in enumerate(line):
            if token != ".":
                board.place(r, c, Tile(token.upper(), token.islower()))
    rack = tuple(Tile("?", True) if t == "?" else Tile(t.upper(), t.islower()) for t in s["own_rack"])
    unseen = {k: int(v) for k, v in s["unseen_counts"].items() if v}
    if s["bag_count"] != 0 or sum(unseen.values()) != int(s["opponent_rack_size"]):
        raise ValueError("row is not a public bag-empty exact state")
    if len(rack) + int(s["opponent_rack_size"]) > 6:
        raise ValueError("row exceeds the preregistered six-tile threshold")
    return PublicView(board, rack, unseen, int(s["opponent_rack_size"]), 0,
                      tuple(s["scores"]), int(s["player"]), lex, s["endgame_mode"],
                      int(s["consecutive_zeros"]))


def action_key(move):
    return (move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements)), move.score)


def continuation_utility(view, move):
    game = game_from_public_view(view)
    game.apply(move)
    if game.over:
        return game.scores[view.player] - game.scores[1 - view.player]
    return native_solve_exact(game, root_player=view.player, max_rack_tiles=6).score_diff


def main():
    audit = json.loads((VAULT / "M-432_public_trace_audit.json").read_text(encoding="utf-8"))
    if audit["status"] != "PASS" or audit["splits"]["validation"]["eligible_exact_rows"] != 0:
        raise ValueError("M432 eligibility addendum no longer matches audited split")
    lex = get_cached_lexicon(default_lexicon_path())
    rows = []
    for line_no, line in enumerate(TRACE.open(encoding="utf-8"), 1):
        row = json.loads(line)
        state = row["public_state"]
        if row.get("data_split") != "training" or int(row["seed"]) not in SEEDS:
            raise ValueError("training trace contains an unregistered row")
        if state["bag_count"] == 0 and len(state["own_rack"]) + int(state["opponent_rack_size"]) <= 6:
            rows.append((line_no, row))
    expected = int(audit["splits"]["training"]["eligible_exact_rows"])
    if len(rows) != expected:
        raise ValueError(f"eligible training row count changed: {len(rows)} != {expected}")

    output = {"experiment_id": "M-432", "analysis": "training_diagnostic_only",
              "test_paths_opened": False, "validation_trace_read": False,
              "training_group_count": len({int(row["seed"]) for _, row in rows}),
              "eligible_rows": [], "total_wall_seconds": 0.0}
    started_all = time.perf_counter()
    group_delta = defaultdict(list)
    for index, (line_no, row) in enumerate(rows):
        if time.perf_counter() - started_all >= ANALYSIS_CAP_SECONDS:
            raise TimeoutError("M432 training diagnostic reached its one-hour cap")
        view = to_view(row, lex)
        root = game_from_public_view(view)
        root_started = time.perf_counter()
        oracle = native_solve_exact(root, root_player=view.player, max_rack_tiles=6)
        oracle_ms = (time.perf_counter() - root_started) * 1000
        arms = {}
        order = (False, True) if index % 2 == 0 else (True, False)
        for keep_incumbent in order:
            agent = SearchAgent(seed=int(row["seed"]) + int(row["turn_index"]), candidates=12, trials=8,
                rollout_depth=2, rollout_depth_ms_cap=5750, total_decision_deadline_ms=6000,
                search_cooperative_movegen_deadline=True, search_decision_deadline_reserve_ms=250,
                exact_endgame_tile_threshold=6, exact_endgame_keep_completed_action=keep_incumbent,
                opponent_rack_model="uniform", reply_eval="max_score", rollout_utility="legacy",
                candidate_pool="equity_score_union", depth2_inner_eval="score", depth2_objective="spread",
                depth2_transition="legacy")
            t = time.perf_counter()
            move = agent.choose(view)
            decision_ms = (time.perf_counter() - t) * 1000
            if move is None:
                raise ValueError(f"empty choice at training trace line {line_no}")
            utility = oracle.score_diff if agent.last_stats.exact_solves == 1 else continuation_utility(view, move)
            arms["treatment" if keep_incumbent else "baseline"] = {
                "move": action_key(move), "continuation_utility": utility,
                "regret": oracle.score_diff - utility, "decision_ms": decision_ms,
                "exact_completed": agent.last_stats.exact_solves == 1,
                "incomplete": agent.last_stats.exact_endgame_fallback,
            }
        delta = arms["treatment"]["regret"] - arms["baseline"]["regret"]
        group_delta[int(row["seed"])].append(delta)
        output["eligible_rows"].append({"line": line_no, "seed": int(row["seed"]),
            "turn_index": int(row["turn_index"]), "root_utility": oracle.score_diff,
            "oracle_nodes": oracle.nodes, "oracle_ms": oracle_ms, "baseline": arms["baseline"],
            "treatment": arms["treatment"], "paired_regret_change": delta})
        print(f"{row['seed']}:{row['turn_index']} baseline={arms['baseline']['regret']} treatment={arms['treatment']['regret']} delta={delta}", flush=True)
    output["game_group_mean_regret_change"] = {
        str(seed): statistics.mean(values) for seed, values in sorted(group_delta.items())}
    output["game_macro_mean_regret_change"] = statistics.mean(output["game_group_mean_regret_change"].values())
    output["total_wall_seconds"] = time.perf_counter() - started_all
    target = VAULT / "M-432_training_diagnostic_results.json"
    target.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "complete", "eligible_rows": len(rows),
        "independent_training_groups": len(group_delta),
        "game_macro_mean_regret_change": output["game_macro_mean_regret_change"],
        "validation_trace_read": False, "wall_seconds": output["total_wall_seconds"]}, sort_keys=True))


if __name__ == "__main__":
    main()
