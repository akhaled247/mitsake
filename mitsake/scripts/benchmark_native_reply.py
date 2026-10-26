"""EX-008 crowded reply microbench: 20× generate_plays_max_score (after_one_greedy)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import os
import statistics
import time
from pathlib import Path

from scrabble_engine.lexicon import load_wordlist
from scrabble_engine.moves import generate_plays_max_score
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

ROOT = Path(__file__).resolve().parents[1]
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
ENABLE = ROOT / "lexicons" / "enable1.txt"
REPEATS = 20
WARMUP = 3
OUTER = 5


def bench(use_native: bool) -> tuple[float, float, int, int]:
    if use_native:
        os.environ["SCRABBLE_NATIVE"] = "1"
    else:
        os.environ.pop("SCRABBLE_NATIVE", None)
    lexicon = load_wordlist(ENABLE)
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view()
    board, rack = view.board, view.rack
    for _ in range(WARMUP):
        generate_plays_max_score(board, rack, lexicon)
    walls: list[float] = []
    last_count = 0
    for _ in range(OUTER):
        started = time.perf_counter()
        for _ in range(REPEATS):
            summary = generate_plays_max_score(board, rack, lexicon)
            last_count = summary.count
        walls.append(time.perf_counter() - started)
    total_wall = statistics.mean(walls)
    per_call = total_wall / REPEATS
    gens_per_s = REPEATS / total_wall
    return per_call, gens_per_s, last_count, REPEATS


def packing_overhead() -> float:
    """Mean ms to pack board + cross masks (Python side, per call)."""
    from scrabble_engine.native_bridge import pack_board_cells, pack_cross_masks

    lexicon = load_wordlist(ENABLE)
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view()
    board = view.board
    for _ in range(WARMUP):
        pack_board_cells(board)
        pack_cross_masks(board, lexicon)
    walls: list[float] = []
    for _ in range(OUTER):
        started = time.perf_counter()
        for _ in range(REPEATS):
            pack_board_cells(board)
            pack_cross_masks(board, lexicon)
        walls.append(time.perf_counter() - started)
    return (statistics.mean(walls) / REPEATS) * 1000


def main() -> None:
    pack_ms = packing_overhead()
    py_call, py_gps, count, n = bench(False)
    native_call, native_gps, count_n, _ = bench(True)
    assert count == count_n
    speedup = py_call / native_call if native_call > 0 else 0.0
    print(f"position: after_one_greedy_opening")
    print(f"repeats per run: {REPEATS}, outer runs: {OUTER}, warmup: {WARMUP}")
    print(f"legal reply count (per rack): {count}")
    print(f"python:  {py_call*1000:.2f} ms/call  ({py_gps:.2f} gens/s)")
    print(f"native:  {native_call*1000:.2f} ms/call  ({native_gps:.2f} gens/s)")
    print(f"pack board+masks (python only): {pack_ms:.3f} ms/call")
    print(f"speedup (python/native per-call): {speedup:.2f}x")
    print(f"gate >=1.5x: {'PASS' if speedup >= 1.5 else 'FAIL'}")


if __name__ == "__main__":
    main()
