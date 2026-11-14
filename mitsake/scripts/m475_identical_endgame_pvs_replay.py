"""Retrospective paired replay of M474 exact-eligible positions.

This diagnoses bounded exact-solver mode 0 vs 13 on identical states. It is
not an independent strength experiment and must not be used for promotion.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.endgame import game_from_public_view
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays, notation
from scrabble_engine.native_bridge import native_solve_exact_bounded
from scrabble_engine.tiles import Tile
from scripts.m310_candidate_audit import _public_unseen, _rack


def _board(rows: list[str]) -> Board:
    board = Board()
    for r, row in enumerate(rows):
        for c, token in enumerate(row):
            if token != ".":
                board.place(r, c, Tile(token.upper(), token.islower()))
    return board


def _key(row: dict) -> str:
    state = {
        "board": row["board_before"],
        "rack": row["acting_rack_before"],
        "scores": row["scores_before"],
        "player": row["player"],
        "opponent_rack_size": row["rack_sizes_before"][1 - int(row["player"])],
        "consecutive_zeros": row["consecutive_zeros_before"],
    }
    data = json.dumps(state, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def _load_positions(panel_dir: Path) -> list[tuple[str, dict]]:
    positions: dict[str, tuple[str, dict]] = {}
    for arm in ("control", "treatment"):
        path = panel_dir / f"M-474_{arm}.jsonl"
        streak_by_game: dict[tuple[int, int], int] = {}
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        for row in sorted(rows, key=lambda x: (int(x["game_index"]), int(x["turn_index"]))):
            game_key = (int(row["seed"]), int(row["game_index"]))
            streak = streak_by_game.get(game_key, 0)
            if row.get("agent_id") == "search" and int(row["bag_count_before"]) == 0:
                rack_sizes = row["rack_sizes_before"]
                if sum(map(int, rack_sizes)) <= 6:
                    copied = dict(row)
                    copied["consecutive_zeros_before"] = streak
                    positions.setdefault(_key(copied), (arm, copied))
            streak_by_game[game_key] = streak + 1 if int(row["move_score"]) == 0 else 0
    return sorted(positions.values(), key=lambda item: (item[1]["seed"], item[1]["game_index"], item[1]["turn_index"]))


def run(panel_dir: Path, output: Path, budgets: tuple[int, ...]) -> dict:
    lexicon = get_cached_lexicon(default_lexicon_path())
    positions = _load_positions(panel_dir)
    if not positions:
        raise RuntimeError("no exact-eligible states found in the frozen M474 traces")
    results = []
    for source_arm, row in positions:
        rack = _rack(row["acting_rack_before"])
        board = _board(row["board_before"])
        unseen = _public_unseen(row["board_before"], rack)
        opponent_size = int(row["rack_sizes_before"][1 - int(row["player"])])
        if sum(unseen.values()) != opponent_size:
            raise ValueError("unseen tile multiset does not match recorded opponent rack size")
        view = PublicView(
            board=board,
            rack=rack,
            unseen=unseen,
            opponent_rack_size=opponent_size,
            bag_count=0,
            scores=tuple(map(int, row["scores_before"])),
            player=int(row["player"]),
            lexicon=lexicon,
            endgame_mode="wespa_double",
            consecutive_zeros=int(row["consecutive_zeros_before"]),
        )
        game = game_from_public_view(view)
        legal = generate_plays(board, rack, lexicon)
        state_result = {
            "state_sha256": _key(row),
            "source_arm": source_arm,
            "seed": int(row["seed"]),
            "game_index": int(row["game_index"]),
            "turn_index": int(row["turn_index"]),
            "budget_results": [],
        }
        for budget in budgets:
            pair = []
            for root_order in (0, 13):
                started = time.perf_counter()
                solved, complete, elapsed_ms = native_solve_exact_bounded(
                    game,
                    time_budget_ms=budget,
                    root_player=game.turn,
                    max_rack_tiles=6,
                    preserve_completed_root_action=True,
                    root_order=root_order,
                )
                move = solved.move
                legal_move = move is None or move.kind == "pass" or any(
                    move.direction == candidate.direction
                    and tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in move.placements))
                    == tuple(sorted((p.row, p.col, p.letter, bool(p.is_blank)) for p in candidate.placements))
                    for candidate in legal
                )
                pair.append({
                    "root_order": root_order,
                    "complete": bool(complete),
                    "score_diff": int(solved.score_diff),
                    "nodes": int(solved.nodes),
                    "reported_elapsed_ms": float(elapsed_ms),
                    "wall_elapsed_ms": (time.perf_counter() - started) * 1000.0,
                    "legal_move": bool(legal_move),
                    "move": None if move is None else notation(board, move),
                })
            if not all(item["legal_move"] for item in pair):
                raise RuntimeError(f"illegal fallback or solution on state {state_result['state_sha256']}")
            if all(item["complete"] for item in pair) and pair[0]["score_diff"] != pair[1]["score_diff"]:
                raise RuntimeError(f"complete solvers disagree on state {state_result['state_sha256']}")
            state_result["budget_results"].append({"budget_ms": budget, "modes": pair})
        results.append(state_result)
    payload = {
        "experiment": "M-475",
        "status": "COMPLETE",
        "interpretation": "retrospective mechanism diagnostic only; no strength or promotion claim",
        "budgets_ms": list(budgets),
        "position_count": len(results),
        "positions": results,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--panel-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--budgets-ms", default="100,300,900")
    args = parser.parse_args()
    budgets = tuple(int(value) for value in args.budgets_ms.split(","))
    if not budgets or any(value <= 0 for value in budgets) or len(set(budgets)) != len(budgets):
        parser.error("budgets must be distinct positive integers")
    payload = run(args.panel_dir, args.output, budgets)
    print(json.dumps({"status": payload["status"], "positions": payload["position_count"], "budgets_ms": budgets}))


if __name__ == "__main__":
    main()
