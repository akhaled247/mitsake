"""M557: bounded exact spread-tail feasibility on eight Scrabble branches."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT / "mitsake" / "scripts"))

from m554_signaling_mix_reproduction import TRANSCRIPT, apply_to_board
from m556_scrabble_signaling_tree_compiler import build_game
from scrabble_engine.board import Board
from scrabble_engine.endgame import solve_exact
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.native_bridge import native_solve_exact_bounded

OUT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-557_exact_spread_tail_feasibility_retry1.json"


def rebuild_board(lex):
    board = Board()
    for pos, word, expected in TRANSCRIPT:
        move = parse_macondo_play_line(board, f"{pos} {word}", lex)
        if move.score != expected:
            raise AssertionError((pos, word, move.score, expected))
        apply_to_board(board, move, lex)
    return board


def action_key(move):
    if move is None:
        return None
    return (
        move.kind,
        tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)),
        tuple(sorted(move.exchange)),
    )


def python_oracle(state_path: Path, timeout_s: float) -> dict:
    try:
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--python-oracle", str(state_path)],
            cwd=ROOT / "mitsake",
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {"status": "PYTHON_ORACLE_TIMEOUT"}
    if proc.returncode != 0:
        return {"status": "PYTHON_ORACLE_ERROR", "returncode": proc.returncode, "stderr": proc.stderr[-2000:]}
    return json.loads(proc.stdout)


def run_worker(state_path: Path) -> None:
    data = json.loads(state_path.read_text(encoding="utf-8"))
    lex = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.from_dict(data, lex)
    result = solve_exact(game, root_player=0, tile_threshold=12)
    print(json.dumps({"status": "PYTHON_ORACLE_COMPLETE", "score_diff": result.score_diff,
                      "move_key": action_key(result.move), "nodes": result.nodes}))


def main() -> None:
    lex = get_cached_lexicon(str(default_lexicon_path()))
    board = rebuild_board(lex)
    branches = []
    with tempfile.TemporaryDirectory(prefix="mitsake_m557_") as temp:
        tempdir = Path(temp)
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
                    if game.bag or game.tile_total() != 100 or len(game.racks[0]) + len(game.racks[1]) != 12:
                        raise AssertionError((root_pos, draw, reply_pos, "invalid exact tail state"))

                    started = time.perf_counter()
                    native, complete, elapsed_ms = native_solve_exact_bounded(
                        game,
                        time_budget_ms=6000,
                        root_player=0,
                        max_rack_tiles=12,
                    )
                    native_wall_s = time.perf_counter() - started
                    row = {
                        "root_move": root_pos,
                        "hidden_draw": draw,
                        "opponent_reply": reply_pos,
                        "scores_at_tail": list(game.scores),
                        "rack_sizes": [len(r) for r in game.racks],
                        "native_complete": bool(complete),
                        "native_score_diff": native.score_diff if complete else None,
                        "native_best_action": action_key(native.move) if complete else None,
                        "native_nodes": native.nodes,
                        "native_elapsed_ms": float(elapsed_ms),
                        "native_process_wall_s": native_wall_s,
                        "python_oracle": None,
                    }
                    if complete:
                        state_path = tempdir / f"state_{len(branches):02d}.json"
                        state_path.write_text(json.dumps(game.to_dict()), encoding="utf-8")
                        oracle = python_oracle(state_path, timeout_s=30.0)
                        row["python_oracle"] = oracle
                        if oracle.get("status") == "PYTHON_ORACLE_COMPLETE":
                            row["score_parity"] = oracle["score_diff"] == row["native_score_diff"]
                            row["action_parity"] = oracle["move_key"] == row["native_best_action"]
                            if not row["score_parity"] or not row["action_parity"]:
                                raise AssertionError(("python_native_parity", row))
                    branches.append(row)

    passed = len(branches) == 8 and all(
        b["native_complete"] and b["python_oracle"]
        and b["python_oracle"].get("status") == "PYTHON_ORACLE_COMPLETE"
        and b.get("score_parity") and b.get("action_parity")
        and b["native_elapsed_ms"] <= 6000
        for b in branches
    )
    result = {
        "experiment_id": "M-557-retry1",
        "status": "PASS_EXACT_SPREAD_TAIL_FEASIBILITY_RETRY1" if passed else "FAIL_EXACT_SPREAD_TAIL_FEASIBILITY_RETRY1",
        "branches_expected": 8,
        "branches_completed": len(branches),
        "native_exact_completed": sum(b["native_complete"] for b in branches),
        "python_oracle_completed": sum(bool(b["python_oracle"] and b["python_oracle"].get("status") == "PYTHON_ORACLE_COMPLETE") for b in branches),
        "native_python_action_value_parity": sum(bool(b.get("score_parity") and b.get("action_parity")) for b in branches),
        "branches": branches,
        "interpretation": "bounded exact score-spread feasibility only; source payoff matrix unused; no strength evidence",
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "branches"}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--python-oracle":
        run_worker(Path(sys.argv[2]))
    else:
        main()
