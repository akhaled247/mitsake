"""Paired held-out synthetic comparison of deadline-aware root equity rankers."""

from __future__ import annotations

import argparse
import itertools
import json
import os
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from profile_deadline_fallback_synthetic import run_one
from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity
from scrabble_engine.game import ENDGAME_DOUBLE, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import _ensure_trie
from scrabble_engine.tiles import DISTRIBUTION, Tile


def make_view(alphabet: str, existing_word: str, orientation: str, rack_text: str, lexicon_name: str):
    words = [
        "".join(chars)
        for length in range(2, 5)
        for chars in itertools.product(alphabet, repeat=length)
    ]
    lexicon = Lexicon(words, name=lexicon_name)
    board = Board()
    if orientation == "H":
        start_row, start_col = 7, 7 - len(existing_word) // 2
        positions = [(start_row, start_col + i) for i in range(len(existing_word))]
    else:
        start_row, start_col = 7 - len(existing_word) // 2, 7
        positions = [(start_row + i, start_col) for i in range(len(existing_word))]
    for (row, col), letter in zip(positions, existing_word):
        board.place(row, col, Tile(letter))
    rack = tuple(Tile(token, token == "?") for token in rack_text)
    unseen = Counter(DISTRIBUTION)
    unseen.subtract(token for token in rack_text)
    unseen.subtract(existing_word)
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


def summarize(rows, arm: str):
    values = [row[arm] for row in rows]
    return {
        "median_wall_ms": statistics.median(row["wall_ms"] for row in values),
        "median_ranking_ms": statistics.median(row["diagnostic_ranking_ms"] for row in values),
        "median_full_trials": statistics.median(row["depth2_trials_full"] for row in values),
        "median_generated_roots": statistics.median(row["generated_root_plays"] for row in values),
        "exact_equity_top_rate": sum(row["selected_equity_top"] for row in values) / len(values),
        "mean_selected_static_equity": statistics.mean(row["selected_static_equity"] for row in values),
        "mean_static_equity_regret": statistics.mean(row["static_equity_regret"] for row in values),
        "over_cap_calls": sum(row["decision_deadline_overrun_ms"] > 0 for row in values),
        "illegal_returns": sum(not row["selected_legal_move"] for row in values),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    os.environ["SCRABBLE_ENGINE"] = "rust"
    import scrabble_native

    fixtures = [
        ("H7", "AEIRST", "TIER", "H", "AEIRST?"),
        ("H8", "AEILNRS", "RAIL", "V", "AEILNR?"),
        ("H9", "AEILNRS", "SIRE", "H", "AEILRS?"),
    ]
    control_cap_ms = 500.0
    treatment_cap_ms = 400.0
    seeds = range(920001, 920006)
    all_results = []
    for fixture_id, alphabet, word, orientation, rack_text in fixtures:
        view, word_count = make_view(alphabet, word, orientation, rack_text, f"heldout_{fixture_id}")
        _ensure_trie(view.lexicon)
        legal_moves = generate_plays(view.board, view.rack, view.lexicon)
        legal_keys = {move.placement_key() for move in legal_moves}
        if not legal_moves:
            raise RuntimeError(f"frozen fixture {fixture_id} has no legal plays")
        equity_top = _rank_search_candidates(
            legal_moves, view, candidates=12, candidate_pool="equity_score_union"
        )[0]
        fixture_rows = []
        for repetition, seed in enumerate(seeds):
            arm_order = (False, True) if repetition % 2 == 0 else (True, False)
            arms = {}
            for cached in arm_order:
                arm_cap_ms = treatment_cap_ms if cached else control_cap_ms
                row = run_one(
                    view,
                    legal_keys,
                    equity_top,
                    arm_cap_ms,
                    seed - 900001,
                    fixture_id,
                    cached,
                    scrabble_native,
                    seed_base=920001,
                )
                if row["selected_static_equity"] is None:
                    raise RuntimeError("missing exact static-equity decision value")
                arms["cached" if cached else "recompute"] = row
            fixture_rows.append(
                {
                    "seed": seed,
                    "order": ["cached" if value else "recompute" for value in arm_order],
                    "recompute": arms["recompute"],
                    "cached": arms["cached"],
                    "paired_difference": {
                        "static_equity_cached_minus_recompute": arms["cached"]["selected_static_equity"]
                        - arms["recompute"]["selected_static_equity"],
                        "full_trials_cached_minus_recompute": arms["cached"]["depth2_trials_full"]
                        - arms["recompute"]["depth2_trials_full"],
                        "wall_ms_cached_minus_recompute": arms["cached"]["wall_ms"] - arms["recompute"]["wall_ms"],
                    },
                }
            )
        all_results.append(
            {
                "fixture_id": fixture_id,
                "alphabet": alphabet,
                "existing_word": word,
                "orientation": orientation,
                "rack": rack_text,
                "synthetic_word_count": word_count,
                "exhaustive_legal_move_count": len(legal_moves),
                "exhaustive_top_static_equity": equity(view.board, view.rack, equity_top),
                "recompute_summary": summarize(fixture_rows, "recompute"),
                "cached_summary": summarize(fixture_rows, "cached"),
                "paired_static_equity_mean": statistics.mean(
                    row["paired_difference"]["static_equity_cached_minus_recompute"]
                    for row in fixture_rows
                ),
                "pairs": fixture_rows,
            }
        )

    flattened_diffs = [
        pair["paired_difference"]["static_equity_cached_minus_recompute"]
        for fixture in all_results
        for pair in fixture["pairs"]
    ]
    output = {
        "status": "COMPLETE",
        "asset_policy": "in-memory generated lexicons only; no NWL23, game traces, or match seeds",
        "protocol": "2026-11-28-reduced-budget-onepass-preregistration",
        "comparison": "normal Rust SearchAgent.choose; repeated-equity 500ms control vs cached one-pass 400ms treatment",
        "control_total_decision_cap_ms": control_cap_ms,
        "treatment_total_decision_cap_ms": treatment_cap_ms,
        "control_reserve_ms": 125.0,
        "treatment_reserve_ms": 100.0,
        "candidate_count": 12,
        "trials_per_candidate": 8,
        "rollout_depth": 2,
        "seed_ids": list(seeds),
        "pair_count": sum(len(fixture["pairs"]) for fixture in all_results),
        "overall_mean_static_equity_delta": statistics.mean(flattened_diffs),
        "overall_median_static_equity_delta": statistics.median(flattened_diffs),
        "fixtures": all_results,
    }
    args.output.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
