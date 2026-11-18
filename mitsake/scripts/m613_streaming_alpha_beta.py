"""M613: controlled materialized versus streaming exact-search comparison."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m556_scrabble_signaling_tree_compiler import build_game
from m557_exact_spread_tail_feasibility_retry1 import action_key, rebuild_board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.native_bridge import native_solve_exact_bounded_diagnostic
from scrabble_engine.game import Game

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-613_streaming_alpha_beta_results.json"
ARMS = {
    "A": {"internal_order": 0, "streaming": False},
    "B": {"internal_order": 4, "streaming": False},
    "C": {"internal_order": 4, "streaming": True},
}


def make_branches(lex):
    board = rebuild_board(lex)
    branches = []
    for root_pos in ("8K", "H11"):
        for draw in ("D", "E"):
            for reply_pos in ("N2", "14B"):
                bag = ["E", "D"] if draw == "D" else ["D", "E"]
                game = build_game(board, lex, "MKNOSYZ", bag)
                root_move = parse_macondo_play_line(game.board, f"{root_pos} .ITZ", lex)
                game.apply(root_move)
                if draw not in [tile.letter for tile in game.racks[0]]:
                    raise AssertionError((root_pos, draw, "root did not draw selected tile"))
                reply = parse_macondo_play_line(game.board, f"{reply_pos} JELL", lex)
                game.apply(reply)
                if game.bag or game.tile_total() != 100 or sum(map(len, game.racks)) != 12:
                    raise AssertionError((root_pos, draw, reply_pos, "invalid exact tail state"))
                branches.append(((root_pos, draw, reply_pos), game))
    return branches


def persist(payload):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)


def main():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    branches = make_branches(lex)
    rows = []
    payload = {
        "experiment_id": "M-613",
        "status": "RUNNING",
        "arms": ARMS,
        "time_budget_ms": 6000,
        "repetitions_per_branch_arm": 2,
        "branches_expected": 8,
        "rows": rows,
    }
    persist(payload)
    total = len(branches) * len(ARMS) * 2
    for branch_index, (branch_key, base_game) in enumerate(branches):
        for repetition in range(2):
            rotated = list(ARMS)
            shift = (branch_index + repetition) % len(rotated)
            order = rotated[shift:] + rotated[:shift]
            for arm in order:
                game = Game.from_dict(base_game.to_dict(), lex)
                started = time.perf_counter()
                result, complete, elapsed_ms, stats = native_solve_exact_bounded_diagnostic(
                    game,
                    time_budget_ms=6000,
                    root_player=0,
                    max_rack_tiles=12,
                    preserve_completed_root_action=False,
                    root_order=0,
                    **ARMS[arm],
                )
                row = {
                    "branch_index": branch_index,
                    "branch": list(branch_key),
                    "repetition": repetition,
                    "arm": arm,
                    "arm_order": order,
                    "complete": bool(complete),
                    "score_diff": result.score_diff if complete else None,
                    "best_action": action_key(result.move) if complete else None,
                    "nodes": result.nodes,
                    "elapsed_ms": float(elapsed_ms),
                    "wall_ms": (time.perf_counter() - started) * 1000.0,
                    **stats,
                }
                rows.append(row)
                payload["completed_calls"] = len(rows)
                payload["last_row"] = row
                persist(payload)
                print(f"[{len(rows)}/{total}] {branch_key} rep={repetition} arm={arm} "
                      f"complete={complete} elapsed={elapsed_ms:.1f}ms nodes={result.nodes} "
                      f"generated={stats['generated_actions']} cutoff_nodes={stats['streamed_cutoff_nodes']}",
                      flush=True)
    payload["status"] = "COMPLETE" if len(rows) == total else "INCOMPLETE"
    payload.pop("last_row", None)
    persist(payload)
    print(json.dumps({"status": payload["status"], "calls": len(rows), "output": str(OUT)}, indent=2))


if __name__ == "__main__":
    main()
