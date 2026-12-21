"""External Quackle-to-Mitsake decision bridge for M627; never a product entry point."""

from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

MITSAKE_ROOT = Path(r"C:\GitHub\scrabble\mitsake")
sys.path.insert(0, str(MITSAKE_ROOT))

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.tiles import Tile


LEXICON = load_wordlist(MITSAKE_ROOT / "lexicons" / "nwl23.txt")
SOURCE_WORDS = sum(1 for _ in (MITSAKE_ROOT / "lexicons" / "nwl23.txt").open(encoding="utf-8"))
SEED = int(os.environ.get("M627_GAME_SEED", "1"))
AGENT = SearchAgent(
    seed=SEED,
    candidates=6,
    trials=4,
    rollout_depth=int(os.environ.get("M1126_ROLLOUT_DEPTH", "1")),
    rollout_depth_ms_cap=2000.0,
    exact_endgame=True,
    exact_endgame_tile_threshold=6,
    candidate_pool="equity",
    reject_score_sacrifice_override=True,
    total_decision_deadline_ms=2000.0,
    search_cooperative_movegen_deadline=True,
)


def _view(data: dict) -> PublicView:
    board = Board()
    board.grid = []
    for row in data["board"]:
        cells = []
        for cell in row:
            if cell == ".":
                cells.append(None)
            else:
                cells.append(Tile(cell.upper(), cell.islower()))
        board.grid.append(cells)
    board._placed_count = sum(cell is not None for row in board.grid for cell in row)
    unseen = Counter({str(k): int(v) for k, v in data["unseen"].items() if int(v) > 0})
    rack = tuple(Tile(x.upper(), x == "?") for x in data["rack"])
    return PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=int(data["opponent_rack_size"]),
        bag_count=int(data["bag_count"]),
        scores=(int(data["scores"][0]), int(data["scores"][1])),
        player=0,
        lexicon=LEXICON,
        endgame_mode="wespa_double",
        consecutive_zeros=int(data["consecutive_zeros"]),
    )


def _move_payload(move, elapsed_ms: float) -> dict:
    return {
        "kind": move.kind,
        "direction": move.direction,
        "row": move.row,
        "col": move.col,
        "placements": [
            {
                "row": p.row,
                "col": p.col,
                "letter": p.letter,
                "is_blank": bool(p.is_blank),
            }
            for p in move.placements
        ],
        "exchange": list(move.exchange),
        "main_word": move.main_word,
        "score": move.score,
        "elapsed_ms": elapsed_ms,
        "decision_index": AGENT.decision_index - 1,
    }


print(json.dumps({
    "ready": True,
    "source_words": SOURCE_WORDS,
    "playable_words": len(LEXICON.words),
    "rollout_depth": AGENT.rollout_depth,
    "candidates": AGENT.candidates,
    "trials": AGENT.trials,
    "rollout_depth_ms_cap": AGENT.rollout_depth_ms_cap,
    "total_decision_deadline_ms": AGENT.total_decision_deadline_ms,
}), flush=True)
for line in sys.stdin:
    try:
        request = json.loads(line)
        view = _view(request)
        remaining_ms = float(request.get("remaining_ms", 60000.0))
        if remaining_ms <= 0.0:
            raise RuntimeError("cumulative game clock exhausted before decision")
        AGENT.total_decision_deadline_ms = min(2000.0, remaining_ms)
        started = time.perf_counter()
        move = AGENT.choose(view)
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        print(json.dumps(_move_payload(move, elapsed_ms), separators=(",", ":")), flush=True)
    except Exception as exc:  # Keep protocol errors explicit and fail the game.
        print(json.dumps({"error": f"{type(exc).__name__}: {exc}"}), flush=True)

