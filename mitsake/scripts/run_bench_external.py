"""EX-042 OSS benchmark harness: seeds, match_eval-shaped JSON, external score merge.

Does not import Quackle/Macondo source. Optional ``--macondo-exe`` runs an external
binary when installed; otherwise emit a seed manifest and merge ``--external-scores``.
See docs/plan/bench-external-protocol.md.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scrabble_engine.benchmark import empty_summary, summarize
from scrabble_engine.benchmark_seeds import panel_game_seeds, validate_panel_seeds
from scrabble_engine.search_diagnostics import aggregate_search_diagnostics

_SEARCH_DIAG_KEYS = (
    "search_decisions",
    "bagless_wdl_certification_decisions",
    "bagless_wdl_certification_attempts",
    "bagless_wdl_certification_completions",
    "bagless_wdl_certification_changed",
    "bagless_wdl_certification_elapsed_ms",
    "exact_small_bag_decisions",
    "exact_small_bag_worlds",
    "exact_small_bag_candidates",
    "exact_small_bag_score_guard_overrides",
    "exact_small_bag_selected_not_equity_top",
    "exact_small_bag_elapsed_ms",
    "early_rack_board_trajectory_decisions",
    "early_rack_board_trajectory_aborted",
    "early_rack_board_trajectory_worlds",
    "early_rack_board_trajectory_candidates",
    "early_rack_board_trajectory_score_guard_overrides",
    "early_rack_board_trajectory_selected_not_equity_top",
    "early_rack_board_trajectory_elapsed_ms",
    "early_same_rack_correction_eligible",
    "early_same_rack_correction_active",
    "early_same_rack_correction_aborted",
    "early_same_rack_correction_worlds",
    "early_same_rack_correction_candidates",
    "early_same_rack_correction_score_guard_overrides",
    "early_same_rack_correction_changed_vs_base",
    "early_same_rack_correction_selected_not_equity_top",
    "early_same_rack_correction_elapsed_ms",
    "learned_guard_disagreements",
    "learned_guard_overrides",
    "learned_guard_fallbacks",
    "learned_guard_elapsed_ms",
    "counter_exposure_active_decisions",
    "counter_exposure_reply_trials",
    "counter_exposure_reply_switches",
    "counter_exposure_root_comparisons",
    "counter_exposure_root_switches",
    "counter_exposure_counter_racks",
    "counter_exposure_elapsed_ms",
    "counter_exposure_fallbacks",
    "bingo_access_eligible",
    "bingo_access_active",
    "bingo_access_fallbacks",
    "bingo_access_candidates",
    "bingo_access_instances",
    "bingo_access_worlds",
    "bingo_access_draws_per_world",
    "bingo_access_draw_samples",
    "bingo_access_changed_vs_native",
    "bingo_access_selected_not_equity_top",
    "bingo_access_score_guard_overrides",
    "bingo_access_selected_residual_sum",
    "bingo_access_elapsed_ms",
    "realized_bingos",
    "mlmc_eligible",
    "mlmc_active",
    "mlmc_fallbacks",
    "mlmc_candidates",
    "mlmc_instances",
    "mlmc_level1_worlds",
    "mlmc_level2_worlds",
    "mlmc_changed_vs_native",
    "mlmc_selected_not_equity_top",
    "mlmc_score_guard_overrides",
    "mlmc_selected_value_sum",
    "mlmc_level1_ms",
    "mlmc_level2_ms",
    "mlmc_elapsed_ms",
    "g01_eligible",
    "g01_active",
    "g01_fallbacks",
    "g01_other_available",
    "g01_distinct_boards",
    "g01_switched",
    "g01_incumbent_reply_mean_sum",
    "g01_selected_reply_mean_sum",
    "g01_improvement_sum",
    "g01_shrunk_improvement_sum",
    "g01_rack_draws",
    "g01_elapsed_ms",
    "g01_opening_eligible",
    "g01_opening_switched",
    "g01_subsequent_eligible",
    "g01_subsequent_switched",
    "a101_eligible",
    "a101_active",
    "a101_fallbacks",
    "a101_candidates",
    "a101_changed_vs_native",
    "a101_selected_not_equity_top",
    "a101_score_guard_overrides",
    "a101_selected_model_score_sum",
    "a101_elapsed_ms",
    "a102_eligible",
    "a102_active",
    "a102_fallbacks",
    "a102_candidates",
    "a102_changed_vs_native",
    "a102_selected_not_equity_top",
    "a102_score_guard_overrides",
    "a102_selected_model_score_sum",
    "a102_elapsed_ms",
    "a104_eligible",
    "a104_active",
    "a104_fallbacks",
    "a104_candidates",
    "a104_changed_vs_native",
    "a104_selected_not_equity_top",
    "a104_score_guard_overrides",
    "a104_selected_model_score_sum",
    "a104_elapsed_ms",
    "a105_eligible",
    "a105_active",
    "a105_fallbacks",
    "a105_candidates",
    "a105_changed_vs_native",
    "a105_selected_not_equity_top",
    "a105_score_guard_overrides",
    "a105_selected_model_score_sum",
    "a105_elapsed_ms",
    "a106_eligible",
    "a106_active",
    "a106_fallbacks",
    "a106_candidates",
    "a106_changed_vs_native",
    "a106_selected_not_equity_top",
    "a106_score_guard_overrides",
    "a106_selected_model_score_sum",
    "a106_elapsed_ms",
    "a107_eligible",
    "a107_active",
    "a107_fallbacks",
    "a107_candidates",
    "a107_changed_vs_native",
    "a107_selected_not_equity_top",
    "a107_score_guard_overrides",
    "a107_selected_model_score_sum",
    "a107_elapsed_ms",
    "a133_eligible",
    "a133_active",
    "a133_fallbacks",
    "a133_candidates",
    "a133_changed_vs_native",
    "a133_selected_not_equity_top",
    "a133_score_guard_overrides",
    "a133_selected_model_score_sum",
    "a133_elapsed_ms",
    "a141_eligible",
    "a141_active",
    "a141_fallbacks",
    "a141_candidates",
    "a141_changed_vs_native",
    "a141_selected_not_equity_top",
    "a141_score_guard_overrides",
    "a141_selected_model_score_sum",
    "a141_elapsed_ms",
    "value104_eligible",
    "value104_active",
    "value104_fallbacks",
    "value104_candidates",
    "value104_changed_vs_native",
    "value104_selected_not_equity_top",
    "value104_score_guard_overrides",
    "value104_selected_model_score_sum",
    "value104_elapsed_ms",
    "recovery111_eligible",
    "recovery111_active",
    "recovery111_fallbacks",
    "recovery111_candidates",
    "recovery111_changed_vs_native",
    "recovery111_selected_not_equity_top",
    "recovery111_score_guard_overrides",
    "recovery111_selected_model_score_sum",
    "recovery111_elapsed_ms",
    "value109_eligible",
    "value109_active",
    "value109_fallbacks",
    "value109_candidates",
    "value109_changed_vs_native",
    "value109_selected_not_equity_top",
    "value109_score_guard_overrides",
    "value109_selected_model_score_sum",
    "value109_elapsed_ms",
    "recovery112_eligible",
    "recovery112_active",
    "recovery112_fallbacks",
    "recovery112_candidates",
    "recovery112_changed_vs_native",
    "recovery112_selected_not_equity_top",
    "recovery112_score_guard_overrides",
    "recovery112_selected_model_score_sum",
    "recovery112_elapsed_ms",
    "terminal_rollout_decisions",
    "terminal_rollout_worlds_completed",
    "terminal_rollout_fallbacks",
    "terminal_rollout_elapsed_ms",
    "depth2_cap_hits",
    "depth2_cap_hit_fraction",
    "depth2_trials_full",
    "depth2_trials_fallback_depth1",
    "depth2_bingo_extension_trials",
    "movegen_deadline_interruptions",
    "decision_deadline_overrun_ms_total",
    "decision_deadline_overrun_count",
    "decision_deadline_overrun_gt100ms_count",
    "decision_deadline_overrun_ms_max",
    "depth2_decision_budget_records",
    "root_playout_trials",
    "search_rollout_elapsed_ms",
    "mean_search_ms_per_decision",
    "root_gen_seconds_total",
    "root_gen_seconds_by_decision",
    "root_movegen_ms_by_decision",
    "native_search_call_ms_by_decision",
    "full_decision_wall_ms_by_decision",
    "root_movegen_ms_total",
    "root_movegen_ms_per_decision",
    "native_search_call_ms_total",
    "native_search_call_ms_per_decision",
    "full_decision_wall_ms_total",
    "full_decision_wall_ms_per_decision",
    "native_post_root_ms_total",
    "native_post_root_ms_per_decision",
    "python_and_outer_ms_total",
    "python_and_outer_ms_per_decision",
    "exact_endgame_solves",
    "exact_endgame_nodes",
    "exact_endgame_seconds",
    "exact_endgame_win_certificate_attempts",
    "exact_endgame_win_certificate_solves",
    "exact_endgame_win_certificate_nodes",
    "exact_endgame_win_certificate_seconds",
    "peg1_bstar_expansions",
    "peg1_bstar_bound_updates",
    "peg1_bstar_proof_terminations",
    "peg1_bstar_invalid_intervals",
    "peg1_iterative_tt_cross_world_probes",
    "peg1_iterative_tt_cross_world_hits",
    "posterior_updates",
    "posterior_particles",
    "posterior_choice_survivors",
    "posterior_effective_sample_size_sum",
    "posterior_sampling_seconds",
    "posterior_fallbacks",
    "macondo_bestplay_wall_ms_total",
    "macondo_bestplay_wall_ms_by_decision",
    "macondo_bestplay_context_errors",
    "macondo_process_cpu_seconds",
    "macondo_helper_wall_seconds_total",
    "macondo_helper_call_count",
    "macondo_helper_timed_out",
    "macondo_helper_cpu_limit_fired",
    "mitsake_process_cpu_seconds",
)

CHAMPION_CANDIDATES = 6
CHAMPION_TRIALS = 4
DEFAULT_OPPONENT = "macondo"
DEFAULT_OPPONENT_COMMIT = "14c080b57608"


def _champion_match_eval_cmd(
    *,
    games: int,
    base_seed: int,
    json_out: Path | None,
    overwrite: bool,
    lexicon: str,
) -> list[str]:
    cmd = [
        sys.executable,
        "-m",
        "scrabble_engine.match_eval",
        "--agent-a",
        "search",
        "--agent-b",
        "heuristic",
        "--games",
        str(games),
        "--seed",
        str(base_seed),
        "--candidates",
        str(CHAMPION_CANDIDATES),
        "--trials",
        str(CHAMPION_TRIALS),
        "--search-reply-eval",
        "max_score",
        "--search-rollout-utility",
        "legacy",
        "--search-rollout-depth",
        "1",
    ]
    if json_out is not None:
        cmd.extend(["--json-out", str(json_out)])
    if overwrite:
        cmd.append("--overwrite")
    if lexicon:
        cmd.extend(["--lexicon", lexicon])
    return cmd


def build_seed_manifest(
    *,
    experiment_id: str,
    base_seed: int,
    games: int,
    opponent: str,
    opponent_version: str,
    lexicon_label: str,
) -> dict[str, Any]:
    err = validate_panel_seeds(base_seed, games)
    if err:
        raise ValueError(err)
    seeds = panel_game_seeds(base_seed, games)
    return {
        "experiment_id": experiment_id,
        "opponent": opponent,
        "opponent_version": opponent_version,
        "lexicon_label": lexicon_label,
        "base_seed": base_seed,
        "games": games,
        "game_seeds": seeds,
        "rng_contract": "match_eval: game i uses seed base_seed+i; search RNG offset +10000 on agent seed",
        "starting_player": "alternate; agent_a starts on even game index",
    }


def merge_external_scores(
    manifest: dict[str, Any],
    external_games: list[dict[str, Any]],
    *,
    git_revision: str | None,
    wall_seconds: float,
    search_trials: int = CHAMPION_TRIALS,
    search_candidates: int = CHAMPION_CANDIDATES,
    search_rollout_depth: int = 1,
    search_rollout_depth_ms_cap: float = 2500.0,
    search_exact_endgame_tile_threshold: int = 6,
    search_opponent_rack_model: str = "uniform",
    search_reply_eval: str = "max_score",
    search_rollout_utility: str = "legacy",
    search_candidate_pool: str = "equity",
    search_equity_lead_floor: float | None = None,
    search_depth2_equity_gap_max: float | None = None,
    search_match_margin_weight: float | None = None,
    search_depth2_trial_rebalance_top_k: int = 0,
    search_leave_weighted_rack_sample: float = 0.0,
    search_depth2_pv_candidate_first: bool = False,
    search_depth2_inner_eval: str = "score",
    search_depth2_sequential_halving: bool = False,
    search_depth2_peg1_worlds: bool = False,
    search_depth2_peg1_preendgame: bool = False,
    search_depth2_peg1_iterative_tt: bool = False,
    search_depth2_peg1_shared_tt: bool = False,
    search_depth2_peg1_lmr: bool = False,
    search_depth2_peg1_aspiration: bool = False,
    search_depth2_peg1_pvs: bool = False,
    search_depth2_stop99: bool = False,
    search_depth2_reply_topk: int = 0,
    search_depth2_reply_tau: float = 10.0,
    search_depth2_reply_score_uniform: bool = False,
    search_pair_trial_samples: bool = False,
    search_native_partial_opponent_rack: bool = False,
    search_depth2_parallel_inner_movegen: bool = False,
    search_consider_exchanges: bool = False,
    search_depth2_pure_trials: bool = False,
) -> dict[str, Any]:
    """Build match_eval-shaped report: agent_a=search (us), agent_b=external opponent."""
    seeds = manifest["game_seeds"]
    if manifest.get("seat_swap_pairs"):
        if len(external_games) != len(seeds) or [int(g["seed"]) for g in external_games] != seeds:
            raise ValueError("paired seat-swap result seeds do not match manifest order")
        indexed_games = zip(seeds, external_games)
    else:
        by_seed = {int(g["seed"]): g for g in external_games}
        if set(by_seed) != set(seeds):
            missing = sorted(set(seeds) - set(by_seed))
            extra = sorted(set(by_seed) - set(seeds))
            raise ValueError(f"seed mismatch missing={missing} extra={extra}")
        indexed_games = ((seed, by_seed[seed]) for seed in seeds)

    outcomes: list[float] = []
    spreads: list[int] = []
    records: list[dict[str, Any]] = []
    for index, (game_seed, row) in enumerate(indexed_games):
        score_a = int(row["score_search"])
        score_b = int(row["score_opponent"])
        first_is_a = index % 2 == 0
        if score_a > score_b:
            outcomes.append(1.0)
        elif score_a == score_b:
            outcomes.append(0.5)
        else:
            outcomes.append(0.0)
        spreads.append(score_a - score_b)
        detail: dict[str, Any] = {
            "index": index,
            "seed": game_seed,
            "pairing_key": game_seed,
            "agent_a_starts": first_is_a,
            "scores": [score_a, score_b] if first_is_a else [score_b, score_a],
            "score_a": score_a,
            "score_b": score_b,
            "spread_a": score_a - score_b,
            "spread_search": score_a - score_b,
            "outcome_a": outcomes[-1],
            "end_reason": row.get("end_reason", "external"),
            "truncated": bool(row.get("truncated", False)),
            "wall_seconds": float(row.get("wall_seconds", 0.0)),
            "external_source": row.get("source", "manual"),
        }
        for key in _SEARCH_DIAG_KEYS:
            if key in row:
                detail[key] = row[key]
        records.append(detail)

    summary = summarize(outcomes, spreads) if outcomes else empty_summary()
    report: dict[str, Any] = dict(summary)
    report.update(
        {
            "agent_a": "search",
            "agent_b": manifest["opponent"],
            "seed": manifest["base_seed"],
            "lexicon": manifest["lexicon_label"],
            "experiment_id": manifest["experiment_id"],
            "opponent_version": manifest["opponent_version"],
            "scheduled_games": manifest["games"],
            "truncated_games": 0,
            "git_revision": git_revision,
            "games_detail": records,
            "total_wall_seconds": wall_seconds,
            "bench_external": True,
            "candidates": search_candidates,
            "trials": search_trials,
            "search_reply_eval": search_reply_eval,
            "search_rollout_utility": search_rollout_utility,
            "search_rollout_depth": search_rollout_depth,
            "search_rollout_depth_ms_cap": search_rollout_depth_ms_cap,
            "search_exact_endgame_tile_threshold": search_exact_endgame_tile_threshold,
            "search_opponent_rack_model": search_opponent_rack_model,
            "search_reject_score_sacrifice_override": True,
            "search_candidate_pool": search_candidate_pool,
            "search_equity_lead_floor": search_equity_lead_floor,
            "search_depth2_equity_gap_max": search_depth2_equity_gap_max,
            "search_match_margin_weight": search_match_margin_weight,
            "search_depth2_trial_rebalance_top_k": search_depth2_trial_rebalance_top_k,
            "search_leave_weighted_rack_sample": search_leave_weighted_rack_sample,
            "search_depth2_pv_candidate_first": search_depth2_pv_candidate_first,
            "search_depth2_inner_eval": search_depth2_inner_eval,
            "search_depth2_sequential_halving": search_depth2_sequential_halving,
            "search_depth2_peg1_worlds": search_depth2_peg1_worlds,
            "search_depth2_peg1_preendgame": search_depth2_peg1_preendgame,
            "search_depth2_peg1_iterative_tt": search_depth2_peg1_iterative_tt,
            "search_depth2_peg1_shared_tt": search_depth2_peg1_shared_tt,
            "search_depth2_peg1_lmr": search_depth2_peg1_lmr,
            "search_depth2_peg1_aspiration": search_depth2_peg1_aspiration,
            "search_depth2_peg1_pvs": search_depth2_peg1_pvs,
            "search_depth2_stop99": search_depth2_stop99,
            "search_depth2_reply_topk": search_depth2_reply_topk,
            "search_depth2_reply_tau": search_depth2_reply_tau,
            "search_depth2_reply_score_uniform": search_depth2_reply_score_uniform,
            "search_pair_trial_samples": search_pair_trial_samples,
            "search_native_partial_opponent_rack": search_native_partial_opponent_rack,
            "search_depth2_parallel_inner_movegen": search_depth2_parallel_inner_movegen,
            "search_consider_exchanges": search_consider_exchanges,
            "search_depth2_pure_trials": search_depth2_pure_trials,
        }
    )
    if manifest.get("seat_swap_pairs"):
        report["seat_swap_pairs"] = True
        report["rng_contract"] = manifest["rng_contract"]
    diag = aggregate_search_diagnostics(records)
    if diag:
        report["search_diagnostics"] = diag
    return report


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


def _write_json(path: Path, payload: dict[str, Any], overwrite: bool) -> None:
    if path.exists() and not overwrite:
        print(f"refusing to overwrite {path}; pass --overwrite", file=sys.stderr)
        raise SystemExit(2)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def cmd_manifest(args: argparse.Namespace) -> int:
    try:
        manifest = build_seed_manifest(
            experiment_id=args.experiment_id,
            base_seed=args.base_seed,
            games=args.games,
            opponent=args.opponent,
            opponent_version=args.opponent_version,
            lexicon_label=args.lexicon_label,
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if args.json_out:
        _write_json(Path(args.json_out), manifest, args.overwrite)
    print(json.dumps(manifest, indent=2))
    return 0


def cmd_merge(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest)
    scores_path = Path(args.external_scores)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    external = json.loads(scores_path.read_text(encoding="utf-8"))
    games = external.get("games") or external.get("games_detail")
    if not isinstance(games, list):
        print("external JSON must contain games[]", file=sys.stderr)
        return 2
    started = time.perf_counter()
    report = merge_external_scores(
        manifest,
        games,
        git_revision=_git_revision(),
        wall_seconds=time.perf_counter() - started,
    )
    out = Path(args.json_out) if args.json_out else None
    if out:
        _write_json(out, report, args.overwrite)
    summary = {k: v for k, v in report.items() if k != "games_detail"}
    print(json.dumps(summary, indent=2))
    return 0


def cmd_smoke_internal(args: argparse.Namespace) -> int:
    """Champion search vs heuristic on the same seed block (calibration only, not SC-2)."""
    err = validate_panel_seeds(args.base_seed, args.games)
    if err:
        print(err, file=sys.stderr)
        return 2
    out = Path(args.json_out) if args.json_out else None
    cmd = _champion_match_eval_cmd(
        games=args.games,
        base_seed=args.base_seed,
        json_out=out,
        overwrite=args.overwrite,
        lexicon=args.lexicon,
    )
    started = time.perf_counter()
    result = subprocess.run(cmd, cwd=ROOT)
    print(f"wall_seconds={time.perf_counter() - started:.3f}")
    return int(result.returncode)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OSS external benchmark harness (EX-042)")
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--base-seed", type=int, required=True)
    common.add_argument("--games", type=int, default=20)
    common.add_argument("--overwrite", action="store_true")

    p_manifest = sub.add_parser("manifest", parents=[common], help="emit seed manifest JSON")
    p_manifest.add_argument("--experiment-id", default="EX-042")
    p_manifest.add_argument("--opponent", default=DEFAULT_OPPONENT)
    p_manifest.add_argument("--opponent-version", default=DEFAULT_OPPONENT_COMMIT)
    p_manifest.add_argument("--lexicon-label", default="nwl23")
    p_manifest.add_argument("--json-out", default="")
    p_manifest.set_defaults(func=cmd_manifest)

    p_merge = sub.add_parser("merge", help="merge external per-game scores into match_eval JSON")
    p_merge.add_argument("--manifest", required=True)
    p_merge.add_argument("--external-scores", required=True)
    p_merge.add_argument("--json-out", required=True)
    p_merge.add_argument("--overwrite", action="store_true")
    p_merge.set_defaults(func=cmd_merge)

    p_smoke = sub.add_parser(
        "smoke-internal",
        parents=[common],
        help="run champion panel vs heuristic (not an OSS win claim)",
    )
    p_smoke.add_argument("--json-out", default="")
    p_smoke.add_argument("--lexicon", default="")
    p_smoke.set_defaults(func=cmd_smoke_internal)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
