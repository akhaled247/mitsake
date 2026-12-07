"""Opt-in profile of native generate_plays_best on the opening-cap Rust test setup.

Primary: first opponent-reply generate_plays_best and first ply-1 own-response
generate_plays_best inside native depth-two search, using the same opening
fixture and SearchAgent kwargs as
tests/test_depth2_equity_gate.py::test_depth2_equity_gap_gate_skips_depth2_on_opening_rust.

SearchAgent uses deterministic test RNG seed 11. This is not seedless and is
not an official benchmark seed. The opening fixture JSON also stores a
historical seed field; no official benchmark seed is reserved or invoked.

The standalone public-board best_play_profiled call is a separate
nonrepresentative microcase: it measures the public position before any
search candidate is applied, so it must not be used to explain the cap.

Prints one JSON object to stdout. Does not write vault or research artifacts.
Instrumentation perturbs timings; this is diagnostic output, not a benchmark.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine import native_bridge
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import _rack_counts
from scrabble_engine.native_bridge import (
    _ensure_trie,
    pack_board_cells,
    pack_cross_masks,
)
from scrabble_engine.repo_layout import AI_VAULT_ROOT
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

DEFAULT_FIXTURE = AI_VAULT_ROOT / "experiments" / "sample_opening.json"

# Authority: test_depth2_equity_gap_gate_skips_depth2_on_opening_rust.
# Unspecified SearchAgent kwargs keep current class defaults (candidate_pool=equity,
# reply_eval=max_score, trials/candidates/cap/seed as in the test).
OPENING_RUST_SEARCH_KWARGS = dict(
    seed=11,
    candidates=4,
    trials=2,
    rollout_depth=2,
    rollout_depth_ms_cap=1200.0,
    exact_endgame=False,
)


def _json_safe_profile_value(value):
    if isinstance(value, (bytes, bytearray, memoryview)):
        return [int(b) for b in value]
    if isinstance(value, dict):
        return {k: _json_safe_profile_value(v) for k, v in value.items()}
    if isinstance(value, tuple):
        return [_json_safe_profile_value(v) for v in value]
    if isinstance(value, list):
        return [_json_safe_profile_value(v) for v in value]
    return value


def _stats_payload(stats) -> dict:
    return {
        "rollout_elapsed_ms": stats.rollout_elapsed_ms,
        "root_movegen_ms": stats.root_movegen_ms,
        "native_search_call_ms": stats.native_search_call_ms,
        "full_decision_wall_ms": stats.full_decision_wall_ms,
        "depth2_cap_hit": stats.depth2_cap_hit,
        "depth2_effective_cap_ms": stats.depth2_effective_cap_ms,
        "depth2_cap_meter_elapsed_ms": stats.depth2_cap_meter_elapsed_ms,
        "depth2_trials_full": getattr(stats, "depth2_trials_full", None),
        "depth2_trials_fallback_depth1": getattr(stats, "depth2_trials_fallback_depth1", None),
        "simulations": stats.simulations,
        "opponent_reply_generations": stats.opponent_reply_generations,
        "root_generations": stats.root_generations,
        "diagnostic_movegen_ms": getattr(stats, "diagnostic_movegen_ms", None),
        "diagnostic_ranking_ms": getattr(stats, "diagnostic_ranking_ms", None),
        "diagnostic_trial_body_ms": getattr(stats, "diagnostic_trial_body_ms", None),
        "diagnostic_reply_generation_ms": getattr(stats, "diagnostic_reply_generation_ms", None),
        "diagnostic_trial_setup_ms": getattr(stats, "diagnostic_trial_setup_ms", None),
        "diagnostic_our_response_ms": getattr(stats, "diagnostic_our_response_ms", None),
    }


def _timed_cold_native_lexicon_ensure(lex, scrabble_native) -> dict:
    """Split one cold native_bridge._ensure_trie call; restore wrappers always.

    Temporary script-only patches. Does not change production modules on disk.
    """
    serialization_ms = 0.0
    init_trie_ms = 0.0
    klv2_sync_ms = 0.0
    serialized_byte_count = None
    orig_serialize = native_bridge.serialize_trie_for_native
    orig_init_trie = scrabble_native.init_trie
    orig_klv2 = native_bridge._sync_macondo_klv2

    def timed_serialize(*args, **kwargs):
        nonlocal serialization_ms, serialized_byte_count
        started = time.perf_counter()
        try:
            result = orig_serialize(*args, **kwargs)
        except BaseException:
            serialization_ms += (time.perf_counter() - started) * 1000.0
            raise
        serialization_ms += (time.perf_counter() - started) * 1000.0
        serialized_byte_count = len(result)
        return result

    def timed_init_trie(*args, **kwargs):
        nonlocal init_trie_ms
        started = time.perf_counter()
        try:
            return orig_init_trie(*args, **kwargs)
        finally:
            init_trie_ms += (time.perf_counter() - started) * 1000.0

    def timed_klv2(*args, **kwargs):
        nonlocal klv2_sync_ms
        started = time.perf_counter()
        try:
            return orig_klv2(*args, **kwargs)
        finally:
            klv2_sync_ms += (time.perf_counter() - started) * 1000.0

    native_bridge.serialize_trie_for_native = timed_serialize
    scrabble_native.init_trie = timed_init_trie
    native_bridge._sync_macondo_klv2 = timed_klv2
    aggregate_ensure_ms = 0.0
    try:
        ensure_started = time.perf_counter()
        try:
            native_bridge._ensure_trie(lex)
        finally:
            aggregate_ensure_ms = (time.perf_counter() - ensure_started) * 1000.0
    finally:
        native_bridge.serialize_trie_for_native = orig_serialize
        scrabble_native.init_trie = orig_init_trie
        native_bridge._sync_macondo_klv2 = orig_klv2
    return {
        "serialization_ms": serialization_ms,
        "init_trie_ms": init_trie_ms,
        "klv2_sync_ms": klv2_sync_ms,
        "aggregate_ensure_ms": aggregate_ensure_ms,
        "serialized_byte_count": serialized_byte_count,
        "decomposition_sum_ms": serialization_ms + init_trie_ms + klv2_sync_ms,
    }


def _require_native_capture_apis(scrabble_native, names: tuple[str, ...]) -> None:
    for name in names:
        if not hasattr(scrabble_native, name):
            raise SystemExit(f"scrabble_native.{name} is missing; rebuild the extension")


def _captured_best_play_parity(stage: str, profile: dict, scrabble_native) -> dict:
    for key in ("board", "rack_counts", "cross_masks"):
        if key not in profile:
            raise SystemExit(f"{stage} capture missing {key}")
    capture_board = bytes(profile["board"])
    capture_rack_counts = list(profile["rack_counts"])
    capture_cross_masks = list(profile["cross_masks"])
    unprofiled = scrabble_native.best_play(
        capture_board, capture_rack_counts, capture_cross_masks
    )
    unprofiled_count = None if unprofiled is None else unprofiled[-1]
    matches = profile["best"] == unprofiled and profile["count"] == unprofiled_count
    if not matches:
        raise SystemExit(
            f"{stage}: profiled best/count != unprofiled best_play"
        )
    return {
        "stage": stage,
        "profile_matches_unprofiled": True,
        "profile": _json_safe_profile_value(profile),
    }


def _standalone_public_board_microcase(lex, game, scrabble_native) -> dict:
    view = game.public_view()
    _ensure_trie(lex)
    board = pack_board_cells(view.board)
    rack_counts = _rack_counts(view.rack)
    cross_masks = pack_cross_masks(view.board, lex)
    unprofiled = scrabble_native.best_play(board, rack_counts, cross_masks)
    profile = scrabble_native.best_play_profiled(board, rack_counts, cross_masks)
    unprofiled_count = None if unprofiled is None else unprofiled[-1]
    result_matches_unprofiled = (
        profile["best"] == unprofiled and profile["count"] == unprofiled_count
    )
    if not result_matches_unprofiled:
        raise SystemExit(
            "standalone microcase: profiled best/count != unprofiled best_play"
        )
    return {
        "representative_of_depth2_reply": False,
        "position": "after_one_greedy_opening_public_board_before_search_candidate",
        "result_matches_unprofiled": True,
        "profile": _json_safe_profile_value(profile),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Diagnostic: first native depth-two opponent-reply and own-response "
            "generate_plays_best on the opening-cap Rust test setup. Not a benchmark."
        )
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        default=DEFAULT_FIXTURE,
        help="Checked-in exact opening JSON (default: sample_opening.json).",
    )
    parser.add_argument(
        "--skip-standalone-microcase",
        action="store_true",
        help="Omit the nonrepresentative public-board best_play_profiled call.",
    )
    args = parser.parse_args()
    fixture = args.fixture.resolve()
    if not fixture.is_file():
        raise SystemExit(f"fixture not found: {fixture}")

    lexicon_path = default_lexicon_path()
    if not lexicon_path.is_file():
        raise SystemExit(f"local NWL23 lexicon not found: {lexicon_path}")

    os.environ.pop("SCRABBLE_ENGINE", None)

    lex = get_cached_lexicon(str(lexicon_path))
    game = build_after_one_greedy_opening(fixture, lex)
    view = game.public_view(0)

    import scrabble_native

    _require_native_capture_apis(
        scrabble_native,
        (
            "arm_depth2_first_reply_best_play_profile",
            "last_depth2_first_reply_best_play_profile",
            "arm_depth2_first_own_response_best_play_profile",
            "last_depth2_first_own_response_best_play_profile",
        ),
    )

    agent = SearchAgent(**OPENING_RUST_SEARCH_KWARGS)
    agent.diagnostic_depth2_stage_timing = True
    # One cold _ensure_trie; wrappers restored before choose so search stays warm.
    cold_ensure = _timed_cold_native_lexicon_ensure(lex, scrabble_native)
    native_lexicon_ensure_ms = cold_ensure["aggregate_ensure_ms"]
    scrabble_native.arm_depth2_first_reply_best_play_profile()
    scrabble_native.arm_depth2_first_own_response_best_play_profile()
    agent.choose(view)
    if agent.last_stats is None:
        raise SystemExit("SearchAgent.choose produced no last_stats")
    reply_profile = scrabble_native.last_depth2_first_reply_best_play_profile()
    if reply_profile is None:
        raise SystemExit(
            "no in-rollout first-reply generate_plays_best capture; "
            "native path may not have taken the default opponent-reply branch"
        )
    own_response_profile = (
        scrabble_native.last_depth2_first_own_response_best_play_profile()
    )
    if own_response_profile is None:
        raise SystemExit(
            "no in-rollout first own-response generate_plays_best capture; "
            "native path may not have taken the default ply-1 counter branch"
        )
    reply_payload = _captured_best_play_parity(
        "opponent_reply", reply_profile, scrabble_native
    )
    own_response_payload = _captured_best_play_parity(
        "own_response", own_response_profile, scrabble_native
    )
    opponent_reply_parity = reply_payload["profile_matches_unprofiled"]
    own_response_parity = own_response_payload["profile_matches_unprofiled"]

    out = {
        "kind": "diagnostic_not_benchmark",
        "instrumentation_perturbs_timings": True,
        "fixture": str(fixture),
        "lexicon_path": str(lexicon_path),
        "lexicon_name": lex.name,
        "test_rng_seed": 11,
        "official_benchmark_seed_used": False,
        "fixture_contains_stored_historical_seed": True,
        "official_benchmark_seed_reserved_or_invoked": False,
        "authority_test": (
            "mitsake/tests/test_depth2_equity_gate.py::"
            "test_depth2_equity_gap_gate_skips_depth2_on_opening_rust"
        ),
        "search_agent_kwargs": OPENING_RUST_SEARCH_KWARGS,
        "native_lexicon_ensure_ms": native_lexicon_ensure_ms,
        "native_lexicon_ensure_scope": (
            "aggregate_ensure_trie_including_native_trie_init_and_klv2_sync"
        ),
        "native_lexicon_ensure_timing_label": "cold",
        "serialization_ms": cold_ensure["serialization_ms"],
        "init_trie_ms": cold_ensure["init_trie_ms"],
        "klv2_sync_ms": cold_ensure["klv2_sync_ms"],
        "aggregate_ensure_ms": cold_ensure["aggregate_ensure_ms"],
        "serialized_byte_count": cold_ensure["serialized_byte_count"],
        "decomposition_sum_ms": cold_ensure["decomposition_sum_ms"],
        "search_timing_label": "warm",
        "stage_parity": {
            "opponent_reply": opponent_reply_parity,
            "own_response": own_response_parity,
        },
        "depth2_first_reply_generate_plays_best": {
            "stage": "opponent_reply",
            "representative_of_depth2_reply": True,
            "actual_reply_profile_matches_unprofiled": opponent_reply_parity,
            "profile": reply_payload["profile"],
        },
        "depth2_first_own_response_generate_plays_best": {
            "stage": "own_response",
            "representative_of_depth2_own_response": True,
            "actual_own_response_profile_matches_unprofiled": own_response_parity,
            "profile": own_response_payload["profile"],
        },
        "search_diagnostic": _stats_payload(agent.last_stats),
    }
    if not args.skip_standalone_microcase:
        if not hasattr(scrabble_native, "best_play_profiled"):
            raise SystemExit(
                "scrabble_native.best_play_profiled is missing; rebuild the extension"
            )
        out["standalone_public_board_microcase"] = _standalone_public_board_microcase(
            lex, game, scrabble_native
        )
    json.dump(out, sys.stdout, separators=(",", ":"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
