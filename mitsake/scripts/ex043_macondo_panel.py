"""EX-043: search vs Macondo with fixed CGP (bot-format opponent rack hidden)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.benchmark_seeds import panel_game_seeds, validate_panel_seeds
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_match import play_search_vs_macondo
from scrabble_engine.macondo_siu import (
    DEFAULT_EXTERNAL_STOP_GRACE_MS,
    DEFAULT_EXTERNAL_STOP_RESERVE_MS,
)
from scrabble_engine.macondo_opponents import (
    CGP_BOT_ORACLE,
    SIU_ORACLE,
    DEFAULT_MACONDO_OPPONENT,
    assert_panel_ready,
    get_macondo_opponent,
    macondo_shell_executable,
    require_cgp_bot_helper,
    resolve_lua_script,
)
from scrabble_engine.search_diagnostics import aggregate_search_diagnostics
from scripts.run_bench_external import build_seed_manifest, merge_external_scores

DEFAULT_MACONDO = Path(__file__).resolve().parents[2] / ".tools" / "macondo-v0.13.8"
DEFAULT_EX_ID = "EX-043"


def _warm_native_search(lexicon) -> float:
    """Load the native bridge and lexicon trie before timed game decisions."""
    started = time.perf_counter()
    from scrabble_engine.native_bridge import _ensure_trie

    _ensure_trie(lexicon)
    return (time.perf_counter() - started) * 1000.0


def _write_progress(handle, record: dict) -> None:  # noqa: ANN001
    handle.write(json.dumps(record, separators=(",", ":"), ensure_ascii=True) + "\n")
    handle.flush()
    os.fsync(handle.fileno())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="EX-043 Macondo panel (fixed CGP)")
    parser.add_argument("--base-seed", type=int, default=20261711)
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument(
        "--seat-swap-pairs",
        action="store_true",
        help="run adjacent game pairs on the same seed with search assigned to opposite seats",
    )
    parser.add_argument(
        "--preserve-agent-racks",
        action="store_true",
        help="with --seat-swap-pairs, keep each engine's initial rack fixed as seats reverse",
    )
    parser.add_argument("--macondo-dir", type=Path, default=DEFAULT_MACONDO)
    parser.add_argument("--macondo-exe", type=Path, default=None)
    parser.add_argument("--opponent-version", default=None)
    parser.add_argument("--siu-data-path", type=Path, default=None)
    parser.add_argument("--siu-model", default=None)
    parser.add_argument("--siu-onnx-runtime-lib", type=Path, default=None)
    parser.add_argument("--siu-threads", type=int, default=1)
    parser.add_argument("--siu-onnx-threads", type=int, default=1)
    parser.add_argument("--siu-movetime-ms", type=int, default=1000)
    parser.add_argument("--search-workers", type=int, choices=(1, 2, 4), default=4)
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--progress-jsonl-out", type=Path, default=None)
    parser.add_argument(
        "--turn-jsonl-out",
        type=Path,
        default=None,
        help="optional JSONL stream of actual post-transition turn events",
    )
    parser.add_argument(
        "--include-search-rack-in-turns",
        action="store_true",
        help="include only the acting Mitsake rack on its own search-seat turns (requires --turn-jsonl-out)",
    )
    parser.add_argument(
        "--include-macondo-rack-in-turns",
        action="store_true",
        help="include the actual Macondo rack only in post-choice turn telemetry (requires --turn-jsonl-out)",
    )
    parser.add_argument(
        "--include-search-public-views-in-turns",
        action="store_true",
        help="include public state snapshots only at Mitsake search decisions (requires --turn-jsonl-out)",
    )
    parser.add_argument(
        "--search-decision-diagnostics",
        action="store_true",
        help="include root-candidate trial summaries at search decisions; requires search public views and turn JSONL",
    )
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--lexicon", default=str(default_lexicon_path()))
    parser.add_argument("--smoke-compat", action="store_true", help="run 3-game compat gate first")
    parser.add_argument(
        "--experiment-id",
        default=DEFAULT_EX_ID,
        help="experiment id for manifest/JSON (default EX-043)",
    )
    parser.add_argument(
        "--macondo-opponent",
        default=DEFAULT_MACONDO_OPPONENT,
        help="S4 opponent id (default macondo-hasty)",
    )
    parser.add_argument(
        "--search-trials",
        type=int,
        default=None,
        help="SearchAgent trials override (default champion 4); for preregistered ladder improvement panels",
    )
    parser.add_argument(
        "--search-candidates",
        type=int,
        default=None,
        help="SearchAgent candidates override (default champion 6)",
    )
    parser.add_argument(
        "--search-endgame-aware-eval",
        action="store_true",
        help="Opt in to bag-empty endgame-adjusted static ranking and trial values",
    )
    parser.add_argument(
        "--search-pre-endgame-aware-eval",
        action="store_true",
        help="Opt in to bag-1-12 pre-endgame-adjusted static ranking and trial values",
    )
    parser.add_argument("--search-rollout-depth", type=int, default=None)
    parser.add_argument("--search-rollout-depth-ms-cap", type=float, default=None)
    parser.add_argument("--search-total-decision-deadline-ms", type=float, default=None)
    parser.add_argument(
        "--search-recompute-equity-for-rank-comparisons",
        action="store_true",
        help="Use the pre-cache comparator in equity-score-union ranking experiments",
    )
    parser.add_argument(
        "--search-warmup-native",
        action="store_true",
        help="load the native bridge and lexicon trie before per-decision timing",
    )
    parser.add_argument("--search-cooperative-movegen-deadline", action="store_true")
    parser.add_argument("--search-decision-deadline-reserve-ms", type=float, default=0.0)
    parser.add_argument("--search-immediate-rackout-override", action="store_true")
    parser.add_argument(
        "--search-terminal-rollout-eval",
        action="store_true",
        help="Opt in to paired public-world terminal rollout evaluation in the late bag window",
    )
    parser.add_argument("--search-terminal-rollout-max-bag", type=int, default=6)
    parser.add_argument("--search-terminal-rollout-worlds", type=int, default=14)
    parser.add_argument("--search-terminal-rollout-deadline-ms", type=float, default=1700.0)
    parser.add_argument("--search-terminal-rollout-guard", action="store_true")
    parser.add_argument("--search-terminal-rollout-bagless-min-tiles", type=int, default=7)
    parser.add_argument("--search-terminal-rollout-bagless-max-tiles", type=int, default=14)
    parser.add_argument("--search-terminal-rollout-bagless-candidates", type=int, default=24)
    parser.add_argument("--search-terminal-rollout-bagless-opponent-replies", type=int, default=1)
    parser.add_argument(
        "--search-terminal-rollout-bagless-opponent-reply-aggregate",
        choices=("min", "mean"),
        default="min",
    )
    parser.add_argument("--search-bagless-wdl-certification", action="store_true")
    parser.add_argument("--search-bagless-wdl-certification-min-tiles", type=int, default=7)
    parser.add_argument("--search-bagless-wdl-certification-max-tiles", type=int, default=10)
    parser.add_argument("--search-bagless-wdl-certification-margin-limit", type=int, default=30)
    parser.add_argument(
        "--search-bagless-wdl-certification-candidate-budget-ms",
        type=float,
        default=3000.0,
    )
    parser.add_argument(
        "--search-exact-small-bag-enumeration-max",
        type=int,
        default=0,
    )
    parser.add_argument(
        "--search-early-rack-board-trajectory-residual",
        action="store_true",
    )
    parser.add_argument(
        "--search-early-rack-board-min-bag",
        type=int,
        default=20,
    )
    parser.add_argument(
        "--search-early-rack-board-worlds",
        type=int,
        default=4,
    )
    parser.add_argument(
        "--search-early-rack-board-same-rack-correction",
        action="store_true",
    )
    parser.add_argument(
        "--search-early-rack-board-correction-shrink",
        type=float,
        default=0.25,
    )
    parser.add_argument(
        "--search-learned-score-sacrifice-guard",
        action="store_true",
    )
    parser.add_argument(
        "--search-reply-counter-exposure",
        action="store_true",
    )
    parser.add_argument(
        "--search-bingo-access-residual",
        action="store_true",
    )
    parser.add_argument(
        "--search-mlmc-turn-pair",
        action="store_true",
    )
    parser.add_argument(
        "--search-g01-same-score-geometry",
        action="store_true",
    )
    parser.add_argument(
        "--search-a101-paired-advantage",
        action="store_true",
    )
    parser.add_argument(
        "--search-a102-direct-match-equity",
        action="store_true",
    )
    parser.add_argument(
        "--search-a104-td-afterstate",
        action="store_true",
    )
    parser.add_argument(
        "--search-a105-sparse-pairs",
        action="store_true",
    )
    parser.add_argument(
        "--search-a106-future-points",
        action="store_true",
    )
    parser.add_argument(
        "--search-a107-policy-distill",
        action="store_true",
    )
    parser.add_argument(
        "--search-a133-edge-migration",
        action="store_true",
    )
    parser.add_argument(
        "--search-a141-bingo-cost",
        action="store_true",
    )
    parser.add_argument(
        "--search-value104-option-value",
        action="store_true",
    )
    parser.add_argument(
        "--search-recovery111-price",
        action="store_true",
    )
    parser.add_argument(
        "--search-value109-event-hazards",
        action="store_true",
    )
    parser.add_argument(
        "--search-recovery112-dupclear",
        action="store_true",
    )
    parser.add_argument(
        "--search-exact-endgame-tile-threshold",
        type=int,
        default=6,
        help="Expand exact empty-bag solve to this total rack-tile threshold (EX-221)",
    )
    parser.add_argument(
        "--search-exact-endgame-anytime-tiles",
        type=int,
        default=0,
        help="After depth-1, spend remaining decision clock on exact bag-empty search up to this many combined rack tiles (0 disables)",
    )
    parser.add_argument(
        "--search-exact-endgame-anytime-win-certificate-ms",
        type=int,
        default=0,
        help="Reserve up to this many ms of the anytime bag-empty budget for a threshold complete-win fallback after the exact-spread slice (0 disables; requires anytime tiles > 0)",
    )
    parser.add_argument(
        "--search-exact-endgame-keep-completed-action",
        action="store_true",
        help="Keep the last completed legal root action when a bounded exact solve times out",
    )
    parser.add_argument(
        "--search-exact-endgame-root-order",
        type=int,
        choices=(0, 13),
        default=0,
        help="Native exact root search mode: 0 baseline, 13 bounded root PVS",
    )
    parser.add_argument(
        "--search-depth2-objective",
        choices=("spread", "win_prob", "empirical_win_prob", "cvar25", "margin_cvar25", "despot", "despot_bound", "imm_backup"),
        default="spread",
        help="Rank depth-2 trials by spread, win probability, CVaR, state-conditioned CVaR, or policy value",
    )
    parser.add_argument("--search-depth2-transition", choices=("legacy", "legal_state"), default="legacy")
    parser.add_argument("--search-depth2-rack-sampling", choices=("uniform", "bingo_stratified", "board_bingo_stratified"), default="uniform")
    parser.add_argument("--search-clock-policy", choices=("flat", "branch_complexity", "move_stability", "game_time_fixed", "game_time_bank"), default="flat")
    parser.add_argument("--search-depth2-allocator", choices=("uniform", "uniform_fixed12", "puct_root", "progressive_widening", "uniform_total", "ucbv_root", "paired_sequential_halving", "wide_paired_sequential_halving", "parallel_paired_sequential_halving", "parallel_uniform_fixed12"), default="uniform")
    parser.add_argument("--search-bingo-quiescence-extension", action="store_true")
    parser.add_argument("--search-bingo-threat-extension", action="store_true")
    parser.add_argument("--search-lead-flip-extension", action="store_true")
    parser.add_argument("--search-incremental-cross-masks", action="store_true")
    parser.add_argument("--search-depth2-rave-rack-leave", action="store_true")
    parser.add_argument("--search-parallel-rollouts", action="store_true")
    parser.add_argument("--search-adaptive-late-game-depth", action="store_true")
    parser.add_argument("--search-adaptive-late-game-depth-plies", type=int, choices=(4, 6), default=4)
    parser.add_argument(
        "--search-bagless-horizon-endgame",
        action="store_true",
        help="Enable opt-in common-horizon search when the bag is empty (M808/M809)",
    )
    parser.add_argument(
        "--search-bagless-horizon-workers",
        type=int,
        choices=(1, 2, 3, 4),
        default=1,
        help="Worker count for the opt-in bagless horizon root search (M817)",
    )
    parser.add_argument("--search-parallel-root-policy", choices=("legacy_fixed", "fixed", "wu_uct", "top_two_thompson"), default="legacy_fixed")
    parser.add_argument("--search-parallel-root-movegen", action="store_true")
    parser.add_argument("--search-rack-point-control-variate", action="store_true")
    parser.add_argument("--search-antithetic-rack-pairs", action="store_true")
    parser.add_argument("--search-complete-game-rollouts", action="store_true")
    parser.add_argument("--search-depth2-mccfr-rack-response", action="store_true")
    parser.add_argument("--search-depth2-ismcts-rack-response", action="store_true")
    parser.add_argument("--search-depth2-movegen-context-cache", action="store_true")
    parser.add_argument("--search-depth2-symmetric-root-support", action="store_true")
    parser.add_argument("--search-gumbel-root-policy-improvement", action="store_true")
    parser.add_argument(
        "--search-opponent-rack-model",
        choices=(
            "uniform", "observed_play_posterior", "counterfactual_choice_filter",
            "persistent_observed_play_smc", "resample_move_observed_play",
            "draw_conditioned_observed_play", "observed_play_softmax_posterior",
            "observed_play_softmax_native_budgeted_posterior",
            "observed_play_softmax_phase_budgeted_posterior",
            "observed_play_softmax_gaddag_posterior",
            "observed_play_softmax_adaptive_gaddag_posterior",
        ),
        default="uniform",
        help="Opponent rack prior model (EX-222 one-step, EX-243 persistent SMC, or EX-257 resample-move)",
    )
    parser.add_argument(
        "--search-reply-eval",
        default=None,
        choices=("max_score", "max_equity", "level5_mix", "equity_softmax_all", "equity_softmax_stream", "equity_softmax_phase_stream", "equity_softmax_hasty_stream", "equity_softmax_simming_stream", "minimax_regret"),
        help="SearchAgent reply_eval override (default champion max_score)",
    )
    parser.add_argument(
        "--search-rollout-utility",
        default=None,
        choices=(
            "legacy", "equity_minus_reply_score", "root_playout_spread",
            "legacy_minus_opponent_leave", "max_equity_reply_legacy",
        ),
        help="SearchAgent rollout_utility override (default champion legacy)",
    )
    parser.add_argument(
        "--search-allow-score-sacrifice",
        action="store_true",
        help="Disable the production score-sacrifice guard for a paired research comparison",
    )
    parser.add_argument(
        "--search-skip-sole-feasible-guard",
        action="store_true",
        help="Opt in to skipping rollouts when static rank one is the only score-feasible root",
    )
    parser.add_argument(
        "--search-candidate-pool",
        default=None,
        choices=("equity", "equity_score_union", "equity_score_union_capfill", "equity4_score8", "equity4_score8_budget96", "equity4_score8_capfill", "equity4_score8_fill12", "equity4_score4_fill8", "strategic_action_abstraction", "pareto_score_leave_exposure"),
        help="Root candidates: equity, equity-score union, or strategic action abstraction",
    )
    parser.add_argument(
        "--search-pair-trial-samples",
        action="store_true",
        help="Share sampled opponent racks and residual draw worlds across candidates (EX-220)",
    )
    parser.add_argument(
        "--search-native-partial-opponent-rack",
        action="store_true",
        help="M-1005 opt-in native partial opponent-rack draw (requires --search-pair-trial-samples and 12x64 spread court)",
    )
    parser.add_argument(
        "--search-depth2-parallel-inner-movegen",
        action="store_true",
        help="M-1016 opt-in parallel inner-trial generate_plays_best (12x64 legacy spread court)",
    )
    parser.add_argument(
        "--search-equity-lead-floor",
        type=float,
        default=None,
        help="Keep non-equity rollout only if lead >= floor (EX-122 equity-static probe)",
    )
    parser.add_argument(
        "--search-depth2-equity-gap-max",
        type=float,
        default=None,
        help="Skip depth-2 when equity(#1)-equity(#2) > max (M-95 / EX-188); disables rust path",
    )
    parser.add_argument(
        "--search-match-margin-weight",
        type=float,
        default=None,
        help="Add weight×spread to each depth-2 trial (EX-198)",
    )
    parser.add_argument(
        "--search-depth2-trial-rebalance-top-k",
        type=int,
        default=None,
        help="Reallocate trials among top-k equity candidates (EX-199)",
    )
    parser.add_argument(
        "--search-leave-weighted-rack-sample",
        type=float,
        default=None,
        help="Leave-weighted opponent rack sampling scale (EX-200)",
    )
    parser.add_argument(
        "--search-depth2-pv-candidate-first",
        action="store_true",
        help="Reorder depth-2 candidates to prior ply PV first (EX-201)",
    )
    parser.add_argument(
        "--search-depth2-inner-eval",
        default=None,
        choices=("score", "score_exch", "static_equity", "equity_select", "equity_charge", "counter_search", "counter_search_expected", "counter_search_expected4", "counter_search_racing"),
        help="Depth-2 inner reply/counter selection policy (EX-206/M507/M513)",
    )
    parser.add_argument(
        "--search-depth2-sequential-halving",
        action="store_true",
        help="Depth-2 sequential halving effort allocation (EX-209)",
    )
    parser.add_argument(
        "--search-depth2-peg1-worlds",
        action="store_true",
        help="One-in-bag deterministic world enumeration (EX-210)",
    )
    parser.add_argument(
        "--search-depth2-peg1-preendgame",
        action="store_true",
        help="Staged one-bag minimax pre-endgame continuation (EX-246)",
    )
    parser.add_argument(
        "--search-depth2-peg1-iterative-tt",
        action="store_true",
        help="Budgeted transposition-table iterative PEG continuation (EX-247)",
    )
    parser.add_argument(
        "--search-depth2-peg1-shared-tt",
        action="store_true",
        help="Share bag-aware PEG TT entries across final-draw worlds and finalists (EX-252)",
    )
    parser.add_argument(
        "--search-depth2-peg1-lmr",
        action="store_true",
        help="Budgeted one-bag PEG with chess-derived late-move reductions (EX-248)",
    )
    parser.add_argument(
        "--search-depth2-peg1-aspiration",
        action="store_true",
        help="Budgeted one-bag PEG with score-centered aspiration windows (EX-249)",
    )
    parser.add_argument(
        "--search-depth2-peg1-pvs",
        action="store_true",
        help="Budgeted one-bag PEG with PVS scout searches (EX-250)",
    )
    parser.add_argument(
        "--search-depth2-stop99",
        action="store_true",
        help="Stop99-lite wide-root screen+confirm allocation (EX-214)",
    )
    parser.add_argument(
        "--search-depth2-reply-topk",
        type=int,
        default=None,
        help="Stochastic reply: softmax over top-K static-equity replies (EX-215)",
    )
    parser.add_argument(
        "--search-depth2-reply-tau",
        type=float,
        default=None,
        help="Softmax temperature for --search-depth2-reply-topk (EX-215, default 10.0)",
    )
    parser.add_argument(
        "--search-depth2-reply-score-uniform",
        action="store_true",
        help="Uniform sample over top-K by score, not equity softmax (EX-216)",
    )
    parser.add_argument(
        "--search-consider-exchanges",
        action="store_true",
        help="Take an exchange when its kept-leave beats the chosen play equity",
    )
    parser.add_argument(
        "--search-depth2-pure-trials",
        action="store_true",
        help="Do not mix depth-1 fallback values into depth-2 means (EX-219)",
    )
    args = parser.parse_args(argv)
    os.environ["MITSAKE_SEARCH_PARALLEL_WORKERS"] = str(args.search_workers)
    if args.search_bagless_horizon_workers > 1 and not args.search_bagless_horizon_endgame:
        parser.error("--search-bagless-horizon-workers > 1 requires --search-bagless-horizon-endgame")
    ex_id = args.experiment_id

    if args.seat_swap_pairs and args.games % 2:
        print("--seat-swap-pairs requires an even --games count", file=sys.stderr)
        return 2
    if args.preserve_agent_racks and not args.seat_swap_pairs:
        print("--preserve-agent-racks requires --seat-swap-pairs", file=sys.stderr)
        return 2
    seed_count = args.games // 2 if args.seat_swap_pairs else args.games
    err = validate_panel_seeds(args.base_seed, seed_count)
    if err:
        print(err, file=sys.stderr)
        return 2
    if args.json_out.exists() and not args.overwrite:
        print(f"refusing to overwrite {args.json_out}", file=sys.stderr)
        return 2
    progress_jsonl_out = args.progress_jsonl_out or args.json_out.with_name(
        args.json_out.stem + ".progress.jsonl"
    )
    if progress_jsonl_out.resolve() == args.json_out.resolve():
        print("progress JSONL and panel JSON outputs must be different files", file=sys.stderr)
        return 2
    if progress_jsonl_out.exists() and not args.overwrite:
        print(f"refusing to overwrite {progress_jsonl_out}", file=sys.stderr)
        return 2
    if args.turn_jsonl_out is not None:
        if args.turn_jsonl_out.resolve() == args.json_out.resolve():
            print("turn JSONL and panel JSON outputs must be different files", file=sys.stderr)
            return 2
        if args.turn_jsonl_out.resolve() == progress_jsonl_out.resolve():
            print("turn and progress JSONL outputs must be different files", file=sys.stderr)
            return 2
        if args.turn_jsonl_out.exists() and not args.overwrite:
            print(f"refusing to overwrite {args.turn_jsonl_out}", file=sys.stderr)
            return 2
    if args.include_search_rack_in_turns and args.turn_jsonl_out is None:
        print("--include-search-rack-in-turns requires --turn-jsonl-out", file=sys.stderr)
        return 2
    if args.include_macondo_rack_in_turns and args.turn_jsonl_out is None:
        print("--include-macondo-rack-in-turns requires --turn-jsonl-out", file=sys.stderr)
        return 2
    if args.include_search_public_views_in_turns and args.turn_jsonl_out is None:
        print("--include-search-public-views-in-turns requires --turn-jsonl-out", file=sys.stderr)
        return 2
    if args.search_decision_diagnostics and not (
        args.include_search_public_views_in_turns and args.turn_jsonl_out is not None
    ):
        print("--search-decision-diagnostics requires --include-search-public-views-in-turns and --turn-jsonl-out", file=sys.stderr)
        return 2
    if args.include_search_rack_in_turns and args.include_macondo_rack_in_turns:
        print("select only one acting rack for a turn telemetry stream", file=sys.stderr)
        return 2

    macondo_dir = args.macondo_dir.expanduser().resolve()
    exe = args.macondo_exe.expanduser().resolve() if args.macondo_exe else macondo_shell_executable(macondo_dir)
    if not exe.is_file():
        print(f"missing {exe}", file=sys.stderr)
        return 2
    try:
        opp = get_macondo_opponent(args.macondo_opponent)
        assert_panel_ready(opp)
        opponent_version = (
            args.opponent_version
            or os.environ.get("EX043_OPPONENT_VERSION")
            or ("v0.13.8+NWL23.kwg+cgp-bot" if opp.oracle != SIU_ORACLE else None)
        )
        if not opponent_version:
            raise ValueError("SIU panels require an explicit --opponent-version fingerprint")
        if opp.oracle == SIU_ORACLE and args.search_workers != args.siu_threads:
            raise ValueError("SIU panels require equal Mitsake and Macondo search worker counts")
        lua = None
        cgp_bot_exe = None
        if opp.oracle == CGP_BOT_ORACLE:
            cgp_bot_exe = require_cgp_bot_helper(macondo_dir)
        elif opp.oracle != SIU_ORACLE:
            lua = resolve_lua_script(args.macondo_opponent, macondo_dir)
    except (ValueError, FileNotFoundError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.smoke_compat:
        for seed in (20261701, 20261702, 20261703):
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "validate_macondo_cgp_compat.py"),
                    "--seed",
                    str(seed),
                    "--macondo-dir",
                    str(macondo_dir),
                ],
                cwd=ROOT,
            )
            if proc.returncode != 0:
                print(f"compat gate failed seed={seed}", file=sys.stderr)
                return 1

    lexicon = get_cached_lexicon(args.lexicon)
    from scrabble_engine.klv2_reader import configured_klv2_path, ensure_rust_klv2

    search_nwl23_klv2_loaded = (
        ensure_rust_klv2(lexicon.name)
        if lexicon.name.strip().lower() in {"nwl23", "nwl2023"}
        else None
    )
    if search_nwl23_klv2_loaded is False:
        print("NWL23 champion run requires the official NWL23 KLV2 leave table loaded in native search", file=sys.stderr)
        return 2
    nwl23_klv2_path = configured_klv2_path()
    search_nwl23_klv2_sha256 = (
        hashlib.sha256(nwl23_klv2_path.read_bytes()).hexdigest()
        if search_nwl23_klv2_loaded is True
        else None
    )
    search_native_warmup_ms = (
        _warm_native_search(lexicon) if args.search_warmup_native else None
    )
    if args.search_opponent_rack_model in (
        "observed_play_softmax_gaddag_posterior",
        "observed_play_softmax_adaptive_gaddag_posterior",
    ):
        from scrabble_engine.native_bridge import _ensure_gaddag, _ensure_trie

        _ensure_trie(lexicon)
        _ensure_gaddag(lexicon)
    manifest = build_seed_manifest(
        experiment_id=ex_id,
        base_seed=args.base_seed,
        games=seed_count,
        opponent="macondo",
        opponent_version=opponent_version,
        lexicon_label=lexicon.name,
    )
    if args.seat_swap_pairs:
        manifest["games"] = args.games
        manifest["game_seeds"] = [args.base_seed + i // 2 for i in range(args.games)]
        manifest["seat_swap_pairs"] = True
        manifest["rng_contract"] = (
            "paired seat swap: adjacent games share game seed; game_index 0/1 assigns search to seats 0/1"
        )
        manifest["starting_player"] = "same seeded tile deal; search seat reverses within each pair"
        manifest["preserve_agent_racks"] = bool(args.preserve_agent_racks)
    search_trials = 4 if args.search_trials is None else int(args.search_trials)
    search_candidates = 6 if args.search_candidates is None else int(args.search_candidates)
    search_rollout_depth = 1 if args.search_rollout_depth is None else int(args.search_rollout_depth)
    search_rollout_depth_ms_cap = (
        2500.0 if args.search_rollout_depth_ms_cap is None else float(args.search_rollout_depth_ms_cap)
    )
    search_total_decision_deadline_ms = args.search_total_decision_deadline_ms
    search_cooperative_movegen_deadline = bool(args.search_cooperative_movegen_deadline)
    search_decision_deadline_reserve_ms = float(args.search_decision_deadline_reserve_ms)
    search_exact_endgame_tile_threshold = int(args.search_exact_endgame_tile_threshold)
    search_exact_endgame_anytime_tiles = int(args.search_exact_endgame_anytime_tiles)
    if not 0 <= search_exact_endgame_anytime_tiles <= 14:
        parser.error("--search-exact-endgame-anytime-tiles must be between 0 and 14")
    search_exact_endgame_anytime_win_certificate_ms = int(
        args.search_exact_endgame_anytime_win_certificate_ms
    )
    if not 0 <= search_exact_endgame_anytime_win_certificate_ms <= 10000:
        parser.error(
            "--search-exact-endgame-anytime-win-certificate-ms must be between 0 and 10000"
        )
    if (
        search_exact_endgame_anytime_win_certificate_ms > 0
        and search_exact_endgame_anytime_tiles <= 0
    ):
        parser.error(
            "--search-exact-endgame-anytime-win-certificate-ms requires "
            "--search-exact-endgame-anytime-tiles > 0"
        )
    search_exact_endgame_keep_completed_action = bool(args.search_exact_endgame_keep_completed_action)
    search_exact_endgame_root_order = int(args.search_exact_endgame_root_order)
    search_opponent_rack_model = str(args.search_opponent_rack_model)
    search_reply_eval = "max_score" if args.search_reply_eval is None else args.search_reply_eval
    search_rollout_utility = "legacy" if args.search_rollout_utility is None else args.search_rollout_utility
    if search_rollout_utility == "legacy_minus_opponent_leave":
        if (
            args.search_rollout_depth not in (None, 1)
            or args.search_reply_eval not in (None, "max_score")
            or args.search_immediate_rackout_override
        ):
            parser.error(
                "legacy_minus_opponent_leave requires depth-1 max_score without "
                "immediate rackout override"
            )
        from scrabble_engine.m1451_opponent_leave import install_fast_opponent_leave

        install_fast_opponent_leave()
    search_reject_score_sacrifice_override = not bool(args.search_allow_score_sacrifice)
    search_endgame_aware_eval = bool(args.search_endgame_aware_eval)
    search_pre_endgame_aware_eval = bool(args.search_pre_endgame_aware_eval)
    search_terminal_rollout_eval = bool(args.search_terminal_rollout_eval)
    search_terminal_rollout_max_bag = int(args.search_terminal_rollout_max_bag)
    search_terminal_rollout_worlds = int(args.search_terminal_rollout_worlds)
    search_terminal_rollout_deadline_ms = float(args.search_terminal_rollout_deadline_ms)
    search_terminal_rollout_guard = bool(args.search_terminal_rollout_guard)
    search_terminal_rollout_bagless_min_tiles = int(args.search_terminal_rollout_bagless_min_tiles)
    search_terminal_rollout_bagless_max_tiles = int(args.search_terminal_rollout_bagless_max_tiles)
    search_terminal_rollout_bagless_candidates = int(args.search_terminal_rollout_bagless_candidates)
    search_terminal_rollout_bagless_opponent_replies = int(
        args.search_terminal_rollout_bagless_opponent_replies
    )
    search_terminal_rollout_bagless_opponent_reply_aggregate = str(
        args.search_terminal_rollout_bagless_opponent_reply_aggregate
    )
    search_bagless_wdl_certification = bool(args.search_bagless_wdl_certification)
    search_bagless_wdl_certification_min_tiles = int(
        args.search_bagless_wdl_certification_min_tiles
    )
    search_bagless_wdl_certification_max_tiles = int(
        args.search_bagless_wdl_certification_max_tiles
    )
    search_bagless_wdl_certification_margin_limit = int(
        args.search_bagless_wdl_certification_margin_limit
    )
    search_bagless_wdl_certification_candidate_budget_ms = float(
        args.search_bagless_wdl_certification_candidate_budget_ms
    )
    search_exact_small_bag_enumeration_max = int(
        args.search_exact_small_bag_enumeration_max
    )
    search_early_rack_board_trajectory_residual = bool(
        args.search_early_rack_board_trajectory_residual
    )
    search_early_rack_board_min_bag = int(args.search_early_rack_board_min_bag)
    search_early_rack_board_worlds = int(args.search_early_rack_board_worlds)
    search_early_rack_board_same_rack_correction = bool(
        args.search_early_rack_board_same_rack_correction
    )
    search_early_rack_board_correction_shrink = float(
        args.search_early_rack_board_correction_shrink
    )
    search_learned_score_sacrifice_guard = bool(
        args.search_learned_score_sacrifice_guard
    )
    search_reply_counter_exposure = bool(args.search_reply_counter_exposure)
    search_bingo_access_residual = bool(args.search_bingo_access_residual)
    search_mlmc_turn_pair = bool(args.search_mlmc_turn_pair)
    search_g01_same_score_geometry = bool(args.search_g01_same_score_geometry)
    search_a101_paired_advantage = bool(args.search_a101_paired_advantage)
    search_a102_direct_match_equity = bool(args.search_a102_direct_match_equity)
    search_a104_td_afterstate = bool(args.search_a104_td_afterstate)
    search_a105_sparse_pairs = bool(args.search_a105_sparse_pairs)
    search_a106_future_points = bool(args.search_a106_future_points)
    search_a107_policy_distill = bool(args.search_a107_policy_distill)
    search_a133_edge_migration = bool(args.search_a133_edge_migration)
    search_a141_bingo_cost = bool(args.search_a141_bingo_cost)
    search_value104_option_value = bool(args.search_value104_option_value)
    search_recovery111_price = bool(args.search_recovery111_price)
    search_value109_event_hazards = bool(args.search_value109_event_hazards)
    search_recovery112_dupclear = bool(args.search_recovery112_dupclear)
    if (
        not 0 <= search_bagless_wdl_certification_min_tiles
        <= search_bagless_wdl_certification_max_tiles <= 14
    ):
        parser.error("--search-bagless-wdl-certification tile range invalid")
    if search_bagless_wdl_certification_margin_limit < 0:
        parser.error("--search-bagless-wdl-certification-margin-limit must be nonnegative")
    if search_bagless_wdl_certification_candidate_budget_ms <= 0:
        parser.error("--search-bagless-wdl-certification-candidate-budget-ms must be positive")
    if not 0 <= search_exact_small_bag_enumeration_max <= 6:
        parser.error("--search-exact-small-bag-enumeration-max must be in 0..6")
    if not 0 <= search_early_rack_board_min_bag <= 100:
        parser.error("--search-early-rack-board-min-bag must be in 0..100")
    if not 1 <= search_early_rack_board_worlds <= 16:
        parser.error("--search-early-rack-board-worlds must be in 1..16")
    if not 0.0 <= search_early_rack_board_correction_shrink <= 1.0:
        parser.error("--search-early-rack-board-correction-shrink must be in 0..1")
    if not 0 <= search_terminal_rollout_bagless_min_tiles <= search_terminal_rollout_bagless_max_tiles <= 14:
        parser.error("--search-terminal-rollout-bagless tile range must satisfy 0 <= min <= max <= 14")
    if not 1 <= search_terminal_rollout_bagless_candidates <= 64:
        parser.error("--search-terminal-rollout-bagless-candidates must be between 1 and 64")
    if not 1 <= search_terminal_rollout_bagless_opponent_replies <= 5:
        parser.error("--search-terminal-rollout-bagless-opponent-replies must be between 1 and 5")
    if not 0 <= search_terminal_rollout_max_bag <= 14:
        parser.error("--search-terminal-rollout-max-bag must be between 0 and 14")
    if search_terminal_rollout_worlds < 1:
        parser.error("--search-terminal-rollout-worlds must be positive")
    if search_terminal_rollout_deadline_ms <= 0.0:
        parser.error("--search-terminal-rollout-deadline-ms must be positive")
    search_skip_sole_feasible_guard = bool(args.search_skip_sole_feasible_guard)
    search_candidate_pool = "equity" if args.search_candidate_pool is None else args.search_candidate_pool
    if args.search_recompute_equity_for_rank_comparisons and search_candidate_pool != "equity_score_union":
        parser.error("--search-recompute-equity-for-rank-comparisons requires --search-candidate-pool equity_score_union")
    if search_terminal_rollout_eval and search_candidate_pool != "equity":
        parser.error("--search-terminal-rollout-eval requires --search-candidate-pool equity")
    search_equity_lead_floor = args.search_equity_lead_floor
    search_depth2_equity_gap_max = args.search_depth2_equity_gap_max
    search_match_margin_weight = args.search_match_margin_weight
    search_depth2_trial_rebalance_top_k = (
        0 if args.search_depth2_trial_rebalance_top_k is None else int(args.search_depth2_trial_rebalance_top_k)
    )
    search_leave_weighted_rack_sample = (
        0.0
        if args.search_leave_weighted_rack_sample is None
        else float(args.search_leave_weighted_rack_sample)
    )
    search_depth2_pv_candidate_first = bool(args.search_depth2_pv_candidate_first)
    search_depth2_inner_eval = (
        "score" if args.search_depth2_inner_eval is None else args.search_depth2_inner_eval
    )
    search_depth2_sequential_halving = bool(args.search_depth2_sequential_halving)
    search_depth2_peg1_worlds = bool(args.search_depth2_peg1_worlds)
    search_depth2_peg1_preendgame = bool(args.search_depth2_peg1_preendgame)
    search_depth2_peg1_iterative_tt = bool(args.search_depth2_peg1_iterative_tt)
    search_depth2_peg1_shared_tt = bool(args.search_depth2_peg1_shared_tt)
    search_depth2_peg1_lmr = bool(args.search_depth2_peg1_lmr)
    search_depth2_peg1_aspiration = bool(args.search_depth2_peg1_aspiration)
    search_depth2_peg1_pvs = bool(args.search_depth2_peg1_pvs)
    search_depth2_stop99 = bool(args.search_depth2_stop99)
    search_depth2_reply_topk = 0 if args.search_depth2_reply_topk is None else int(args.search_depth2_reply_topk)
    search_depth2_reply_tau = (
        10.0 if args.search_depth2_reply_tau is None else float(args.search_depth2_reply_tau)
    )
    search_depth2_reply_score_uniform = bool(args.search_depth2_reply_score_uniform)
    search_consider_exchanges = bool(args.search_consider_exchanges)
    search_depth2_pure_trials = bool(args.search_depth2_pure_trials)
    search_depth2_objective = str(args.search_depth2_objective)
    search_depth2_transition = str(args.search_depth2_transition)
    search_depth2_rack_sampling = str(args.search_depth2_rack_sampling)
    search_clock_policy = str(args.search_clock_policy)
    search_depth2_allocator = str(args.search_depth2_allocator)
    search_bingo_quiescence_extension = bool(args.search_bingo_quiescence_extension)
    search_bingo_threat_extension = bool(args.search_bingo_threat_extension)
    search_lead_flip_extension = bool(args.search_lead_flip_extension)
    search_incremental_cross_masks = bool(args.search_incremental_cross_masks)
    search_depth2_rave_rack_leave = bool(args.search_depth2_rave_rack_leave)
    search_parallel_rollouts = bool(args.search_parallel_rollouts)
    search_adaptive_late_game_depth = bool(args.search_adaptive_late_game_depth)
    search_adaptive_late_game_depth_plies = int(args.search_adaptive_late_game_depth_plies)
    search_bagless_horizon_endgame = bool(args.search_bagless_horizon_endgame)
    search_bagless_horizon_workers = int(args.search_bagless_horizon_workers)
    search_parallel_root_policy = str(args.search_parallel_root_policy)
    search_parallel_root_movegen = bool(args.search_parallel_root_movegen)
    search_rack_point_control_variate = bool(args.search_rack_point_control_variate)
    search_antithetic_rack_pairs = bool(args.search_antithetic_rack_pairs)
    search_complete_game_rollouts = bool(args.search_complete_game_rollouts)
    search_depth2_mccfr_rack_response = bool(args.search_depth2_mccfr_rack_response)
    search_depth2_ismcts_rack_response = bool(args.search_depth2_ismcts_rack_response)
    search_depth2_movegen_context_cache = bool(args.search_depth2_movegen_context_cache)
    search_depth2_symmetric_root_support = bool(args.search_depth2_symmetric_root_support)
    search_gumbel_root_policy_improvement = bool(args.search_gumbel_root_policy_improvement)
    search_pair_trial_samples = bool(args.search_pair_trial_samples)
    search_native_partial_opponent_rack = bool(args.search_native_partial_opponent_rack)
    search_depth2_parallel_inner_movegen = bool(args.search_depth2_parallel_inner_movegen)
    if search_native_partial_opponent_rack and not search_pair_trial_samples:
        parser.error(
            "--search-native-partial-opponent-rack requires --search-pair-trial-samples"
        )
    started = time.perf_counter()
    games: list[dict] = []
    turn_handle = None
    if args.turn_jsonl_out is not None:
        args.turn_jsonl_out.parent.mkdir(parents=True, exist_ok=True)
        turn_handle = args.turn_jsonl_out.open("w", encoding="utf-8")
    progress_jsonl_out.parent.mkdir(parents=True, exist_ok=True)
    progress_handle = progress_jsonl_out.open("w", encoding="utf-8")
    _write_progress(progress_handle, {
        "record_type": "panel_start",
        "experiment_id": ex_id,
        "opponent_id": opp.opponent_id,
        "opponent_version": opponent_version,
        "base_seed": args.base_seed,
        "games": args.games,
        "started_unix_ns": time.time_ns(),
    })
    game_seeds = (
        [args.base_seed + index // 2 for index in range(args.games)]
        if args.seat_swap_pairs
        else panel_game_seeds(args.base_seed, args.games)
    )
    _write_progress(progress_handle, {
        "record_type": "panel_seed_schedule",
        "experiment_id": ex_id,
        "game_seeds": game_seeds,
    })
    for index, game_seed in enumerate(game_seeds):
        turn_observer = None
        if turn_handle is not None:
            def turn_observer(event: dict) -> None:
                row = {
                    "schema_version": 1,
                    "experiment_id": ex_id,
                    **event,
                }
                turn_handle.write(json.dumps(row, separators=(",", ":")) + "\n")
                turn_handle.flush()

        _write_progress(progress_handle, {
            "record_type": "game_start",
            "experiment_id": ex_id,
            "game_index": index,
            "seed": game_seed,
            "started_unix_ns": time.time_ns(),
        })
        try:
            row = play_search_vs_macondo(
            lexicon,
            game_seed,
            game_index=index,
            macondo_exe=exe,
            macondo_cwd=macondo_dir,
            lua_script=lua,
            opponent_id=opp.opponent_id,
            opponent_spec=opp,
            cgp_bot_exe=cgp_bot_exe,
            siu_data_path=args.siu_data_path,
            siu_model=args.siu_model,
            siu_onnx_runtime_lib=args.siu_onnx_runtime_lib,
            siu_threads=args.siu_threads,
            siu_onnx_threads=args.siu_onnx_threads,
            siu_movetime_ms=args.siu_movetime_ms,
            search_trials=search_trials,
            search_candidates=search_candidates,
            search_rollout_depth=search_rollout_depth,
            search_rollout_depth_ms_cap=search_rollout_depth_ms_cap,
            total_decision_deadline_ms=search_total_decision_deadline_ms,
            search_cooperative_movegen_deadline=search_cooperative_movegen_deadline,
            search_decision_deadline_reserve_ms=search_decision_deadline_reserve_ms,
            search_exact_endgame_tile_threshold=search_exact_endgame_tile_threshold,
            search_exact_endgame_anytime_tiles=search_exact_endgame_anytime_tiles,
            search_exact_endgame_anytime_win_certificate_ms=search_exact_endgame_anytime_win_certificate_ms,
            search_exact_endgame_keep_completed_action=search_exact_endgame_keep_completed_action,
            search_exact_endgame_root_order=search_exact_endgame_root_order,
            search_opponent_rack_model=search_opponent_rack_model,
            search_reply_eval=search_reply_eval,
            search_rollout_utility=search_rollout_utility,
            search_reject_score_sacrifice_override=search_reject_score_sacrifice_override,
            search_endgame_aware_eval=search_endgame_aware_eval,
            search_pre_endgame_aware_eval=search_pre_endgame_aware_eval,
                search_skip_sole_feasible_guard=search_skip_sole_feasible_guard,
            search_candidate_pool=search_candidate_pool,
            search_equity_lead_floor=search_equity_lead_floor,
            search_depth2_equity_gap_max=search_depth2_equity_gap_max,
            search_match_margin_weight=search_match_margin_weight,
            search_depth2_trial_rebalance_top_k=search_depth2_trial_rebalance_top_k,
            search_leave_weighted_rack_sample=search_leave_weighted_rack_sample,
            search_depth2_pv_candidate_first=search_depth2_pv_candidate_first,
            search_depth2_inner_eval=search_depth2_inner_eval,
            search_depth2_sequential_halving=search_depth2_sequential_halving,
            search_depth2_peg1_worlds=search_depth2_peg1_worlds,
            search_depth2_peg1_preendgame=search_depth2_peg1_preendgame,
            search_depth2_peg1_iterative_tt=search_depth2_peg1_iterative_tt,
            search_depth2_peg1_shared_tt=search_depth2_peg1_shared_tt,
            search_depth2_peg1_lmr=search_depth2_peg1_lmr,
            search_depth2_peg1_aspiration=search_depth2_peg1_aspiration,
            search_depth2_peg1_pvs=search_depth2_peg1_pvs,
            search_depth2_stop99=search_depth2_stop99,
            search_depth2_reply_topk=search_depth2_reply_topk,
            search_depth2_reply_tau=search_depth2_reply_tau,
            search_depth2_reply_score_uniform=search_depth2_reply_score_uniform,
            search_pair_trial_samples=search_pair_trial_samples,
            search_native_partial_opponent_rack=search_native_partial_opponent_rack,
            search_depth2_parallel_inner_movegen=search_depth2_parallel_inner_movegen,
            search_consider_exchanges=search_consider_exchanges,
            search_depth2_pure_trials=search_depth2_pure_trials,
            search_depth2_objective=search_depth2_objective,
            search_depth2_transition=search_depth2_transition,
            search_depth2_rack_sampling=search_depth2_rack_sampling,
            search_clock_policy=search_clock_policy,
            search_depth2_allocator=search_depth2_allocator,
            search_bingo_quiescence_extension=search_bingo_quiescence_extension,
            search_bingo_threat_extension=search_bingo_threat_extension,
            search_lead_flip_extension=search_lead_flip_extension,
            search_incremental_cross_masks=search_incremental_cross_masks,
            search_depth2_rave_rack_leave=search_depth2_rave_rack_leave,
            search_parallel_rollouts=search_parallel_rollouts,
            search_adaptive_late_game_depth=search_adaptive_late_game_depth,
            search_adaptive_late_game_depth_plies=search_adaptive_late_game_depth_plies,
            search_bagless_horizon_endgame=search_bagless_horizon_endgame,
            search_bagless_horizon_workers=search_bagless_horizon_workers,
            search_parallel_root_policy=search_parallel_root_policy,
            search_parallel_root_movegen=search_parallel_root_movegen,
            search_rack_point_control_variate=search_rack_point_control_variate,
            search_antithetic_rack_pairs=search_antithetic_rack_pairs,
            search_complete_game_rollouts=search_complete_game_rollouts,
            search_depth2_mccfr_rack_response=search_depth2_mccfr_rack_response,
            search_depth2_ismcts_rack_response=search_depth2_ismcts_rack_response,
            search_depth2_movegen_context_cache=search_depth2_movegen_context_cache,
            search_depth2_symmetric_root_support=search_depth2_symmetric_root_support,
            search_gumbel_root_policy_improvement=search_gumbel_root_policy_improvement,
            search_cached_equity_rank_keys=not args.search_recompute_equity_for_rank_comparisons,
            search_decision_diagnostics=args.search_decision_diagnostics,
            search_immediate_rackout_override=args.search_immediate_rackout_override,
            search_terminal_rollout_eval=search_terminal_rollout_eval,
            search_terminal_rollout_max_bag=search_terminal_rollout_max_bag,
            search_terminal_rollout_worlds=search_terminal_rollout_worlds,
            search_terminal_rollout_deadline_ms=search_terminal_rollout_deadline_ms,
            search_terminal_rollout_guard=search_terminal_rollout_guard,
            search_terminal_rollout_bagless_min_tiles=search_terminal_rollout_bagless_min_tiles,
            search_terminal_rollout_bagless_max_tiles=search_terminal_rollout_bagless_max_tiles,
            search_terminal_rollout_bagless_candidates=search_terminal_rollout_bagless_candidates,
            search_terminal_rollout_bagless_opponent_replies=search_terminal_rollout_bagless_opponent_replies,
            search_terminal_rollout_bagless_opponent_reply_aggregate=search_terminal_rollout_bagless_opponent_reply_aggregate,
            search_bagless_wdl_certification=search_bagless_wdl_certification,
            search_bagless_wdl_certification_min_tiles=search_bagless_wdl_certification_min_tiles,
            search_bagless_wdl_certification_max_tiles=search_bagless_wdl_certification_max_tiles,
            search_bagless_wdl_certification_margin_limit=search_bagless_wdl_certification_margin_limit,
            search_bagless_wdl_certification_candidate_budget_ms=search_bagless_wdl_certification_candidate_budget_ms,
            search_exact_small_bag_enumeration_max=search_exact_small_bag_enumeration_max,
            search_early_rack_board_trajectory_residual=search_early_rack_board_trajectory_residual,
            search_early_rack_board_min_bag=search_early_rack_board_min_bag,
            search_early_rack_board_worlds=search_early_rack_board_worlds,
            search_early_rack_board_same_rack_correction=search_early_rack_board_same_rack_correction,
            search_early_rack_board_correction_shrink=search_early_rack_board_correction_shrink,
            search_learned_score_sacrifice_guard=search_learned_score_sacrifice_guard,
            search_reply_counter_exposure=search_reply_counter_exposure,
            search_bingo_access_residual=search_bingo_access_residual,
            search_mlmc_turn_pair=search_mlmc_turn_pair,
            search_g01_same_score_geometry=search_g01_same_score_geometry,
            search_a101_paired_advantage=search_a101_paired_advantage,
            search_a102_direct_match_equity=search_a102_direct_match_equity,
            search_a104_td_afterstate=search_a104_td_afterstate,
            search_a105_sparse_pairs=search_a105_sparse_pairs,
            search_a106_future_points=search_a106_future_points,
            search_a107_policy_distill=search_a107_policy_distill,
            search_a133_edge_migration=search_a133_edge_migration,
            search_a141_bingo_cost=search_a141_bingo_cost,
            search_value104_option_value=search_value104_option_value,
            search_recovery111_price=search_recovery111_price,
            search_value109_event_hazards=search_value109_event_hazards,
            search_recovery112_dupclear=search_recovery112_dupclear,
            turn_observer=turn_observer,
            turn_observer_capture_search_rack=args.include_search_rack_in_turns,
            turn_observer_capture_macondo_rack=args.include_macondo_rack_in_turns,
            turn_observer_capture_search_public_view=(
                args.turn_jsonl_out is not None
                or args.include_search_public_views_in_turns
            ),
            collect_decision_wall=(args.turn_jsonl_out is not None or opp.oracle == SIU_ORACLE),
            collect_macondo_bestplay_wall=bool(
                args.turn_jsonl_out is not None and opp.oracle == CGP_BOT_ORACLE
            ),
                preserve_agent_racks_across_seat_swap=args.preserve_agent_racks,
            )
        except BaseException as exc:
            _write_progress(progress_handle, {
                "record_type": "game_error",
                "experiment_id": ex_id,
                "game_index": index,
                "seed": game_seed,
                "error_type": type(exc).__name__,
                "error": str(exc),
                "failed_unix_ns": time.time_ns(),
            })
            raise
        games.append(row)
        _write_progress(progress_handle, {
            "record_type": "game_complete",
            "experiment_id": ex_id,
            "game_index": index,
            "seed": game_seed,
            "row": row,
            "completed_unix_ns": time.time_ns(),
        })
        print(
            f"game {index + 1}/{args.games} seed={game_seed} spread={row['spread_search']} wall={row['wall_seconds']:.1f}s"
        )

    if turn_handle is not None:
        turn_handle.close()
    progress_handle.close()

    wall = time.perf_counter() - started
    report = merge_external_scores(
        manifest,
        games,
        git_revision=_git_revision(),
        wall_seconds=wall,
        search_trials=search_trials,
        search_candidates=search_candidates,
        search_rollout_depth=search_rollout_depth,
        search_rollout_depth_ms_cap=search_rollout_depth_ms_cap,
        search_exact_endgame_tile_threshold=search_exact_endgame_tile_threshold,
        search_opponent_rack_model=search_opponent_rack_model,
        search_reply_eval=search_reply_eval,
        search_rollout_utility=search_rollout_utility,
        search_candidate_pool=search_candidate_pool,
        search_equity_lead_floor=search_equity_lead_floor,
        search_depth2_equity_gap_max=search_depth2_equity_gap_max,
        search_match_margin_weight=search_match_margin_weight,
        search_depth2_trial_rebalance_top_k=search_depth2_trial_rebalance_top_k,
        search_leave_weighted_rack_sample=search_leave_weighted_rack_sample,
        search_depth2_pv_candidate_first=search_depth2_pv_candidate_first,
        search_depth2_inner_eval=search_depth2_inner_eval,
        search_depth2_sequential_halving=search_depth2_sequential_halving,
        search_depth2_peg1_worlds=search_depth2_peg1_worlds,
        search_depth2_peg1_preendgame=search_depth2_peg1_preendgame,
        search_depth2_peg1_iterative_tt=search_depth2_peg1_iterative_tt,
        search_depth2_peg1_shared_tt=search_depth2_peg1_shared_tt,
        search_depth2_peg1_lmr=search_depth2_peg1_lmr,
        search_depth2_peg1_aspiration=search_depth2_peg1_aspiration,
        search_depth2_peg1_pvs=search_depth2_peg1_pvs,
        search_depth2_stop99=search_depth2_stop99,
        search_depth2_reply_topk=search_depth2_reply_topk,
        search_depth2_reply_tau=search_depth2_reply_tau,
        search_depth2_reply_score_uniform=search_depth2_reply_score_uniform,
        search_pair_trial_samples=search_pair_trial_samples,
        search_native_partial_opponent_rack=search_native_partial_opponent_rack,
        search_depth2_parallel_inner_movegen=search_depth2_parallel_inner_movegen,
        search_consider_exchanges=search_consider_exchanges,
        search_depth2_pure_trials=search_depth2_pure_trials,
    )
    report["search_native_partial_opponent_rack"] = search_native_partial_opponent_rack
    report["search_depth2_parallel_inner_movegen"] = search_depth2_parallel_inner_movegen
    report["search_depth2_objective"] = search_depth2_objective
    report["search_depth2_transition"] = search_depth2_transition
    report["search_depth2_rack_sampling"] = search_depth2_rack_sampling
    report["search_clock_policy"] = search_clock_policy
    report["search_depth2_allocator"] = search_depth2_allocator
    report["search_total_decision_deadline_ms"] = search_total_decision_deadline_ms
    report["search_reject_score_sacrifice_override"] = search_reject_score_sacrifice_override
    report["search_endgame_aware_eval"] = search_endgame_aware_eval
    report["search_immediate_rackout_override"] = bool(args.search_immediate_rackout_override)
    report["search_terminal_rollout_eval"] = search_terminal_rollout_eval
    report["search_terminal_rollout_max_bag"] = search_terminal_rollout_max_bag
    report["search_terminal_rollout_worlds"] = search_terminal_rollout_worlds
    report["search_terminal_rollout_deadline_ms"] = search_terminal_rollout_deadline_ms
    report["search_terminal_rollout_guard"] = search_terminal_rollout_guard
    report["search_terminal_rollout_bagless_min_tiles"] = search_terminal_rollout_bagless_min_tiles
    report["search_terminal_rollout_bagless_max_tiles"] = search_terminal_rollout_bagless_max_tiles
    report["search_terminal_rollout_bagless_candidates"] = search_terminal_rollout_bagless_candidates
    report["search_terminal_rollout_bagless_opponent_replies"] = search_terminal_rollout_bagless_opponent_replies
    report["search_terminal_rollout_bagless_opponent_reply_aggregate"] = search_terminal_rollout_bagless_opponent_reply_aggregate
    report["search_bagless_wdl_certification"] = search_bagless_wdl_certification
    report["search_bagless_wdl_certification_min_tiles"] = search_bagless_wdl_certification_min_tiles
    report["search_bagless_wdl_certification_max_tiles"] = search_bagless_wdl_certification_max_tiles
    report["search_bagless_wdl_certification_margin_limit"] = search_bagless_wdl_certification_margin_limit
    report["search_bagless_wdl_certification_candidate_budget_ms"] = search_bagless_wdl_certification_candidate_budget_ms
    report["search_exact_small_bag_enumeration_max"] = search_exact_small_bag_enumeration_max
    report["search_early_rack_board_trajectory_residual"] = search_early_rack_board_trajectory_residual
    report["search_early_rack_board_min_bag"] = search_early_rack_board_min_bag
    report["search_early_rack_board_worlds"] = search_early_rack_board_worlds
    report["search_early_rack_board_same_rack_correction"] = search_early_rack_board_same_rack_correction
    report["search_early_rack_board_correction_shrink"] = search_early_rack_board_correction_shrink
    report["search_learned_score_sacrifice_guard"] = search_learned_score_sacrifice_guard
    report["search_reply_counter_exposure"] = search_reply_counter_exposure
    report["search_bingo_access_residual"] = search_bingo_access_residual
    report["search_mlmc_turn_pair"] = search_mlmc_turn_pair
    report["search_g01_same_score_geometry"] = search_g01_same_score_geometry
    report["search_a101_paired_advantage"] = search_a101_paired_advantage
    report["search_a102_direct_match_equity"] = search_a102_direct_match_equity
    report["search_a104_td_afterstate"] = search_a104_td_afterstate
    report["search_a105_sparse_pairs"] = search_a105_sparse_pairs
    report["search_a106_future_points"] = search_a106_future_points
    report["search_a107_policy_distill"] = search_a107_policy_distill
    report["search_a133_edge_migration"] = search_a133_edge_migration
    report["search_a141_bingo_cost"] = search_a141_bingo_cost
    report["search_value104_option_value"] = search_value104_option_value
    report["search_recovery111_price"] = search_recovery111_price
    report["search_value109_event_hazards"] = search_value109_event_hazards
    report["search_recovery112_dupclear"] = search_recovery112_dupclear
    report["search_pre_endgame_aware_eval"] = search_pre_endgame_aware_eval
    report["search_skip_sole_feasible_guard"] = search_skip_sole_feasible_guard
    # Historical alias retained so M1322's blind audit contract remains readable.
    report["search_skip_sole_feasible_guarded_rollout"] = search_skip_sole_feasible_guard
    report["search_cached_equity_rank_keys"] = not args.search_recompute_equity_for_rank_comparisons
    report["search_native_warmup_ms"] = search_native_warmup_ms
    report["search_nwl23_klv2_loaded"] = search_nwl23_klv2_loaded
    report["search_nwl23_klv2_sha256"] = search_nwl23_klv2_sha256
    report["search_exact_endgame_anytime_tiles"] = search_exact_endgame_anytime_tiles
    report["search_exact_endgame_anytime_win_certificate_ms"] = (
        search_exact_endgame_anytime_win_certificate_ms
    )
    report["search_exact_endgame_keep_completed_action"] = search_exact_endgame_keep_completed_action
    report["search_exact_endgame_root_order"] = search_exact_endgame_root_order
    report["search_cooperative_movegen_deadline"] = search_cooperative_movegen_deadline
    report["search_decision_deadline_reserve_ms"] = search_decision_deadline_reserve_ms
    report["search_bingo_quiescence_extension"] = search_bingo_quiescence_extension
    report["search_bingo_threat_extension"] = search_bingo_threat_extension
    report["search_lead_flip_extension"] = search_lead_flip_extension
    report["search_incremental_cross_masks"] = search_incremental_cross_masks
    report["search_depth2_rave_rack_leave"] = search_depth2_rave_rack_leave
    report["search_parallel_rollouts"] = search_parallel_rollouts
    report["search_adaptive_late_game_depth"] = search_adaptive_late_game_depth
    report["search_adaptive_late_game_depth_plies"] = search_adaptive_late_game_depth_plies
    report["search_bagless_horizon_endgame"] = search_bagless_horizon_endgame
    report["search_bagless_horizon_workers"] = search_bagless_horizon_workers
    report["search_parallel_root_policy"] = search_parallel_root_policy
    report["search_parallel_root_movegen"] = search_parallel_root_movegen
    report["search_rack_point_control_variate"] = search_rack_point_control_variate
    report["search_antithetic_rack_pairs"] = search_antithetic_rack_pairs
    report["search_complete_game_rollouts"] = search_complete_game_rollouts
    report["search_depth2_mccfr_rack_response"] = search_depth2_mccfr_rack_response
    report["search_depth2_ismcts_rack_response"] = search_depth2_ismcts_rack_response
    report["search_depth2_movegen_context_cache"] = search_depth2_movegen_context_cache
    report["search_depth2_symmetric_root_support"] = search_depth2_symmetric_root_support
    report["search_gumbel_root_policy_improvement"] = search_gumbel_root_policy_improvement
    report["search_depth2_peg1_preendgame"] = search_depth2_peg1_preendgame
    report["search_depth2_peg1_iterative_tt"] = search_depth2_peg1_iterative_tt
    report["search_depth2_peg1_shared_tt"] = search_depth2_peg1_shared_tt
    report["search_depth2_peg1_lmr"] = search_depth2_peg1_lmr
    report["search_depth2_peg1_aspiration"] = search_depth2_peg1_aspiration
    report["search_depth2_peg1_pvs"] = search_depth2_peg1_pvs
    report["experiment_id"] = ex_id
    report["progress_jsonl"] = str(progress_jsonl_out)
    report["opponent_bot"] = opp.opponent_id
    report["macondo_bot_code"] = opp.bot_code
    report["macondo_oracle"] = opp.oracle
    report["search_workers"] = args.search_workers
    report["siu_threads"] = args.siu_threads if opp.oracle == SIU_ORACLE else None
    report["siu_onnx_threads"] = args.siu_onnx_threads if opp.oracle == SIU_ORACLE else None
    report["siu_model"] = args.siu_model if opp.oracle == SIU_ORACLE else None
    report["siu_movetime_ms"] = args.siu_movetime_ms if opp.oracle == SIU_ORACLE else None
    report["siu_hard_wall_deadline_ms"] = (
        args.search_total_decision_deadline_ms
        if opp.oracle == SIU_ORACLE
        else None
    )
    report["siu_external_stop_reserve_ms"] = (
        DEFAULT_EXTERNAL_STOP_RESERVE_MS if opp.oracle == SIU_ORACLE else None
    )
    report["siu_external_stop_grace_ms"] = (
        DEFAULT_EXTERNAL_STOP_GRACE_MS if opp.oracle == SIU_ORACLE else None
    )
    report["protocol"] = "macondo ToCGP(formatForBot); docs/plan/bench-external-protocol.md"
    if args.seat_swap_pairs:
        report["seat_swap_pairs"] = True
        report["preserve_agent_racks"] = bool(args.preserve_agent_racks)
    if args.turn_jsonl_out is not None:
        report["turn_telemetry_jsonl"] = str(args.turn_jsonl_out)
        report["turn_telemetry_includes_search_rack"] = bool(args.include_search_rack_in_turns)
        report["turn_telemetry_includes_macondo_rack"] = bool(args.include_macondo_rack_in_turns)
        report["turn_telemetry_includes_search_public_views"] = bool(
            args.turn_jsonl_out is not None or args.include_search_public_views_in_turns
        )
        report["turn_telemetry_clock_contract"] = {
            "charged_actor_decision_wall": "decision_elapsed_ms around agent.choose for both actors",
            "search_internal": "SearchStats full_decision_wall_ms, native_search_call_ms, rollout_elapsed_ms when emitted",
            "macondo_internal": "CGP helper BestPlay elapsed only when METRICS_JSON is emitted; Macondo charged wall includes subprocess/protocol overhead",
            "siu_external_stop": "SIU stop is sent before the actor-wall deadline by the configured parsing reserve; stop response remains inside the decision clock",
            "timeout_provenance": "decision_error JSONL event is flushed before panel abort",
        }
        report["search_decision_diagnostics"] = bool(args.search_decision_diagnostics)
    diag = aggregate_search_diagnostics(games)
    if diag:
        report["search_diagnostics"] = diag
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    summary = {k: v for k, v in report.items() if k != "games_detail"}
    print(json.dumps(summary, indent=2))
    return 0


def _git_revision() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=ROOT,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except OSError:
        return None
    return None


if __name__ == "__main__":
    raise SystemExit(main())
