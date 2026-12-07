"""Seedless opt-in profile of native generate_plays_max_score on opening boards.

Requires the compile-time Cargo feature maxscore-profile. The default
production extension must not expose this API.

Uses sample_opening.json and after-one-greedy; no official benchmark seed is
reserved or invoked. Instrumentation perturbs timings; this is diagnostic
output, not a keep/revert court.

Prints one JSON object to stdout. Does not write vault or research artifacts.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.move_gen_context import clear_board_gen_context_cache
from scrabble_engine.moves import _rack_counts, generate_plays, generate_plays_max_score
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_max_play_score,
    pack_board_cells,
    pack_cross_masks,
)
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scrabble_engine.tiles import Tile

DEFAULT_FIXTURE = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
SEARCH_RS = ENGINE_ROOT / "scrabble_native" / "src" / "search.rs"

WARMUPS = 3
TIMED_CALLS = 20

NATIVE_BUCKET_KEYS = (
    "total_elapsed_ns",
    "setup_elapsed_ns",
    "walk_elapsed_ns",
    "nested_dedup_key_construct_lookup_insert_ns",
    "nested_placement_scored_play_ns",
    "nested_remaining_traversal_ns",
    "walk_node_visits",
    "walk_split_sample_period",
    "occupied_child_lookup_ops",
    "occupied_child_lookup_sampled_ops",
    "occupied_child_lookup_sampled_ns",
    "occupied_child_lookup_scaled_ns",
    "empty_cell_process_ops",
    "empty_cell_process_sampled_ops",
    "empty_cell_process_sampled_ns",
    "empty_cell_process_scaled_ns",
    "terminal_record_prologue_ops",
    "terminal_record_prologue_sampled_ops",
    "terminal_record_prologue_sampled_ns",
    "terminal_record_prologue_scaled_ns",
    "walk_split_scaled_sum_ns",
    "walk_split_residual_ns",
    "walk_split_overshoot_ns",
    "record_calls",
    "covers_eval_calls",
    "placement_score_eval_calls",
    "covers_passing_records",
    "covers_false_records",
    "covers_false_no_future_anchor_records",
    "covers_false_remaining_insufficient_records",
    "covers_false_reachable_records",
    "covers_origin_unique_keys",
    "opposite_orientation_single_tile_records",
    "same_lane_extra_start_records",
    "leftmost_placed_ne_leftmost_covered_anchor_records",
    "ambiguous_unclassifiable_records",
)

PYTHON_BUCKET_KEYS = (
    "python_rack_counts_ns",
    "python_pack_board_cells_ns",
    "python_pack_cross_masks_ns",
    "python_pyo3_profiled_ns",
    "python_whole_profiled_wall_ns",
)

INSTRUMENTATION_PATH_CHECK = (
    "ordinary native_max_play_score wall vs profiled whole-call wall is an "
    "instrumentation-path check only, never a speed claim"
)


def _worker_cache_disabled(src: str) -> dict:
    spawn_hits = 0
    cursor = 0
    cache_in_worker = False
    while True:
        start = src.find("scope.spawn", cursor)
        if start < 0:
            break
        body = src[start : start + 2500]
        if "parallel_legacy_trial_value" in body or "PersistentLegacyWorkers" in body:
            spawn_hits += 1
            if "MovegenContextCacheGuard" in body:
                cache_in_worker = True
        cursor = start + 11
    return {
        "official_worker_spawn_hits": spawn_hits,
        "official_worker_constructs_movegen_context_cache": cache_in_worker,
        "production_guard_uses_call_flag": (
            "MovegenContextCacheGuard::new(movegen_context_cache)" in src
        ),
        "assert_worker_cache_disabled": spawn_hits >= 1 and not cache_in_worker,
    }


def _native_component_buckets(profiled: dict) -> dict:
    return {
        key: profiled[key]
        for key in NATIVE_BUCKET_KEYS
    } | {
        "nested_label": "nested buckets are inside walk; not summed into parent totals",
        "walk_split_label": (
            "sampled nested-of-(c) categories; scaled estimates; residual is a subtraction lump"
        ),
        "walk_split_scale_method": profiled["walk_split_scale_method"],
        "walk_split_trustworthy": profiled["walk_split_trustworthy"],
        "movegen_context_cache_enabled": profiled["movegen_context_cache_enabled"],
        "covers_origin_multiplicity_histogram": profiled[
            "covers_origin_multiplicity_histogram"
        ],
        "covers_origin_ambiguous_reasons": profiled["covers_origin_ambiguous_reasons"],
        "covers_false_placed_len_histogram": profiled[
            "covers_false_placed_len_histogram"
        ],
        "covers_false_leftmost_histogram": profiled["covers_false_leftmost_histogram"],
        "covers_false_rightmost_histogram": profiled["covers_false_rightmost_histogram"],
        "covers_false_next_anchor_histogram": profiled[
            "covers_false_next_anchor_histogram"
        ],
        "covers_false_empty_span_histogram": profiled[
            "covers_false_empty_span_histogram"
        ],
        "covers_false_remaining_rack_histogram": profiled[
            "covers_false_remaining_rack_histogram"
        ],
        "covers_false_reachable_histogram": profiled[
            "covers_false_reachable_histogram"
        ],
        "covers_false_walk_start_histogram": profiled[
            "covers_false_walk_start_histogram"
        ],
        "covers_false_fixed_histogram": profiled["covers_false_fixed_histogram"],
        "covers_false_horizontal_histogram": profiled[
            "covers_false_horizontal_histogram"
        ],
        "covers_false_composite_histogram": profiled[
            "covers_false_composite_histogram"
        ],
    }


def _mean_int(values: list[int]) -> int:
    return sum(values) // len(values)


def _mean_native_buckets(samples: list[dict]) -> dict:
    out = {
        key: _mean_int([sample["native"][key] for sample in samples])
        for key in NATIVE_BUCKET_KEYS
    }
    out["nested_label"] = samples[0]["native"]["nested_label"]
    out["walk_split_label"] = samples[0]["native"]["walk_split_label"]
    out["walk_split_scale_method"] = samples[0]["native"]["walk_split_scale_method"]
    out["walk_split_trustworthy_any"] = any(
        sample["native"]["walk_split_trustworthy"] for sample in samples
    )
    out["walk_split_trustworthy_all"] = all(
        sample["native"]["walk_split_trustworthy"] for sample in samples
    )
    out["movegen_context_cache_enabled_any"] = any(
        sample["native"]["movegen_context_cache_enabled"] for sample in samples
    )
    out["covers_origin_multiplicity_histogram"] = samples[0]["native"][
        "covers_origin_multiplicity_histogram"
    ]
    out["covers_origin_ambiguous_reasons"] = samples[0]["native"][
        "covers_origin_ambiguous_reasons"
    ]
    for key in (
        "covers_false_placed_len_histogram",
        "covers_false_leftmost_histogram",
        "covers_false_rightmost_histogram",
        "covers_false_next_anchor_histogram",
        "covers_false_empty_span_histogram",
        "covers_false_remaining_rack_histogram",
        "covers_false_reachable_histogram",
        "covers_false_walk_start_histogram",
        "covers_false_fixed_histogram",
        "covers_false_horizontal_histogram",
        "covers_false_composite_histogram",
    ):
        out[key] = samples[0]["native"][key]
    return out


def _mean_python_buckets(samples: list[dict]) -> dict:
    return {key: _mean_int([sample[key] for sample in samples]) for key in PYTHON_BUCKET_KEYS}


def _timed_profiled_sequence(board, rack, lexicon, scrabble_native) -> dict:
    """Match native_max_play_score packing, then the profiled PyO3 call."""
    wall_started = time.perf_counter_ns()
    rack_started = time.perf_counter_ns()
    counts = _rack_counts(rack)
    rack_ns = time.perf_counter_ns() - rack_started
    cells_started = time.perf_counter_ns()
    cells = pack_board_cells(board)
    cells_ns = time.perf_counter_ns() - cells_started
    masks_started = time.perf_counter_ns()
    masks = pack_cross_masks(board, lexicon)
    masks_ns = time.perf_counter_ns() - masks_started
    pyo3_started = time.perf_counter_ns()
    profiled = dict(scrabble_native.max_play_score_profiled(cells, counts, masks))
    pyo3_ns = time.perf_counter_ns() - pyo3_started
    wall_ns = time.perf_counter_ns() - wall_started
    return {
        "python_rack_counts_ns": rack_ns,
        "python_pack_board_cells_ns": cells_ns,
        "python_pack_cross_masks_ns": masks_ns,
        "python_pyo3_profiled_ns": pyo3_ns,
        "python_whole_profiled_wall_ns": wall_ns,
        "max_score": profiled["max_score"],
        "count": profiled["count"],
        "native": _native_component_buckets(profiled),
    }


def _timed_ordinary_native_max_play_score(board, rack, lexicon) -> dict:
    started = time.perf_counter_ns()
    result = native_max_play_score(board, rack, lexicon)
    wall_ns = time.perf_counter_ns() - started
    return {
        "python_whole_ordinary_wall_ns": wall_ns,
        "max_score": result.max_score,
        "count": result.count,
    }


def _assert_parity(sample: dict, expected_max: int, expected_count: int, label: str) -> None:
    if sample["max_score"] != expected_max or sample["count"] != expected_count:
        raise SystemExit(
            f"{label} parity fail: got max_score={sample['max_score']} "
            f"count={sample['count']}; expected {expected_max}/{expected_count}"
        )


def measure_python_legal_plays_path(
    board,
    rack,
    lexicon,
    expected_max: int,
    expected_count: int,
    scrabble_native,
) -> dict:
    """3 warmups + 20 timed calls after clearing Python mask context."""
    _ensure_trie(lexicon)
    clear_board_gen_context_cache()
    profiled_warmups = []
    for index in range(WARMUPS):
        sample = _timed_profiled_sequence(board, rack, lexicon, scrabble_native)
        _assert_parity(sample, expected_max, expected_count, f"profiled warmup {index}")
        if sample["native"]["movegen_context_cache_enabled"]:
            raise SystemExit("MOVEGEN_CONTEXT_CACHE enabled on profiled call")
        profiled_warmups.append(sample)
    profiled_timed = []
    for index in range(TIMED_CALLS):
        sample = _timed_profiled_sequence(board, rack, lexicon, scrabble_native)
        _assert_parity(sample, expected_max, expected_count, f"profiled timed {index}")
        if sample["native"]["movegen_context_cache_enabled"]:
            raise SystemExit("MOVEGEN_CONTEXT_CACHE enabled on profiled call")
        profiled_timed.append(sample)

    clear_board_gen_context_cache()
    ordinary_warmups = []
    for index in range(WARMUPS):
        sample = _timed_ordinary_native_max_play_score(board, rack, lexicon)
        _assert_parity(sample, expected_max, expected_count, f"ordinary warmup {index}")
        ordinary_warmups.append(sample)
    ordinary_timed = []
    for index in range(TIMED_CALLS):
        sample = _timed_ordinary_native_max_play_score(board, rack, lexicon)
        _assert_parity(sample, expected_max, expected_count, f"ordinary timed {index}")
        ordinary_timed.append(sample)

    all_profiled = profiled_warmups + profiled_timed
    return {
        "warmups": WARMUPS,
        "timed_calls": TIMED_CALLS,
        "mask_context_cleared_before_warmup": True,
        "movegen_context_cache_enabled_any": any(
            sample["native"]["movegen_context_cache_enabled"] for sample in all_profiled
        ),
        "assert_call_cache_disabled": all(
            not sample["native"]["movegen_context_cache_enabled"] for sample in all_profiled
        ),
        "parity_all_profiled_and_ordinary_calls": True,
        "profiled_path": {
            "sequence": [
                "_rack_counts",
                "pack_board_cells",
                "pack_cross_masks",
                "scrabble_native.max_play_score_profiled",
            ],
            "first_call": profiled_warmups[0],
            "warmup_calls": profiled_warmups,
            "timed_calls": profiled_timed,
            "warmup_mean": {
                **_mean_python_buckets(profiled_warmups),
                "native": _mean_native_buckets(profiled_warmups),
            },
            "timed_mean": {
                **_mean_python_buckets(profiled_timed),
                "native": _mean_native_buckets(profiled_timed),
            },
        },
        "ordinary_native_max_play_score": {
            "instrumentation_path_check_only": True,
            "not_a_speed_claim": True,
            "first_call_wall_ns": ordinary_warmups[0]["python_whole_ordinary_wall_ns"],
            "warmup_walls_ns": [
                sample["python_whole_ordinary_wall_ns"] for sample in ordinary_warmups
            ],
            "timed_walls_ns": [
                sample["python_whole_ordinary_wall_ns"] for sample in ordinary_timed
            ],
            "warmup_mean_wall_ns": _mean_int(
                [sample["python_whole_ordinary_wall_ns"] for sample in ordinary_warmups]
            ),
            "timed_mean_wall_ns": _mean_int(
                [sample["python_whole_ordinary_wall_ns"] for sample in ordinary_timed]
            ),
        },
        "ordinary_vs_profiled_timed_mean_wall": {
            "note": INSTRUMENTATION_PATH_CHECK,
            "ordinary_timed_mean_wall_ns": _mean_int(
                [sample["python_whole_ordinary_wall_ns"] for sample in ordinary_timed]
            ),
            "profiled_timed_mean_wall_ns": _mean_int(
                [sample["python_whole_profiled_wall_ns"] for sample in profiled_timed]
            ),
        },
    }


def _case(name: str, board, rack, lexicon, scrabble_native) -> dict:
    ordinary = generate_plays_max_score(board, rack, lexicon)
    native = native_max_play_score(board, rack, lexicon)
    listed = generate_plays(board, rack, lexicon)
    profiled_once = dict(
        scrabble_native.max_play_score_profiled(
            pack_board_cells(board),
            _rack_counts(rack),
            pack_cross_masks(board, lexicon),
        )
    )
    listed_max = max((move.score for move in listed), default=0)
    parity = (
        ordinary.max_score == native.max_score == profiled_once["max_score"] == listed_max
        and ordinary.count == native.count == profiled_once["count"] == len(listed)
    )
    if not parity:
        raise SystemExit(f"{name}: one-shot max_score/count parity failed")
    python_path = measure_python_legal_plays_path(
        board,
        rack,
        lexicon,
        ordinary.max_score,
        ordinary.count,
        scrabble_native,
    )
    return {
        "name": name,
        "parity_exact": parity,
        "ordinary": {"max_score": ordinary.max_score, "count": ordinary.count},
        "native_max_play_score": {"max_score": native.max_score, "count": native.count},
        "listed": {"max_score": listed_max, "count": len(listed)},
        "profile": {
            "max_score": profiled_once["max_score"],
            "count": profiled_once["count"],
            "total_elapsed_ns": profiled_once["total_elapsed_ns"],
            "setup_elapsed_ns": profiled_once["setup_elapsed_ns"],
            "walk_elapsed_ns": profiled_once["walk_elapsed_ns"],
            "nested_dedup_key_construct_lookup_insert_ns": profiled_once[
                "nested_dedup_key_construct_lookup_insert_ns"
            ],
            "nested_placement_scored_play_ns": profiled_once["nested_placement_scored_play_ns"],
            "nested_remaining_traversal_ns": profiled_once["nested_remaining_traversal_ns"],
            "walk_node_visits": profiled_once["walk_node_visits"],
            "movegen_context_cache_enabled": profiled_once["movegen_context_cache_enabled"],
            "walk_split_sample_period": profiled_once["walk_split_sample_period"],
            "walk_split_scale_method": profiled_once["walk_split_scale_method"],
            "occupied_child_lookup_ops": profiled_once["occupied_child_lookup_ops"],
            "occupied_child_lookup_sampled_ops": profiled_once[
                "occupied_child_lookup_sampled_ops"
            ],
            "occupied_child_lookup_sampled_ns": profiled_once["occupied_child_lookup_sampled_ns"],
            "occupied_child_lookup_scaled_ns": profiled_once["occupied_child_lookup_scaled_ns"],
            "empty_cell_process_ops": profiled_once["empty_cell_process_ops"],
            "empty_cell_process_sampled_ops": profiled_once["empty_cell_process_sampled_ops"],
            "empty_cell_process_sampled_ns": profiled_once["empty_cell_process_sampled_ns"],
            "empty_cell_process_scaled_ns": profiled_once["empty_cell_process_scaled_ns"],
            "terminal_record_prologue_ops": profiled_once["terminal_record_prologue_ops"],
            "terminal_record_prologue_sampled_ops": profiled_once[
                "terminal_record_prologue_sampled_ops"
            ],
            "terminal_record_prologue_sampled_ns": profiled_once[
                "terminal_record_prologue_sampled_ns"
            ],
            "terminal_record_prologue_scaled_ns": profiled_once[
                "terminal_record_prologue_scaled_ns"
            ],
            "walk_split_scaled_sum_ns": profiled_once["walk_split_scaled_sum_ns"],
            "walk_split_residual_ns": profiled_once["walk_split_residual_ns"],
            "walk_split_overshoot_ns": profiled_once["walk_split_overshoot_ns"],
            "walk_split_trustworthy": profiled_once["walk_split_trustworthy"],
            "record_calls": profiled_once["record_calls"],
            "covers_eval_calls": profiled_once["covers_eval_calls"],
            "placement_score_eval_calls": profiled_once["placement_score_eval_calls"],
            "covers_passing_records": profiled_once["covers_passing_records"],
            "covers_false_records": profiled_once["covers_false_records"],
            "covers_false_no_future_anchor_records": profiled_once[
                "covers_false_no_future_anchor_records"
            ],
            "covers_false_remaining_insufficient_records": profiled_once[
                "covers_false_remaining_insufficient_records"
            ],
            "covers_false_reachable_records": profiled_once[
                "covers_false_reachable_records"
            ],
            "covers_false_placed_len_histogram": profiled_once[
                "covers_false_placed_len_histogram"
            ],
            "covers_false_leftmost_histogram": profiled_once[
                "covers_false_leftmost_histogram"
            ],
            "covers_false_rightmost_histogram": profiled_once[
                "covers_false_rightmost_histogram"
            ],
            "covers_false_next_anchor_histogram": profiled_once[
                "covers_false_next_anchor_histogram"
            ],
            "covers_false_empty_span_histogram": profiled_once[
                "covers_false_empty_span_histogram"
            ],
            "covers_false_remaining_rack_histogram": profiled_once[
                "covers_false_remaining_rack_histogram"
            ],
            "covers_false_reachable_histogram": profiled_once[
                "covers_false_reachable_histogram"
            ],
            "covers_false_walk_start_histogram": profiled_once[
                "covers_false_walk_start_histogram"
            ],
            "covers_false_fixed_histogram": profiled_once["covers_false_fixed_histogram"],
            "covers_false_horizontal_histogram": profiled_once[
                "covers_false_horizontal_histogram"
            ],
            "covers_false_composite_histogram": profiled_once[
                "covers_false_composite_histogram"
            ],
            "covers_origin_unique_keys": profiled_once["covers_origin_unique_keys"],
            "covers_origin_multiplicity_histogram": profiled_once[
                "covers_origin_multiplicity_histogram"
            ],
            "opposite_orientation_single_tile_records": profiled_once[
                "opposite_orientation_single_tile_records"
            ],
            "same_lane_extra_start_records": profiled_once["same_lane_extra_start_records"],
            "leftmost_placed_ne_leftmost_covered_anchor_records": profiled_once[
                "leftmost_placed_ne_leftmost_covered_anchor_records"
            ],
            "ambiguous_unclassifiable_records": profiled_once[
                "ambiguous_unclassifiable_records"
            ],
            "covers_origin_ambiguous_reasons": profiled_once[
                "covers_origin_ambiguous_reasons"
            ],
        },
        "python_legal_plays_path": python_path,
        "timing_definitions": profiled_once.get("timing_definitions"),
        "limitations": [
            "Instants on PROFILE scan_line_inner perturb walk time versus production false specialization.",
            "Nested (a)(b)(c) are inside walk; they are not exclusive of setup.",
            "Nested native buckets stay labeled nested and are not summed into parent totals.",
            "Walk-split categories are sampled nested-of-(c) estimates (period 32, scale sampled_ns*ops/sampled_ops), not exclusive measured totals.",
            "Walk-split residual is a subtraction lump: recursion, dynamic dispatch, deadline, TLS node-count, and sampling Instant overhead.",
            "If walk_split_overshoot_ns > 0, scaled (1)+(2)+(3) exceeded nested (c); treat the split as noisy, not exact.",
            "record_calls/covers_eval_calls/placement_score_eval_calls are exact integers on the diagnostic path only; no Instant.",
            "covers_passing origin split is count-only (lane/fixed/start/leftmost placed/leftmost covered anchor/canonical key); histogram and categories (a)(b)(c) plus explicit ambiguous reasons; no Instant.",
            "covers_false classification is count-only: nonempty covers()=false records; empty span from rightmost placed through next rightward anchor; remaining rack vs empties after rightmost; no Instant.",
            "total_elapsed_ns may exceed setup+walk due to profile bookkeeping.",
            "Diagnostic never consults MovegenBoardContext or the context cache.",
            "Python pack_cross_masks uses BoardGenContext; cache is cleared before warmup so first-call cost is visible.",
            INSTRUMENTATION_PATH_CHECK,
            "Not a benchmark, keep/revert court, or official-seed result.",
        ],
    }


def PYTHON_PATH_REPORT_FIELDS() -> tuple[str, ...]:
    return (
        "python_legal_plays_path",
        "warmups",
        "timed_calls",
        "mask_context_cleared_before_warmup",
        "assert_call_cache_disabled",
        "parity_all_profiled_and_ordinary_calls",
        "profiled_path",
        "ordinary_native_max_play_score",
        "ordinary_vs_profiled_timed_mean_wall",
        *PYTHON_BUCKET_KEYS,
        *NATIVE_BUCKET_KEYS,
    )


def main() -> int:
    os.environ.setdefault("SCRABBLE_ENGINE", "rust")
    import scrabble_native

    if not hasattr(scrabble_native, "max_play_score_profiled"):
        raise SystemExit(
            "build scrabble_native with the maxscore-profile feature "
            "(maturin develop --release --features maxscore-profile)"
        )
    if not hasattr(scrabble_native, "best_play_profiled"):
        raise SystemExit("pre-existing best_play_profiled is missing")

    only = None
    args = sys.argv[1:]
    if args[:1] == ["--only"] and len(args) >= 2:
        only = args[1]
    elif args:
        raise SystemExit("usage: profile_generate_plays_max_score_opening.py [--only after_one_greedy]")

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    opening = Game.load(str(DEFAULT_FIXTURE), lexicon)
    opening_view = opening.public_view()
    greedy = build_after_one_greedy_opening(DEFAULT_FIXTURE, lexicon).public_view()
    empty_board = Board()
    empty_rack = tuple(Tile(ch) for ch in "AEINRST")

    worker = _worker_cache_disabled(SEARCH_RS.read_text(encoding="utf-8"))
    all_cases = [
        ("sample_opening", opening_view.board, opening_view.rack),
        ("after_one_greedy", greedy.board, greedy.rack),
        ("empty_board_AEINRST", empty_board, empty_rack),
    ]
    if only is not None:
        all_cases = [item for item in all_cases if item[0] == only]
        if not all_cases:
            raise SystemExit(f"unknown --only {only}")
    cases = [
        _case(name, board, rack, lexicon, scrabble_native)
        for name, board, rack in all_cases
    ]
    cache_flags = [case["profile"]["movegen_context_cache_enabled"] for case in cases]
    path_cache_ok = all(
        case["python_legal_plays_path"]["assert_call_cache_disabled"] for case in cases
    )
    out = {
        "diagnostic": "generate_plays_max_score_profiled",
        "feature": "maxscore-profile",
        "seedless": True,
        "official_seed_used": False,
        "best_play_profiled_preserved": True,
        "movegen_context_cache_enabled_any": any(cache_flags)
        or any(case["python_legal_plays_path"]["movegen_context_cache_enabled_any"] for case in cases),
        "assert_call_cache_disabled": (not any(cache_flags)) and path_cache_ok,
        "python_path_warmups": WARMUPS,
        "python_path_timed_calls": TIMED_CALLS,
        "ordinary_vs_profiled_note": INSTRUMENTATION_PATH_CHECK,
        "worker_source": worker,
        "cases": cases,
    }
    json.dump(out, sys.stdout, separators=(",", ":"))
    sys.stdout.write("\n")
    if not all(case["parity_exact"] for case in cases):
        return 1
    if any(cache_flags) or not path_cache_ok or not worker["assert_worker_cache_disabled"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
