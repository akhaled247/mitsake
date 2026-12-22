"""M1324 bounded conditional leave-census math and throughput preflight.

Only aggregate counts/timing are written. Board positions, racks, leaves, and
per-leave values stay in memory and are never serialized.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
OUTPUT = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments" / "M1324_conditional_leave_census_preflight.json"
GAME_SEEDS = tuple(range(13240001, 13240013))
RACK_SAMPLE_SEED = 13240210
RACKS_PER_BOARD = 500
MAX_SECONDS = 120.0

sys.path.insert(0, str(ROOT))

from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.moves import pass_move  # noqa: E402
from scrabble_engine.native_bridge import native_best_play, native_max_play_score  # noqa: E402
from scrabble_engine.tiles import Tile, make_bag  # noqa: E402


def verify_physical_multiplicity() -> int:
    """Check C(rack_count, leave_count) against physical-index conditioning."""
    bag = ("A", "A", "A", "B", "B", "C", "D")
    rack_size = 4

    def value(indices: tuple[int, ...]) -> int:
        counts = Counter(bag[i] for i in indices)
        return (counts["A"] ** 2 + 3 * counts["B"] + 7 * counts["C"]
                + 2 * counts["D"] + counts["A"] * counts["B"])

    full_racks = list(itertools.combinations(range(len(bag)), rack_size))
    tested = 0
    for size in (1, 2, 3):
        for fixed in itertools.combinations(range(len(bag)), size):
            leave = Counter(bag[i] for i in fixed)
            weighted_num = 0
            weighted_den = 0
            for rack in full_racks:
                rack_counts = Counter(bag[i] for i in rack)
                multiplicity = math.prod(
                    math.comb(rack_counts[tile], count)
                    if rack_counts[tile] >= count else 0
                    for tile, count in leave.items()
                )
                if multiplicity:
                    weighted_num += value(rack) * multiplicity
                    weighted_den += multiplicity
            remainder = tuple(i for i in range(len(bag)) if i not in fixed)
            direct = [tuple(sorted((*fixed, *extra))) for extra in
                      itertools.combinations(remainder, rack_size - size)]
            direct_mean = Fraction(sum(value(rack) for rack in direct), len(direct))
            weighted_mean = Fraction(weighted_num, weighted_den)
            if direct_mean != weighted_mean:
                raise AssertionError("conditional physical-tile weighting mismatch")
            tested += 1
    return tested


def first_public_board(seed: int):
    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=seed, endgame_mode="wespa_double")
    for _ in range(120):
        if game.over:
            return None
        view = game.public_view()
        if view.player == 0 and 20 <= view.bag_count <= 45 and view.board.tile_count() >= 10:
            return view.board.copy()
        result = native_best_play(view.board, view.rack, lexicon)
        game.apply(result.best if result.best is not None else pass_move())
    return None


def tile_token(tile: Tile) -> str:
    return "?" if tile.is_blank else tile.letter


def pool_without_board(board) -> list[Tile]:
    pool = make_bag()
    used = Counter(
        tile_token(tile)
        for row in board.grid
        for tile in row
        if tile is not None
    )
    remaining: list[Tile] = []
    for tile in pool:
        token = tile_token(tile)
        if used[token]:
            used[token] -= 1
        else:
            remaining.append(tile)
    if any(used.values()):
        raise AssertionError("board contains a tile outside the configured pool")
    return remaining


def rack_submultisets(rack: tuple[Tile, ...]) -> Counter[tuple[str, ...]]:
    tokens = tuple(tile_token(tile) for tile in rack)
    found: Counter[tuple[str, ...]] = Counter()
    for size in range(1, 6):
        for indices in itertools.combinations(range(len(tokens)), size):
            found[tuple(sorted(tokens[i] for i in indices))] += 1
    return found


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing output overwrite: {OUTPUT}")
    started = time.perf_counter()
    physical_cases = verify_physical_multiplicity()
    lexicon = get_cached_lexicon(default_lexicon_path())
    boards = []
    for seed in GAME_SEEDS:
        board = first_public_board(seed)
        if board is not None:
            boards.append(board)
        if time.perf_counter() - started > MAX_SECONDS:
            raise TimeoutError("board collection exceeded the registered 120 s budget")
    if len(boards) != len(GAME_SEEDS):
        raise RuntimeError(f"only {len(boards)} of {len(GAME_SEEDS)} boards qualified")

    rng = random.Random(RACK_SAMPLE_SEED)
    totals: dict[tuple[str, ...], list[float | int]] = defaultdict(lambda: [0.0, 0, 0])
    total_calls = 0
    total_visits = 0
    board_call_seconds: list[float] = []
    for board in boards:
        pool = pool_without_board(board)
        rack_scores: list[tuple[tuple[Tile, ...], int]] = []
        board_started = time.perf_counter()
        for _ in range(RACKS_PER_BOARD):
            rack = tuple(rng.sample(pool, 7))
            result = native_max_play_score(board, rack, lexicon)
            rack_scores.append((rack, int(result.max_score)))
            total_calls += 1
            if total_calls % 100 == 0 and time.perf_counter() - started > MAX_SECONDS:
                raise TimeoutError("rack evaluation exceeded the registered 120 s budget")
        baseline = statistics.fmean(score for _, score in rack_scores)
        for rack, score in rack_scores:
            subs = rack_submultisets(rack)
            total_visits += sum(subs.values())
            for leave, multiplicity in subs.items():
                row = totals[leave]
                row[0] += (score - baseline) * multiplicity
                row[1] += multiplicity
                row[2] += 1
        board_call_seconds.append(time.perf_counter() - board_started)

    elapsed = time.perf_counter() - started
    if elapsed > MAX_SECONDS:
        status = "budget_failed"
    else:
        status = "preflight_pass"
    by_size: dict[str, dict[str, float | int]] = {}
    for size in range(1, 6):
        rows = [record for leave, record in totals.items() if len(leave) == size]
        support = sorted(int(record[2]) for record in rows)
        by_size[str(size)] = {
            "distinct_leaves": len(rows),
            "median_independent_full_rack_support": statistics.median(support) if support else 0,
            "p10_independent_full_rack_support": support[max(0, math.ceil(0.10 * len(support)) - 1)] if support else 0,
            "leaves_support_at_least_20": sum(value >= 20 for value in support),
        }
    output = {
        "experiment": "M1324",
        "status": status,
        "weighted_multiplicity_exact_cases": physical_cases,
        "board_count": len(boards),
        "game_seeds": [GAME_SEEDS[0], GAME_SEEDS[-1]],
        "rack_sample_seed": RACK_SAMPLE_SEED,
        "racks_per_board": RACKS_PER_BOARD,
        "native_max_score_calls": total_calls,
        "subrack_visits_size_1_to_5": total_visits,
        "distinct_leave_estimates_by_size": by_size,
        "elapsed_seconds": elapsed,
        "native_calls_per_second": total_calls / elapsed if elapsed else None,
        "median_board_census_seconds": statistics.median(board_call_seconds) if board_call_seconds else None,
        "time_budget_seconds": MAX_SECONDS,
        "leave_keys_or_values_written": False,
        "word_bearing_positions_written": False,
        "klv2_read": False,
    }
    OUTPUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))
    return 0 if status == "preflight_pass" and physical_cases > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
