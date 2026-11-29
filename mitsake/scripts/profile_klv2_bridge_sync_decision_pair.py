"""Pair prior and current KLV2 bridge synchronization on public decisions."""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from profile_klv2_bridge_decision import _view_from_public_trace_row
from scrabble_engine import klv2_reader, native_bridge
from scrabble_engine.agents import SearchAgent
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import notation


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--public-turns-jsonl", type=Path)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--candidates", type=int, default=6)
    parser.add_argument("--trials", type=int, default=4)
    parser.add_argument("--candidate-pool", default="equity")
    parser.add_argument("--rollout-depth", type=int, choices=(1, 2), default=1)
    parser.add_argument("--rollout-depth-ms-cap", type=float, default=2500.0)
    parser.add_argument("--depth2-inner-eval", choices=("score", "static_equity"), default="score")
    parser.add_argument("--diagnostic-stage-timing", action="store_true")
    parser.add_argument("--pair-movegen-context-cache", action="store_true")
    parser.add_argument("--pair-incremental-cross-masks", action="store_true")
    parser.add_argument("--pair-depth2-integrated-caches", action="store_true")
    args = parser.parse_args()
    if sum((args.pair_movegen_context_cache, args.pair_incremental_cross_masks, args.pair_depth2_integrated_caches)) > 1:
        raise SystemExit("choose only one paired depth-2 optimization mode")
    if (args.pair_movegen_context_cache or args.pair_incremental_cross_masks or args.pair_depth2_integrated_caches) and args.rollout_depth != 2:
        raise SystemExit("paired depth-2 optimizations require --rollout-depth 2")

    os.environ["SCRABBLE_ENGINE"] = "rust"
    if not klv2_reader.configured_klv2_path().is_file():
        raise SystemExit("configured local NWL23 KLV2 table is required")
    import scrabble_native

    trace_path = args.public_turns_jsonl or (
        ROOT.parent
        / "ai-vault-scrabble"
        / "AI_Vault"
        / "experiments"
        / "M-794_data"
        / "20297468"
        / "control"
        / "turns.jsonl"
    )
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    rows = [
        json.loads(line)
        for line in trace_path.read_text(encoding="utf-8").splitlines()
        if line
    ]
    views = [
        _view_from_public_trace_row(row, lexicon)
        for row in rows
    ]
    native_bridge._ensure_trie(lexicon)
    if not scrabble_native.nwl23_klv2_loaded():
        raise RuntimeError("KLV2 table was not loaded before profiling")

    current_sync = native_bridge._sync_macondo_klv2

    def prior_sync(current_lexicon):
        from scrabble_engine.klv2_reader import ensure_rust_klv2, lexicon_uses_klv2

        if lexicon_uses_klv2(current_lexicon.name):
            if not ensure_rust_klv2(current_lexicon.name):
                scrabble_native.clear_nwl23_klv2()
        else:
            scrabble_native.clear_nwl23_klv2()

    paired_treatment = (
        args.pair_movegen_context_cache
        or args.pair_incremental_cross_masks
        or args.pair_depth2_integrated_caches
    )
    arms = ("control", "treatment") if paired_treatment else ("prior", "current")
    results: dict[str, list[list[dict]]] = {arm: [[] for _ in views] for arm in arms}
    try:
        for repetition in range(args.repetitions):
            for position, view in enumerate(views):
                order = arms if (repetition + position) % 2 == 0 else tuple(reversed(arms))
                for arm in order:
                    sync_prior = arm == "prior" and not paired_treatment
                    native_bridge._sync_macondo_klv2 = prior_sync if sync_prior else current_sync
                    agent = SearchAgent(
                        seed=0,
                        candidates=args.candidates,
                        trials=args.trials,
                        candidate_pool=args.candidate_pool,
                        rollout_depth=args.rollout_depth,
                        rollout_depth_ms_cap=args.rollout_depth_ms_cap,
                        depth2_inner_eval=args.depth2_inner_eval,
                        search_depth2_movegen_context_cache=(
                            (args.pair_movegen_context_cache or args.pair_depth2_integrated_caches)
                            and arm == "treatment"
                        ),
                        incremental_cross_masks=(
                            (args.pair_incremental_cross_masks or args.pair_depth2_integrated_caches)
                            and arm == "treatment"
                        ),
                        exact_endgame=False,
                    )
                    agent.diagnostic_depth2_stage_timing = args.diagnostic_stage_timing
                    started = time.perf_counter()
                    move = agent.choose(view)
                    elapsed = time.perf_counter() - started
                    stats = agent.last_stats
                    if stats is None:
                        raise RuntimeError("missing SearchStats")
                    results[arm][position].append(
                        {
                            "wall_seconds": elapsed,
                            "move": notation(view.board, move),
                            "candidates": stats.candidates,
                            "trials": stats.trials,
                            "simulations": stats.simulations,
                            # Timers/counters can overlap; retain them as
                            # attribution signals rather than additive slices.
                            "root_gen_seconds": stats.root_gen_seconds,
                            "reply_seconds": stats.reply_seconds,
                            "sampling_seconds": stats.sampling_seconds,
                            "rollout_elapsed_ms": stats.rollout_elapsed_ms,
                            "native_search_call_ms": stats.native_search_call_ms,
                            "root_movegen_ms": stats.root_movegen_ms,
                            "opponent_reply_generations": stats.opponent_reply_generations,
                            "opponent_reply_play_generations": stats.opponent_reply_play_generations,
                            "our_counter_generations": stats.our_counter_generations,
                            "depth2_trials_full": stats.depth2_trials_full,
                            "depth2_trials_fallback_depth1": stats.depth2_trials_fallback_depth1,
                            "depth2_movegen_contexts_built": stats.depth2_movegen_contexts_built,
                            "depth2_movegen_contexts_reused": stats.depth2_movegen_contexts_reused,
                            "depth2_cross_mask_entries_updated": stats.depth2_cross_mask_entries_updated,
                            "diagnostic_movegen_ms": stats.diagnostic_movegen_ms,
                            "diagnostic_ranking_ms": stats.diagnostic_ranking_ms,
                            "diagnostic_trial_setup_ms": stats.diagnostic_trial_setup_ms,
                            "diagnostic_trial_body_ms": stats.diagnostic_trial_body_ms,
                            "diagnostic_reply_generation_ms": stats.diagnostic_reply_generation_ms,
                            "diagnostic_our_response_ms": stats.diagnostic_our_response_ms,
                            "diagnostic_refill_draw_ms": stats.diagnostic_refill_draw_ms,
                            "diagnostic_cross_mask_ms": stats.diagnostic_cross_mask_ms,
                        }
                    )
                print(
                    json.dumps(
                        {"repetition": repetition, "position": position},
                    ),
                    flush=True,
                )
    finally:
        native_bridge._sync_macondo_klv2 = current_sync

    position_summary = []
    for position, view in enumerate(views):
        left_rows = results[arms[0]][position]
        right_rows = results[arms[1]][position]
        if len({row["move"] for row in left_rows + right_rows}) != 1:
            raise RuntimeError(f"sync variants selected different actions at position {position}")
        for prior, current in zip(left_rows, right_rows):
            if (prior["candidates"], prior["trials"], prior["simulations"]) != (
                current["candidates"], current["trials"], current["simulations"]
            ):
                raise RuntimeError(f"search work differed at position {position}")
            if args.rollout_depth == 2 and (
                prior["depth2_trials_full"],
                prior["depth2_trials_fallback_depth1"],
            ) != (
                current["depth2_trials_full"],
                current["depth2_trials_fallback_depth1"],
            ):
                raise RuntimeError(f"depth-2 completed work differed at position {position}")
        left_median = statistics.median(row["wall_seconds"] for row in left_rows)
        right_median = statistics.median(row["wall_seconds"] for row in right_rows)
        position_summary.append({
                "position": position,
                "bag_count": view.bag_count,
                "move": left_rows[0]["move"],
                f"{arms[0]}_median_seconds": left_median,
                f"{arms[1]}_median_seconds": right_median,
                f"{arms[1]}_over_{arms[0]}_ratio": right_median / left_median,
            })

    totals = {
        arm: [
            sum(results[arm][position][repetition]["wall_seconds"] for position in range(len(views)))
            for repetition in range(args.repetitions)
        ]
        for arm in arms
    }
    medians = {arm: statistics.median(values) for arm, values in totals.items()}
    stage_summary = {}
    for arm in arms:
        flat = [row for per_position in results[arm] for row in per_position]
        stage_summary[arm] = {
            key: statistics.median(float(row[key]) for row in flat)
            for key in (
                "wall_seconds", "root_gen_seconds", "reply_seconds",
                "sampling_seconds", "rollout_elapsed_ms",
                "native_search_call_ms", "root_movegen_ms",
                "diagnostic_movegen_ms", "diagnostic_ranking_ms",
                "diagnostic_trial_setup_ms", "diagnostic_trial_body_ms",
                "diagnostic_reply_generation_ms", "diagnostic_our_response_ms",
                "diagnostic_refill_draw_ms", "diagnostic_cross_mask_ms",
            )
        }
        stage_summary[arm].update({
            key: sum(int(row[key]) for row in flat)
            for key in (
                "opponent_reply_generations", "opponent_reply_play_generations",
                "our_counter_generations", "depth2_trials_full",
                "depth2_trials_fallback_depth1",
                "depth2_movegen_contexts_built", "depth2_movegen_contexts_reused",
                "depth2_cross_mask_entries_updated",
            )
        })
    artifact = {
        "classification": (
            "paired Rust depth-2 combined context/cross-mask integration; local only"
            if args.pair_depth2_integrated_caches
            else
            "paired Rust depth-2 movegen-context-cache diagnostic; local only"
            if args.pair_movegen_context_cache
            else "paired Rust depth-2 incremental cross-mask diagnostic; local only"
            if args.pair_incremental_cross_masks
            else "paired Rust SearchAgent decision timing; local diagnostic only"
        ),
        "source_use": "public predecision board, scores, bag, player and rack sizes only",
        "rack_source": "synthetic inventory-valid racks",
        "position_source": str(trace_path),
        "positions": len(views),
        "repetitions_per_arm_per_position": args.repetitions,
        "search": {
            "engine": "rust",
            "seed": 0,
            "candidates": args.candidates,
            "trials": args.trials,
            "candidate_pool": args.candidate_pool,
            "rollout_depth": args.rollout_depth,
            "rollout_depth_ms_cap": args.rollout_depth_ms_cap,
            "depth2_inner_eval": args.depth2_inner_eval,
            "diagnostic_stage_timing": args.diagnostic_stage_timing,
            "movegen_context_cache": args.pair_movegen_context_cache or args.pair_depth2_integrated_caches,
            "incremental_cross_masks": args.pair_incremental_cross_masks or args.pair_depth2_integrated_caches,
        },
        "paired_total_wall_seconds": totals,
        "median_paired_total_wall_seconds": medians,
        f"{arms[1]}_over_{arms[0]}_ratio": medians[arms[1]] / medians[arms[0]],
        "stage_summary": stage_summary,
        "positions_detail": position_summary,
        "platform": platform.platform(),
    }
    if args.diagnostic_stage_timing and args.rollout_depth == 2:
        diagnostic_total = sum(
            stage_summary[arm][key]
            for arm in arms
            for key in (
                "diagnostic_movegen_ms", "diagnostic_ranking_ms",
                "diagnostic_trial_setup_ms", "diagnostic_trial_body_ms",
                "diagnostic_reply_generation_ms", "diagnostic_our_response_ms",
                "diagnostic_refill_draw_ms", "diagnostic_cross_mask_ms",
            )
        )
        if diagnostic_total <= 0:
            raise RuntimeError("depth-2 diagnostic timers were all zero")
    if args.pair_movegen_context_cache or args.pair_depth2_integrated_caches:
        control_reuses = stage_summary["control"]["depth2_movegen_contexts_reused"]
        treatment_reuses = stage_summary["treatment"]["depth2_movegen_contexts_reused"]
        if control_reuses != 0 or treatment_reuses == 0:
            raise RuntimeError(
                "context-cache arm accounting invalid: "
                f"control reuses={control_reuses}, treatment reuses={treatment_reuses}"
            )
    if args.pair_incremental_cross_masks or args.pair_depth2_integrated_caches:
        control_updates = stage_summary["control"]["depth2_cross_mask_entries_updated"]
        treatment_updates = stage_summary["treatment"]["depth2_cross_mask_entries_updated"]
        if control_updates != 0 or treatment_updates == 0:
            raise RuntimeError(
                "incremental cross-mask accounting invalid: "
                f"control updates={control_updates}, treatment updates={treatment_updates}"
            )
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(artifact, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "json": str(args.json_out),
                "median_paired_total_wall_seconds": medians,
                f"{arms[1]}_over_{arms[0]}_ratio": artifact[f"{arms[1]}_over_{arms[0]}_ratio"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
