"""Focused opt-in max-score PROFILE parity. Skip on the default extension."""

from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("scrabble_native")

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.moves import generate_plays, generate_plays_max_score
from scrabble_engine.native_bridge import native_max_play_score, native_max_play_score_profiled
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scrabble_engine.tiles import Tile

OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"
SEARCH_RS = ENGINE_ROOT / "scrabble_native" / "src" / "search.rs"


def _profiled_available() -> bool:
    import scrabble_native

    return hasattr(scrabble_native, "max_play_score_profiled")


@pytest.mark.skipif(
    _profiled_available(),
    reason="profile build exposes max_play_score_profiled",
)
def test_default_extension_hides_max_play_score_profiled():
    import scrabble_native

    assert not hasattr(scrabble_native, "max_play_score_profiled")
    assert hasattr(scrabble_native, "best_play_profiled")
    assert hasattr(scrabble_native, "max_play_score")


@pytest.mark.skipif(
    not _profiled_available(),
    reason="requires cargo feature maxscore-profile",
)
def test_max_play_score_profiled_opening_parity(monkeypatch):
    monkeypatch.setenv("SCRABBLE_NATIVE", "1")
    lexicon = load_wordlist(default_lexicon_path())
    cases = [
        Game.load(str(OPENING), lexicon).public_view(),
        build_after_one_greedy_opening(OPENING, lexicon).public_view(),
    ]
    empty_board = Board()
    empty_rack = tuple(Tile(ch) for ch in "AEINRST")

    for view in cases:
        ordinary = generate_plays_max_score(view.board, view.rack, lexicon)
        listed = generate_plays(view.board, view.rack, lexicon)
        native = native_max_play_score(view.board, view.rack, lexicon)
        profiled = native_max_play_score_profiled(view.board, view.rack, lexicon)
        assert ordinary.max_score == native.max_score == profiled["max_score"]
        assert ordinary.count == native.count == profiled["count"]
        assert ordinary.count == len(listed)
        assert ordinary.max_score == (max(move.score for move in listed) if listed else 0)
        assert profiled["movegen_context_cache_enabled"] is False
        assert "nested_dedup_key_construct_lookup_insert_ns" in profiled
        assert "nested_placement_scored_play_ns" in profiled
        assert "nested_remaining_traversal_ns" in profiled
        assert "setup_elapsed_ns" in profiled
        assert "walk_elapsed_ns" in profiled
        assert profiled["walk_split_sample_period"] == 32
        assert "occupied_child_lookup_scaled_ns" in profiled
        assert "empty_cell_process_scaled_ns" in profiled
        assert "terminal_record_prologue_scaled_ns" in profiled
        assert "walk_split_residual_ns" in profiled
        remaining = profiled["nested_remaining_traversal_ns"]
        scaled_sum = profiled["walk_split_scaled_sum_ns"]
        residual = profiled["walk_split_residual_ns"]
        overshoot = profiled["walk_split_overshoot_ns"]
        assert remaining + overshoot == residual + scaled_sum
        assert "walk_split_trustworthy" in profiled
        if overshoot > 0:
            assert profiled["walk_split_trustworthy"] is False
        assert isinstance(profiled["record_calls"], int)
        assert isinstance(profiled["covers_eval_calls"], int)
        assert isinstance(profiled["placement_score_eval_calls"], int)
        assert profiled["record_calls"] >= profiled["count"]
        assert profiled["covers_eval_calls"] <= profiled["record_calls"]
        assert profiled["placement_score_eval_calls"] >= profiled["count"]
        assert profiled["record_calls"] <= profiled["terminal_record_prologue_ops"]
        assert profiled["covers_passing_records"] <= profiled["covers_eval_calls"]
        assert profiled["covers_eval_calls"] == (
            profiled["covers_passing_records"] + profiled["covers_false_records"]
        )
        assert profiled["covers_false_records"] == (
            profiled["covers_false_no_future_anchor_records"]
            + profiled["covers_false_remaining_insufficient_records"]
            + profiled["covers_false_reachable_records"]
        )
        placed_hist = profiled["covers_false_placed_len_histogram"]
        assert isinstance(placed_hist, dict)
        assert sum(int(count) for count in placed_hist.values()) == profiled["covers_false_records"]
        composite = profiled["covers_false_composite_histogram"]
        assert isinstance(composite, dict)
        assert sum(int(count) for count in composite.values()) == profiled["covers_false_records"]
        hist = profiled["covers_origin_multiplicity_histogram"]
        assert isinstance(hist, dict)
        hist_records = sum(int(multiplicity) * int(keys) for multiplicity, keys in hist.items())
        assert hist_records == profiled["covers_passing_records"]
        assert profiled["covers_origin_unique_keys"] >= profiled["count"]
        assert (
            profiled["opposite_orientation_single_tile_records"]
            <= profiled["covers_passing_records"]
        )
        assert profiled["same_lane_extra_start_records"] <= profiled["covers_passing_records"]
        assert (
            profiled["leftmost_placed_ne_leftmost_covered_anchor_records"]
            <= profiled["covers_passing_records"]
        )
        assert (
            profiled["ambiguous_unclassifiable_records"]
            <= profiled["covers_passing_records"]
        )
        reasons = profiled["covers_origin_ambiguous_reasons"]
        assert isinstance(reasons, dict)
        for key in (
            "missing_leftmost_covered_anchor_records",
            "mixed_orientation_multitile_records",
            "overlap_orientation_and_extra_start_records",
            "same_key_same_orientation_multiple_fixed_records",
            "duplicate_same_start_records",
        ):
            assert key in reasons
            assert isinstance(reasons[key], int)

    ordinary = generate_plays_max_score(empty_board, empty_rack, lexicon)
    profiled = native_max_play_score_profiled(empty_board, empty_rack, lexicon)
    assert ordinary.max_score == profiled["max_score"]
    assert ordinary.count == profiled["count"]
    assert profiled["movegen_context_cache_enabled"] is False

    src = SEARCH_RS.read_text(encoding="utf-8")
    spawn_hits = 0
    cursor = 0
    while True:
        start = src.find("scope.spawn", cursor)
        if start < 0:
            break
        body = src[start : start + 2500]
        if "parallel_legacy_trial_value" in body or "PersistentLegacyWorkers" in body:
            spawn_hits += 1
            assert "MovegenContextCacheGuard" not in body
        cursor = start + 11
    assert spawn_hits >= 1
    assert "MovegenContextCacheGuard::new(movegen_context_cache)" in src


@pytest.mark.skipif(
    not _profiled_available(),
    reason="requires cargo feature maxscore-profile",
)
def test_profile_script_python_path_report_fields(monkeypatch):
    """Schema/parity of the seedless Python legal-plays path report; no timing thresholds."""
    import sys
    from pathlib import Path

    monkeypatch.setenv("SCRABBLE_NATIVE", "1")
    scripts = Path(__file__).resolve().parents[1] / "scripts"
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    import profile_generate_plays_max_score_opening as profile_script
    import scrabble_native

    lexicon = load_wordlist(default_lexicon_path())
    board = Board()
    rack = tuple(Tile(ch) for ch in "AEINRST")
    ordinary = generate_plays_max_score(board, rack, lexicon)
    report = profile_script.measure_python_legal_plays_path(
        board, rack, lexicon, ordinary.max_score, ordinary.count, scrabble_native
    )
    assert report["warmups"] == profile_script.WARMUPS == 3
    assert report["timed_calls"] == profile_script.TIMED_CALLS == 20
    assert report["mask_context_cleared_before_warmup"] is True
    assert report["assert_call_cache_disabled"] is True
    assert report["parity_all_profiled_and_ordinary_calls"] is True
    assert report["movegen_context_cache_enabled_any"] is False

    first = report["profiled_path"]["first_call"]
    for key in profile_script.PYTHON_BUCKET_KEYS:
        assert key in first
        assert isinstance(first[key], int)
        assert first[key] >= 0
    for key in profile_script.NATIVE_BUCKET_KEYS:
        assert key in first["native"]
        assert isinstance(first["native"][key], int)
        assert first["native"][key] >= 0
    assert first["native"]["nested_label"].startswith("nested")
    assert first["native"]["movegen_context_cache_enabled"] is False
    assert len(report["profiled_path"]["warmup_calls"]) == 3
    assert len(report["profiled_path"]["timed_calls"]) == 20
    timed_mean = report["profiled_path"]["timed_mean"]
    assert "nested_dedup_key_construct_lookup_insert_ns" in timed_mean["native"]
    assert "nested_placement_scored_play_ns" in timed_mean["native"]
    assert "nested_remaining_traversal_ns" in timed_mean["native"]
    assert timed_mean["native"]["walk_split_sample_period"] == 32
    assert "occupied_child_lookup_scaled_ns" in timed_mean["native"]
    assert "walk_split_residual_ns" in timed_mean["native"]
    assert timed_mean["native"]["walk_split_label"].startswith("sampled nested-of-(c)")
    assert first["native"]["record_calls"] >= ordinary.count
    assert first["native"]["covers_eval_calls"] <= first["native"]["record_calls"]
    assert first["native"]["placement_score_eval_calls"] >= ordinary.count
    assert timed_mean["native"]["record_calls"] == first["native"]["record_calls"]
    assert first["native"]["covers_passing_records"] <= first["native"]["covers_eval_calls"]
    assert first["native"]["covers_eval_calls"] == (
        first["native"]["covers_passing_records"] + first["native"]["covers_false_records"]
    )
    assert (
        timed_mean["native"]["covers_false_records"] == first["native"]["covers_false_records"]
    )
    assert (
        timed_mean["native"]["covers_origin_multiplicity_histogram"]
        == first["native"]["covers_origin_multiplicity_histogram"]
    )
    assert (
        timed_mean["native"]["opposite_orientation_single_tile_records"]
        == first["native"]["opposite_orientation_single_tile_records"]
    )
    parent_sum = (
        timed_mean["native"]["setup_elapsed_ns"] + timed_mean["native"]["walk_elapsed_ns"]
    )
    nested_sum = (
        timed_mean["native"]["nested_dedup_key_construct_lookup_insert_ns"]
        + timed_mean["native"]["nested_placement_scored_play_ns"]
        + timed_mean["native"]["nested_remaining_traversal_ns"]
    )
    assert "nested_sum_into_parent" not in timed_mean["native"]
    assert nested_sum != parent_sum or nested_sum > 0

    ordinary_path = report["ordinary_native_max_play_score"]
    assert ordinary_path["instrumentation_path_check_only"] is True
    assert ordinary_path["not_a_speed_claim"] is True
    assert len(ordinary_path["warmup_walls_ns"]) == 3
    assert len(ordinary_path["timed_walls_ns"]) == 20
    vs = report["ordinary_vs_profiled_timed_mean_wall"]
    assert "never a speed claim" in vs["note"]
    assert vs["ordinary_timed_mean_wall_ns"] >= 0
    assert vs["profiled_timed_mean_wall_ns"] >= 0
    required = set(profile_script.PYTHON_PATH_REPORT_FIELDS())
    assert required.issuperset(
        {
            "python_legal_plays_path",
            "warmups",
            "timed_calls",
            "mask_context_cleared_before_warmup",
            "assert_call_cache_disabled",
            "parity_all_profiled_and_ordinary_calls",
            "profiled_path",
            "ordinary_native_max_play_score",
            "ordinary_vs_profiled_timed_mean_wall",
        }
    )
