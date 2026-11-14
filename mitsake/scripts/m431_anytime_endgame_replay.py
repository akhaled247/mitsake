"""M-431 paired anytime exact-endgame replay; M-417 train/validation only."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

from scrabble_engine.agents import SearchAgent
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.board import Board
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import Tile
from scrabble_engine.native_bridge import native_solve_exact

ROOT = Path(__file__).resolve().parents[2]
TRACE = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "traces"
STATES = {(20267171, 10), (20267202, 13), (20267238, 12)}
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
    if s["bag_count"] != 0 or sum(unseen.values()) != s["opponent_rack_size"]:
        raise ValueError("M-431 requires audited bag-empty train/validation rows")
    return PublicView(board, rack, unseen, s["opponent_rack_size"], 0,
                      tuple(s["scores"]), s["player"], lex, "wespa_double", s["consecutive_zeros"])


def move_key(move):
    return (move.kind, tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements)), move.score)


def replay_key(raw, row):
    kind, placements, score = raw
    if kind != "play":
        from scrabble_engine.moves import pass_move
        return pass_move()
    wanted = tuple(sorted((int(r), int(c), letter, bool(blank)) for r, c, letter, blank in placements))
    for candidate in row["candidates"]:
        got = tuple(sorted((p["row"], p["column"], p["letter"], bool(p["blank"])) for p in candidate["placements"]))
        if got == wanted and int(candidate["score"]) == int(score):
            return __import__("scrabble_engine.moves", fromlist=["Move"]).Move(
                "play", tuple(Placement(p["row"], p["column"], p["letter"], p["blank"]) for p in candidate["placements"]),
                int(candidate["score"]), direction=candidate["direction"], row=candidate["row"], col=candidate["column"])
    raise ValueError("frozen baseline action missing from public candidate slate")


def exact_continuation(view, move):
    game = game_from_public_view(view)
    game.apply(move)
    if game.over:
        return game.scores[view.player] - game.scores[1 - view.player]
    return native_solve_exact(game, root_player=view.player, max_rack_tiles=6).score_diff


def main():
    old = json.loads((ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-423_deadline_aware_exact_endgame_results.json").read_text(encoding="utf-8"))
    expected = {(s["seed"], s["turn_index"]): s for s in old["states"]}
    rows = {}
    for split, count in (("training", 12), ("validation", 3)):
        for i in range(1, count + 1):
            path = TRACE / f"M-417_{split}-{i:02d}.jsonl"
            for line in path.open(encoding="utf-8"):
                row = json.loads(line)
                if row.get("collection_id") == "M-417" and (row["seed"], row["turn_index"]) in STATES:
                    rows[(row["seed"], row["turn_index"])] = row
    if set(rows) != STATES or set(expected) != STATES:
        raise ValueError("frozen M-423 train/validation cohort mismatch")
    lex = get_cached_lexicon(default_lexicon_path())
    output = {"experiment_id": "M-431", "test_split_opened": False, "states": [], "total_wall_seconds": 0.0}
    start = time.perf_counter()
    for key in sorted(STATES):
        row, prior = rows[key], expected[key]
        view = to_view(row, lex)
        game = game_from_public_view(view)
        oracle = native_solve_exact(game, root_player=view.player, max_rack_tiles=6)
        baseline_results = []
        for sample in prior["samples"]:
            baseline = replay_key(sample["move"], row)
            utility = exact_continuation(view, baseline)
            baseline_results.append({"move": move_key(baseline), "continuation_utility": utility,
                                     "regret": oracle.score_diff - utility})
        treatment = []
        for rep in range(3):
            agent = SearchAgent(seed=int(row["seed"]) + int(row["turn_index"]), candidates=12, trials=8,
                rollout_depth=2, rollout_depth_ms_cap=5750, total_decision_deadline_ms=6000,
                search_cooperative_movegen_deadline=True, search_decision_deadline_reserve_ms=250,
                exact_endgame_tile_threshold=6, opponent_rack_model="uniform", reply_eval="max_score",
                exact_endgame_keep_completed_action=True,
                rollout_utility="legacy", candidate_pool="equity_score_union", depth2_inner_eval="score",
                depth2_objective="spread", depth2_transition="legacy")
            t = time.perf_counter()
            move = agent.choose(view)
            wall_ms = (time.perf_counter() - t) * 1000
            if move is None or wall_ms > 6250:
                raise ValueError(f"illegal/empty choice or wall gate failure: {wall_ms:.1f}ms")
            stats = agent.last_stats
            if stats.exact_solves == 1:
                utility = oracle.score_diff
            else:
                utility = exact_continuation(view, move)
            treatment.append({"repeat": rep, "move": move_key(move), "continuation_utility": utility,
                "regret": oracle.score_diff - utility, "decision_ms": wall_ms,
                "exact_nodes": stats.exact_nodes, "completed": stats.exact_solves == 1,
                "fallback": stats.exact_endgame_fallback})
        output["states"].append({"split": row["data_split"], "seed": key[0], "turn_index": key[1],
            "oracle_utility": oracle.score_diff, "oracle_nodes": oracle.nodes,
            "baseline": baseline_results, "treatment": treatment})
        print(f"{key[0]}:{key[1]} baseline_regret={[x['regret'] for x in baseline_results]} treatment_regret={[x['regret'] for x in treatment]}", flush=True)
    output["total_wall_seconds"] = time.perf_counter() - start
    target = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-431_anytime_exact_endgame_results.json"
    target.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "complete", "states": len(output["states"]),
        "treatment_decisions": sum(len(x["treatment"]) for x in output["states"]),
        "test_split_opened": False, "total_wall_seconds": output["total_wall_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
