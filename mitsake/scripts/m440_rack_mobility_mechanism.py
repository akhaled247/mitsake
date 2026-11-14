"""Synthetic-fixture diagnostic of leave-rack legal-move mobility."""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import Move, generate_plays, tie_key
from scrabble_engine.tiles import Tile

DRAW = "E?ORNST"
RACKS = ("AEINRST", "?AEINRT")


def _rack(text: str) -> list[Tile]:
    return [Tile("?", True) if char == "?" else Tile(char) for char in text]


def _apply(board: Board, move: Move) -> Board:
    result = board.copy()
    for placement in move.placements:
        result.place(placement.row, placement.col, Tile(placement.letter, placement.is_blank))
    return result


def _legal_word_move(board: Board, rack: list[Tile], lexicon, word: str, *, center=False) -> Move:
    moves = generate_plays(board, rack, lexicon)
    matches = [move for move in moves if move.main_word == word]
    if center:
        matches = [move for move in matches if any((p.row, p.col) == (7, 7) for p in move.placements)]
    if not matches:
        raise RuntimeError(f"could not construct legal fixture move {word}")
    return min(matches, key=tie_key)


def fixtures(lexicon):
    board = Board()
    board = _apply(board, _legal_word_move(board, _rack("CAT"), lexicon, "CAT", center=True))
    board = _apply(board, _legal_word_move(board, _rack("PLNE"), lexicon, "PLANE"))
    boards = [board]
    for letters in ("SATERIN", "AOEINRS"):
        plays = generate_plays(board, _rack(letters), lexicon)
        if not plays:
            raise RuntimeError(f"fixture extension rack has no plays: {letters}")
        next_move = max(plays, key=lambda move: (move.score, tie_key(move)))
        board = _apply(board, next_move)
        boards.append(board)
    return [(shape, rack, candidate_board.copy())
            for shape, candidate_board in enumerate(boards)
            for rack in RACKS]


def _spearman(xs: list[float], ys: list[float]) -> float:
    def ranks(values):
        order = sorted(range(len(values)), key=values.__getitem__)
        out = [0.0] * len(values)
        i = 0
        while i < len(order):
            j = i + 1
            while j < len(order) and values[order[j]] == values[order[i]]:
                j += 1
            rank = (i + 1 + j) / 2.0
            for k in range(i, j):
                out[order[k]] = rank
            i = j
        return out
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    covariance = sum((x - mx) * (y - my) for x, y in zip(rx, ry))
    denom = math.sqrt(sum((x - mx) ** 2 for x in rx) * sum((y - my) ** 2 for y in ry))
    return covariance / denom if denom else 0.0


def _state_measure(board: Board, rack: list[Tile], lexicon):
    root_plays = generate_plays(board, rack, lexicon)
    slate = _rank_search_candidates(root_plays, _view(board, rack, lexicon), candidates=12,
                                    candidate_pool="equity_score_union")
    rows = []
    for move in slate:
        leave_letters = remaining_letters(rack, move.placements)
        leave_rack = _rack("".join(leave_letters))
        next_board = _apply(board, move)
        mobility = len(generate_plays(next_board, leave_rack, lexicon))
        draw_count = min(7 - len(leave_rack), len(DRAW))
        next_rack = leave_rack + _rack(DRAW[:draw_count])
        next_turn_slate = len(generate_plays(next_board, next_rack, lexicon))
        rows.append((move, mobility, next_turn_slate))
    if not rows:
        return None
    by_score = max(rows, key=lambda row: (row[0].score, tie_key(row[0])))
    by_equity = max(rows, key=lambda row: (equity(board, rack, row[0], lexicon_name=lexicon.name),
                                           row[0].score, tie_key(row[0])))
    by_mobility = max(rows, key=lambda row: (row[1], equity(board, rack, row[0], lexicon_name=lexicon.name),
                                             row[0].score, tie_key(row[0])))
    return {
        "root_slate": len(slate),
        "candidate_evaluations": len(rows),
        "spearman_leave_mobility_vs_next_slate": _spearman([r[1] for r in rows], [r[2] for r in rows]),
        "greedy_next_slate": by_score[2],
        "equity_next_slate": by_equity[2],
        "mobility_next_slate": by_mobility[2],
        "mobility_proxy_value": by_mobility[1],
        "mobility_strictly_beats_greedy": by_mobility[2] > by_score[2],
    }


def _view(board, rack, lexicon):
    from collections import Counter
    from scrabble_engine.game import PublicView
    return PublicView(board.copy(), tuple(rack), Counter(), 7, 20, (0, 0), 0, lexicon, "double", 0)


def main():
    lexicon = get_cached_lexicon(default_lexicon_path())
    cases = fixtures(lexicon)
    started = time.perf_counter()
    measurements = []
    pooled_x, pooled_y = [], []
    for shape, rack_text, board in cases:
        result = _state_measure(board, _rack(rack_text), lexicon)
        if result is None:
            continue
        measurements.append({"shape": shape, "rack_type": "blank" if "?" in rack_text else "no_blank", **result})
        # Recompute the rank pairs only for compact aggregate Spearman reporting.
        root_plays = generate_plays(board, _rack(rack_text), lexicon)
        slate = _rank_search_candidates(root_plays, _view(board, _rack(rack_text), lexicon), candidates=12,
                                        candidate_pool="equity_score_union")
        for move in slate:
            leave = _rack("".join(remaining_letters(_rack(rack_text), move.placements)))
            next_board = _apply(board, move)
            pooled_x.append(len(generate_plays(next_board, leave, lexicon)))
            count = min(7 - len(leave), len(DRAW))
            pooled_y.append(len(generate_plays(next_board, leave + _rack(DRAW[:count]), lexicon)))
    elapsed = time.perf_counter() - started
    strict = sum(row["mobility_strictly_beats_greedy"] for row in measurements)
    rho = _spearman(pooled_x, pooled_y)
    result = {
        "experiment_id": "M-440",
        "status": "MECHANISM_DIAGNOSTIC_COMPLETE",
        "fixture_count": len(measurements),
        "candidate_evaluations": sum(row["candidate_evaluations"] for row in measurements),
        "pooled_spearman_leave_mobility_vs_next_slate": rho,
        "fixtures_mobility_beats_greedy": strict,
        "runtime_seconds": round(elapsed, 3),
        "measurements": measurements,
        "analysis_scope": "synthetic legal-board fixtures only; no game seeds or historical traces",
    }
    output = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M-440_rack_mobility_mechanism_diagnostic.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "fixture_count": result["fixture_count"],
                      "candidate_evaluations": result["candidate_evaluations"], "spearman": rho,
                      "fixtures_mobility_beats_greedy": strict, "runtime_seconds": result["runtime_seconds"]}, sort_keys=True))


if __name__ == "__main__":
    main()
