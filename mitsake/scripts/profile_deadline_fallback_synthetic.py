"""Seedless synthetic profile of depth-2 deadline and post-cap fallback work."""

from __future__ import annotations

import argparse
import itertools
import json
import os
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent, _rank_search_candidates
from scrabble_engine.board import Board
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.evaluate import equity
from scrabble_engine.moves import Move
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.moves import generate_plays
from scrabble_engine.rules import Placement
from scrabble_engine.tiles import DISTRIBUTION, Tile


def build_fixture(density: str = "sparse"):
    if density in ("medium", "dense"):
        alphabet = "AEIRST"
        max_length = 4 if density == "dense" else 3
        words = [
            "".join(chars)
            for length in range(2, max_length + 1)
            for chars in itertools.product(alphabet, repeat=length)
        ]
    else:
        words = ["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"]
    lexicon = Lexicon(words, name="synthetic_deadline_profile")
    board = Board()
    board.place(7, 7, Tile("A"))
    rack = tuple(Tile(token, token == "?") for token in "AEIRST?")
    unseen = Counter(DISTRIBUTION)
    unseen.subtract(token for token in "AEIRST?")
    unseen.subtract(["A"])
    unseen += Counter()
    view = PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=7,
        bag_count=sum(unseen.values()) - 7,
        scores=(0, 0),
        player=0,
        lexicon=lexicon,
        endgame_mode=ENDGAME_DOUBLE,
        consecutive_zeros=0,
    )
    return view, len(lexicon)


def move_from_native(raw_move) -> Move:
    score, raw_placements = raw_move
    placements = tuple(
        Placement(row, col, chr(ord("A") + letter), is_blank)
        for row, col, letter, is_blank in raw_placements
    )
    return Move(kind="play", placements=placements, score=score)


def run_one(
    view,
    legal_keys,
    equity_top,
    cap_ms,
    repetition,
    density,
    cached_equity_keys,
    scrabble_native,
    seed_base=7000,
):
    agent = SearchAgent(
        seed=seed_base + repetition,
        candidates=12,
        trials=8,
        candidate_pool="equity_score_union",
        rollout_depth=2,
        rollout_depth_ms_cap=cap_ms,
        depth2_inner_eval="static_equity",
        total_decision_deadline_ms=cap_ms,
        search_decision_deadline_reserve_ms=min(250.0, cap_ms / 4.0),
        exact_endgame=False,
    )
    agent.diagnostic_depth2_stage_timing = True
    agent.search_cached_equity_rank_keys = cached_equity_keys
    started = time.perf_counter()
    move = agent.choose(view)
    wall_ms = (time.perf_counter() - started) * 1000.0
    stats = agent.last_stats
    if stats is None:
        raise RuntimeError("SearchAgent returned no SearchStats")
    if move.placement_key() not in legal_keys:
        raise RuntimeError("deadline fallback selected a move outside the exhaustive legal list")
    crossing_ms, post_cap_fallbacks = scrabble_native.last_depth2_deadline_telemetry()
    partial_comparison = scrabble_native.last_depth2_partial_root_comparison()
    comparison_row = None
    if partial_comparison is not None:
        score_only_move = move_from_native(partial_comparison[0])
        equity_ranked_move = move_from_native(partial_comparison[1])
        comparison_row = {
            "score_only_static_equity": equity(view.board, view.rack, score_only_move),
            "equity_ranked_static_equity": equity(view.board, view.rack, equity_ranked_move),
            "score_only_score": score_only_move.score,
            "equity_ranked_score": equity_ranked_move.score,
            "same_move": score_only_move.placement_key() == equity_ranked_move.placement_key(),
            "equity_top_static_equity": equity(view.board, view.rack, equity_top),
        }
    selected_static_equity = equity(view.board, view.rack, move)
    equity_top_value = equity(view.board, view.rack, equity_top)
    row = {
        "repetition": repetition,
        "ranker": "cached_equity_keys" if cached_equity_keys else "recompute_equity_comparator",
        "configured_total_decision_cap_ms": cap_ms,
        "wall_ms": wall_ms,
        "chosen_kind": move.kind,
        "chosen_score": move.score,
        "selected_move_key": list(move.placement_key()),
        "selected_static_equity": selected_static_equity,
        "exhaustive_top_static_equity": equity_top_value,
        "static_equity_regret": equity_top_value - selected_static_equity,
        "selected_equity_top": move.placement_key() == equity_top.placement_key(),
        "selected_legal_move": move.placement_key() in legal_keys,
        "generated_root_plays": scrabble_native.last_depth2_root_play_count(),
        "root_candidates": stats.candidates,
        "python_root_stage_including_native_ms": stats.root_gen_seconds * 1000.0,
        "native_search_call_ms": stats.native_search_call_ms,
        "native_root_movegen_ms": stats.root_movegen_ms,
        "diagnostic_movegen_ms": stats.diagnostic_movegen_ms,
        "diagnostic_ranking_ms": stats.diagnostic_ranking_ms,
        "candidate_visits": list(stats.depth2_candidate_visits),
        "depth2_trials_full": stats.depth2_trials_full,
        "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
        "cap_hit": stats.depth2_cap_hit,
        "cap_meter_elapsed_ms": stats.depth2_cap_meter_elapsed_ms,
        "cap_crossing_ms_from_native_start": crossing_ms,
        "post_cap_fallback_calls": post_cap_fallbacks,
        "reply_generation_ms": stats.diagnostic_reply_generation_ms,
        "root_movegen_interrupted": stats.root_movegen_interrupted,
        "movegen_deadline_interrupted": stats.movegen_deadline_interrupted,
        "decision_deadline_overrun_ms": stats.decision_deadline_overrun_ms,
        "partial_root_exact_equity_comparison": comparison_row,
    }
    return row


def profile(cap_ms: float, repetitions: int, density: str, paired: bool = False) -> dict:
    os.environ["SCRABBLE_ENGINE"] = "rust"
    import scrabble_native

    view, word_count = build_fixture(density)
    _ensure_trie(view.lexicon)
    legal_moves = generate_plays(view.board, view.rack, view.lexicon)
    legal_keys = {move.placement_key() for move in legal_moves}
    equity_top = _rank_search_candidates(legal_moves, view, candidates=12, candidate_pool="equity_score_union")[0]
    rows = []
    if paired:
        for repetition in range(repetitions):
            order = (False, True) if repetition % 2 == 0 else (True, False)
            arms = {}
            for cached in order:
                arms["cached" if cached else "recompute"] = run_one(
                    view, legal_keys, equity_top, cap_ms, repetition, density, cached, scrabble_native
                )
            rows.append({"repetition": repetition, "order": list(order), "recompute": arms["recompute"], "cached": arms["cached"]})
    else:
        rows = [
            run_one(view, legal_keys, equity_top, cap_ms, repetition, density, True, scrabble_native)
            for repetition in range(repetitions)
        ]
    flattened_rows = (
        [arm for pair in rows for arm in (pair["recompute"], pair["cached"])] if paired else rows
    )
    arm_summary = None
    paired_deltas = None
    if paired:
        recompute = [pair["recompute"] for pair in rows]
        cached = [pair["cached"] for pair in rows]
        arm_summary = {
            "recompute_equity_ms": statistics.median(row["diagnostic_ranking_ms"] for row in recompute),
            "cached_equity_ms": statistics.median(row["diagnostic_ranking_ms"] for row in cached),
            "recompute_wall_ms": statistics.median(row["wall_ms"] for row in recompute),
            "cached_wall_ms": statistics.median(row["wall_ms"] for row in cached),
            "recompute_full_trials": statistics.median(row["depth2_trials_full"] for row in recompute),
            "cached_full_trials": statistics.median(row["depth2_trials_full"] for row in cached),
            "recompute_generated_roots": statistics.median(row["generated_root_plays"] for row in recompute),
            "cached_generated_roots": statistics.median(row["generated_root_plays"] for row in cached),
        }
        paired_deltas = [
            {
                "repetition": pair["repetition"],
                "cached_minus_recompute_wall_ms": pair["cached"]["wall_ms"] - pair["recompute"]["wall_ms"],
                "cached_minus_recompute_ranking_ms": pair["cached"]["diagnostic_ranking_ms"]
                - pair["recompute"]["diagnostic_ranking_ms"],
                "cached_minus_recompute_full_trials": pair["cached"]["depth2_trials_full"]
                - pair["recompute"]["depth2_trials_full"],
                "cached_minus_recompute_generated_roots": pair["cached"]["generated_root_plays"]
                - pair["recompute"]["generated_root_plays"],
            }
            for pair in rows
        ]
    return {
        "status": "COMPLETE",
        "profile": "seedless synthetic uniform/equity_score_union, static-equity replies",
        "asset_policy": "in-memory synthetic lexicon only; no NWL23 or game states",
        "cooperative_movegen": True,
        "density": density,
        "synthetic_word_count": word_count,
        "board": "single A at center",
        "rack": "AEIRST?",
        "candidate_count": 12,
        "trials_per_candidate": 8,
        "rollout_depth": 2,
        "total_decision_cap_ms": cap_ms,
        "decision_deadline_reserve_ms": min(250.0, cap_ms / 4.0),
        "paired_ranker_comparison": paired,
        "arm_summary": arm_summary,
        "paired_deltas": paired_deltas,
        "repetitions": repetitions,
        "median_wall_ms": statistics.median(row["wall_ms"] for row in flattened_rows),
        "over_cap_calls": sum(row["decision_deadline_overrun_ms"] > 0 for row in flattened_rows),
        "rows": rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cap-ms", type=float, default=30.0)
    parser.add_argument("--repetitions", type=int, default=8)
    parser.add_argument("--density", choices=("sparse", "medium", "dense"), default="sparse")
    parser.add_argument("--compare-rankers", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.repetitions < 1:
        raise ValueError("repetitions must be positive")
    result = profile(args.cap_ms, args.repetitions, args.density, paired=args.compare_rankers)
    serialized = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.write_text(serialized, encoding="utf-8")
    print(serialized, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
