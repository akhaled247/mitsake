"""Play full games: champion SearchAgent vs Macondo on our RNG contract."""

from __future__ import annotations

import hashlib
import os
import subprocess
import time
from collections.abc import Callable
from pathlib import Path

from .agents import SearchAgent
from .game import Game, play_match
from .lexicon import Lexicon
from .macondo_cgp import game_to_cgp
from .macondo_client import (
    MacondoBestPlayMetrics,
    MacondoBestPlayTelemetryError,
    macondo_bot_play,
    macondo_hasty_play,
)
from .macondo_siu import (
    DEFAULT_EXTERNAL_STOP_GRACE_MS,
    DEFAULT_EXTERNAL_STOP_RESERVE_MS,
    MacondoSiuClient,
)
from .macondo_move import parse_macondo_play_line
from .macondo_opponents import (
    CGP_BOT_ORACLE,
    SIU_ORACLE,
    MacondoOpponentSpec,
    cgp_bot_helper_path,
    cgp_bot_timeout_seconds,
    cgp_lexicon_from_game_lexicon,
    effective_cgp_bot_code,
    get_macondo_opponent,
)
from .moves import pass_move
from .rules import IllegalMove
from .search_diagnostics import search_agent_game_diagnostics
from .tiles import rack_token


def _search_agent(
    game_seed: int,
    *,
    candidates: int = 6,
    trials: int = 4,
    rollout_depth: int = 1,
    rollout_depth_ms_cap: float = 2500.0,
    total_decision_deadline_ms: float | None = None,
    cooperative_movegen_deadline: bool = False,
    decision_deadline_reserve_ms: float = 0.0,
    exact_endgame_tile_threshold: int = 6,
    exact_endgame_anytime_tiles: int = 0,
    exact_endgame_anytime_win_certificate_ms: int = 0,
    exact_endgame_keep_completed_action: bool = False,
    exact_endgame_root_order: int = 0,
    opponent_rack_model: str = "uniform",
    reject_score_sacrifice_override: bool = True,
    skip_sole_feasible_guard: bool = False,
    reply_eval: str = "max_score",
    rollout_utility: str = "legacy",
    candidate_pool: str = "equity",
    equity_lead_floor: float | None = None,
    depth2_equity_gap_max: float | None = None,
    match_margin_weight: float | None = None,
    depth2_trial_rebalance_top_k: int = 0,
    leave_weighted_rack_sample: float = 0.0,
    depth2_pv_candidate_first: bool = False,
    depth2_inner_eval: str = "score",
    depth2_sequential_halving: bool = False,
    depth2_peg1_worlds: bool = False,
    depth2_peg1_preendgame: bool = False,
    depth2_peg1_iterative_tt: bool = False,
    depth2_peg1_shared_tt: bool = False,
    depth2_peg1_lmr: bool = False,
    depth2_peg1_aspiration: bool = False,
    depth2_peg1_pvs: bool = False,
    depth2_stop99: bool = False,
    depth2_reply_topk: int = 0,
    depth2_reply_tau: float = 10.0,
    depth2_reply_score_uniform: bool = False,
    pair_trial_samples: bool = False,
    search_native_partial_opponent_rack: bool = False,
    search_depth2_parallel_inner_movegen: bool = False,
    consider_exchanges: bool = False,
    depth2_pure_trials: bool = False,
    depth2_objective: str = "spread",
    depth2_transition: str = "legacy",
    depth2_rack_sampling: str = "uniform",
    search_clock_policy: str = "flat",
    search_depth2_allocator: str = "uniform",
    bingo_quiescence_extension: bool = False,
    bingo_threat_extension: bool = False,
    lead_flip_extension: bool = False,
    incremental_cross_masks: bool = False,
    search_depth2_rave_rack_leave: bool = False,
    search_parallel_rollouts: bool = False,
    search_adaptive_early_game_depth4: bool = False,
    search_adaptive_late_game_depth: bool = False,
    search_adaptive_late_game_depth_plies: int = 4,
    bagless_horizon_endgame: bool = False,
    bagless_horizon_workers: int = 1,
    search_parallel_root_policy: str = "legacy_fixed",
    search_parallel_root_movegen: bool = False,
    search_rack_point_control_variate: bool = False,
    search_antithetic_rack_pairs: bool = False,
    search_complete_game_rollouts: bool = False,
    search_depth2_mccfr_rack_response: bool = False,
    search_depth2_ismcts_rack_response: bool = False,
    search_depth2_movegen_context_cache: bool = False,
    search_depth2_symmetric_root_support: bool = False,
    search_gumbel_root_policy_improvement: bool = False,
    search_cached_equity_rank_keys: bool = True,
    decision_trace: bool = False,
    endgame_aware_eval: bool = False,
    pre_endgame_aware_eval: bool = False,
    immediate_rackout_override: bool = False,
    terminal_rollout_eval: bool = False,
    terminal_rollout_max_bag: int = 6,
    terminal_rollout_worlds: int = 14,
    terminal_rollout_deadline_ms: float = 1700.0,
    terminal_rollout_guard: bool = False,
    terminal_rollout_bagless_min_tiles: int = 7,
    terminal_rollout_bagless_max_tiles: int = 14,
    terminal_rollout_bagless_candidates: int = 24,
    terminal_rollout_bagless_opponent_replies: int = 1,
    terminal_rollout_bagless_opponent_reply_aggregate: str = "min",
    bagless_wdl_certification: bool = False,
    bagless_wdl_certification_min_tiles: int = 7,
    bagless_wdl_certification_max_tiles: int = 10,
    bagless_wdl_certification_margin_limit: int = 30,
    bagless_wdl_certification_candidate_budget_ms: float = 3000.0,
    exact_small_bag_enumeration_max: int = 0,
    early_rack_board_trajectory_residual: bool = False,
    early_rack_board_min_bag: int = 20,
    early_rack_board_worlds: int = 4,
    early_rack_board_same_rack_correction: bool = False,
    early_rack_board_correction_shrink: float = 0.25,
    learned_score_sacrifice_guard: bool = False,
    reply_counter_exposure: bool = False,
    bingo_access_residual: bool = False,
    mlmc_turn_pair: bool = False,
    g01_same_score_geometry: bool = False,
    a101_paired_advantage: bool = False,
    a102_direct_match_equity: bool = False,
    a104_td_afterstate: bool = False,
    a105_sparse_pairs: bool = False,
    a106_future_points: bool = False,
    a107_policy_distill: bool = False,
    a133_edge_migration: bool = False,
    a141_bingo_cost: bool = False,
    value104_option_value: bool = False,
    recovery111_price: bool = False,
    value109_event_hazards: bool = False,
    recovery112_dupclear: bool = False,
) -> SearchAgent:
    return SearchAgent(
        seed=game_seed,
        candidates=candidates,
        trials=trials,
        reply_eval=reply_eval,
        rollout_utility=rollout_utility,
        rollout_depth=rollout_depth,
        rollout_depth_ms_cap=rollout_depth_ms_cap,
        exact_endgame_tile_threshold=exact_endgame_tile_threshold,
        exact_endgame_anytime_tiles=exact_endgame_anytime_tiles,
        exact_endgame_anytime_win_certificate_ms=exact_endgame_anytime_win_certificate_ms,
        exact_endgame_keep_completed_action=exact_endgame_keep_completed_action,
        exact_endgame_root_order=exact_endgame_root_order,
        opponent_rack_model=opponent_rack_model,
        reject_score_sacrifice_override=reject_score_sacrifice_override,
        skip_sole_feasible_guard=skip_sole_feasible_guard,
        candidate_pool=candidate_pool,
        equity_lead_floor=equity_lead_floor,
        depth2_equity_gap_max=depth2_equity_gap_max,
        match_margin_weight=match_margin_weight,
        depth2_trial_rebalance_top_k=depth2_trial_rebalance_top_k,
        leave_weighted_rack_sample=leave_weighted_rack_sample,
        depth2_pv_candidate_first=depth2_pv_candidate_first,
        depth2_inner_eval=depth2_inner_eval,
        depth2_sequential_halving=depth2_sequential_halving,
        depth2_peg1_worlds=depth2_peg1_worlds,
        depth2_peg1_preendgame=depth2_peg1_preendgame,
        depth2_peg1_iterative_tt=depth2_peg1_iterative_tt,
        depth2_peg1_shared_tt=depth2_peg1_shared_tt,
        depth2_peg1_lmr=depth2_peg1_lmr,
        depth2_peg1_aspiration=depth2_peg1_aspiration,
        depth2_peg1_pvs=depth2_peg1_pvs,
        depth2_stop99=depth2_stop99,
        depth2_reply_topk=depth2_reply_topk,
        depth2_reply_tau=depth2_reply_tau,
        depth2_reply_score_uniform=depth2_reply_score_uniform,
        pair_trial_samples=pair_trial_samples,
        search_native_partial_opponent_rack=search_native_partial_opponent_rack,
        search_depth2_parallel_inner_movegen=search_depth2_parallel_inner_movegen,
        consider_exchanges=consider_exchanges,
        depth2_pure_trials=depth2_pure_trials,
        depth2_objective=depth2_objective,
        depth2_transition=depth2_transition,
        depth2_rack_sampling=depth2_rack_sampling,
        search_clock_policy=search_clock_policy,
        search_depth2_allocator=search_depth2_allocator,
        bingo_quiescence_extension=bingo_quiescence_extension,
        bingo_threat_extension=bingo_threat_extension,
        lead_flip_extension=lead_flip_extension,
        incremental_cross_masks=incremental_cross_masks,
        search_depth2_rave_rack_leave=search_depth2_rave_rack_leave,
        search_parallel_rollouts=search_parallel_rollouts,
        adaptive_early_game_depth4=search_adaptive_early_game_depth4,
        adaptive_late_game_depth=search_adaptive_late_game_depth,
        adaptive_late_game_depth_plies=search_adaptive_late_game_depth_plies,
        bagless_horizon_endgame=bagless_horizon_endgame,
        bagless_horizon_workers=bagless_horizon_workers,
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
        search_cached_equity_rank_keys=search_cached_equity_rank_keys,
        decision_trace=decision_trace,
        endgame_aware_eval=endgame_aware_eval,
        pre_endgame_aware_eval=pre_endgame_aware_eval,
        immediate_rackout_override=immediate_rackout_override,
        terminal_rollout_eval=terminal_rollout_eval,
        terminal_rollout_max_bag=terminal_rollout_max_bag,
        terminal_rollout_worlds=terminal_rollout_worlds,
        terminal_rollout_deadline_ms=terminal_rollout_deadline_ms,
        terminal_rollout_guard=terminal_rollout_guard,
        terminal_rollout_bagless_min_tiles=terminal_rollout_bagless_min_tiles,
        terminal_rollout_bagless_max_tiles=terminal_rollout_bagless_max_tiles,
        terminal_rollout_bagless_candidates=terminal_rollout_bagless_candidates,
        terminal_rollout_bagless_opponent_replies=terminal_rollout_bagless_opponent_replies,
        terminal_rollout_bagless_opponent_reply_aggregate=terminal_rollout_bagless_opponent_reply_aggregate,
        bagless_wdl_certification=bagless_wdl_certification,
        bagless_wdl_certification_min_tiles=bagless_wdl_certification_min_tiles,
        bagless_wdl_certification_max_tiles=bagless_wdl_certification_max_tiles,
        bagless_wdl_certification_margin_limit=bagless_wdl_certification_margin_limit,
        bagless_wdl_certification_candidate_budget_ms=bagless_wdl_certification_candidate_budget_ms,
        exact_small_bag_enumeration_max=exact_small_bag_enumeration_max,
        early_rack_board_trajectory_residual=early_rack_board_trajectory_residual,
        early_rack_board_min_bag=early_rack_board_min_bag,
        early_rack_board_worlds=early_rack_board_worlds,
        early_rack_board_same_rack_correction=early_rack_board_same_rack_correction,
        early_rack_board_correction_shrink=early_rack_board_correction_shrink,
        learned_score_sacrifice_guard=learned_score_sacrifice_guard,
        reply_counter_exposure=reply_counter_exposure,
        bingo_access_residual=bingo_access_residual,
        mlmc_turn_pair=mlmc_turn_pair,
        g01_same_score_geometry=g01_same_score_geometry,
        a101_paired_advantage=a101_paired_advantage,
        a102_direct_match_equity=a102_direct_match_equity,
        a104_td_afterstate=a104_td_afterstate,
        a105_sparse_pairs=a105_sparse_pairs,
        a106_future_points=a106_future_points,
        a107_policy_distill=a107_policy_distill,
        a133_edge_migration=a133_edge_migration,
        a141_bingo_cost=a141_bingo_cost,
        value104_option_value=value104_option_value,
        recovery111_price=recovery111_price,
        value109_event_hazards=value109_event_hazards,
        recovery112_dupclear=recovery112_dupclear,
        total_decision_deadline_ms=total_decision_deadline_ms,
        search_cooperative_movegen_deadline=cooperative_movegen_deadline,
        search_decision_deadline_reserve_ms=decision_deadline_reserve_ms,
    )


def play_search_vs_macondo(
    lexicon: Lexicon,
    game_seed: int,
    *,
    game_index: int,
    macondo_exe: Path,
    macondo_cwd: Path,
    lua_script: Path | None,
    opponent_id: str = "macondo-hasty",
    opponent_spec: MacondoOpponentSpec | None = None,
    cgp_bot_exe: Path | None = None,
    max_turns: int = 120,
    search_candidates: int = 6,
    search_trials: int = 4,
    search_rollout_depth: int = 1,
    search_rollout_depth_ms_cap: float = 2500.0,
    total_decision_deadline_ms: float | None = None,
    search_cooperative_movegen_deadline: bool = False,
    search_decision_deadline_reserve_ms: float = 0.0,
    search_exact_endgame_tile_threshold: int = 6,
    search_exact_endgame_anytime_tiles: int = 0,
    search_exact_endgame_anytime_win_certificate_ms: int = 0,
    search_exact_endgame_keep_completed_action: bool = False,
    search_exact_endgame_root_order: int = 0,
    search_opponent_rack_model: str = "uniform",
    search_reply_eval: str = "max_score",
    search_rollout_utility: str = "legacy",
    search_reject_score_sacrifice_override: bool = True,
    search_skip_sole_feasible_guard: bool = False,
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
    search_depth2_objective: str = "spread",
    search_depth2_transition: str = "legacy",
    search_depth2_rack_sampling: str = "uniform",
    search_clock_policy: str = "flat",
    search_depth2_allocator: str = "uniform",
    search_bingo_quiescence_extension: bool = False,
    search_bingo_threat_extension: bool = False,
    search_lead_flip_extension: bool = False,
    search_incremental_cross_masks: bool = False,
    search_depth2_rave_rack_leave: bool = False,
    search_parallel_rollouts: bool = False,
    search_adaptive_early_game_depth4: bool = False,
    search_adaptive_late_game_depth: bool = False,
    search_adaptive_late_game_depth_plies: int = 4,
    search_bagless_horizon_endgame: bool = False,
    search_bagless_horizon_workers: int = 1,
    search_parallel_root_policy: str = "legacy_fixed",
    search_parallel_root_movegen: bool = False,
    search_rack_point_control_variate: bool = False,
    search_antithetic_rack_pairs: bool = False,
    search_complete_game_rollouts: bool = False,
    search_depth2_mccfr_rack_response: bool = False,
    search_depth2_ismcts_rack_response: bool = False,
    search_depth2_movegen_context_cache: bool = False,
    search_depth2_symmetric_root_support: bool = False,
    search_gumbel_root_policy_improvement: bool = False,
    search_cached_equity_rank_keys: bool = True,
    search_endgame_aware_eval: bool = False,
    search_pre_endgame_aware_eval: bool = False,
    search_immediate_rackout_override: bool = False,
    search_terminal_rollout_eval: bool = False,
    search_terminal_rollout_max_bag: int = 6,
    search_terminal_rollout_worlds: int = 14,
    search_terminal_rollout_deadline_ms: float = 1700.0,
    search_terminal_rollout_guard: bool = False,
    search_terminal_rollout_bagless_min_tiles: int = 7,
    search_terminal_rollout_bagless_max_tiles: int = 14,
    search_terminal_rollout_bagless_candidates: int = 24,
    search_terminal_rollout_bagless_opponent_replies: int = 1,
    search_terminal_rollout_bagless_opponent_reply_aggregate: str = "min",
    search_bagless_wdl_certification: bool = False,
    search_bagless_wdl_certification_min_tiles: int = 7,
    search_bagless_wdl_certification_max_tiles: int = 10,
    search_bagless_wdl_certification_margin_limit: int = 30,
    search_bagless_wdl_certification_candidate_budget_ms: float = 3000.0,
    search_exact_small_bag_enumeration_max: int = 0,
    search_early_rack_board_trajectory_residual: bool = False,
    search_early_rack_board_min_bag: int = 20,
    search_early_rack_board_worlds: int = 4,
    search_early_rack_board_same_rack_correction: bool = False,
    search_early_rack_board_correction_shrink: float = 0.25,
    search_learned_score_sacrifice_guard: bool = False,
    search_reply_counter_exposure: bool = False,
    search_bingo_access_residual: bool = False,
    search_mlmc_turn_pair: bool = False,
    search_g01_same_score_geometry: bool = False,
    search_a101_paired_advantage: bool = False,
    search_a102_direct_match_equity: bool = False,
    search_a104_td_afterstate: bool = False,
    search_a105_sparse_pairs: bool = False,
    search_a106_future_points: bool = False,
    search_a107_policy_distill: bool = False,
    search_a133_edge_migration: bool = False,
    search_a141_bingo_cost: bool = False,
    search_value104_option_value: bool = False,
    search_recovery111_price: bool = False,
    search_value109_event_hazards: bool = False,
    search_recovery112_dupclear: bool = False,
    search_decision_diagnostics: bool = False,
    collect_decision_wall: bool = False,
    collect_macondo_bestplay_wall: bool = False,
    turn_observer: Callable[[dict], None] | None = None,
    turn_observer_capture_search_rack: bool = False,
    turn_observer_capture_macondo_rack: bool = False,
    turn_observer_capture_search_public_view: bool = False,
    preserve_agent_racks_across_seat_swap: bool = False,
    siu_data_path: Path | None = None,
    siu_model: str | Path | None = None,
    siu_onnx_runtime_lib: Path | None = None,
    siu_threads: int = 1,
    siu_onnx_threads: int = 1,
    siu_movetime_ms: int = 1000,
) -> dict:
    """Search sits on even ``game_index`` (match_eval seat rule).

    ``collect_decision_wall=False`` keeps the historical result keys and does not
    wrap ``choose``. When True, the row gains end-to-end per-decision wall-ms
    arrays and totals for Mitsake and Macondo, timed with the same
    ``time.perf_counter`` boundary around ``agent.choose(view)`` only (move
    application and turn observers are excluded). Macondo samples include
    IPC, and parsing; CGP helpers start per decision, while the SIU engine is
    initialized once per game before its decision clock starts.

    ``collect_macondo_bestplay_wall=False`` does not parse helper telemetry.
    When True, CGP-helper oracles only: per-turn BestPlay ms, total, and
    ``context_error`` strings from one stdout ``METRICS_JSON`` record each call.
    """
    spec = opponent_spec or get_macondo_opponent(opponent_id)
    if spec.oracle == SIU_ORACLE:
        if total_decision_deadline_ms is None or abs(total_decision_deadline_ms - siu_movetime_ms) > 0.5:
            raise ValueError("SIU matches require equal SIU movetime and SearchAgent decision deadline")
        if not collect_decision_wall:
            raise ValueError("SIU matches require per-side game-total decision-wall accounting")
        if not search_cooperative_movegen_deadline:
            raise ValueError("SIU matches require cooperative SearchAgent deadline enforcement")
        requested_workers = max(1, int(os.environ.get("MITSAKE_SEARCH_PARALLEL_WORKERS", "4")))
        if requested_workers != siu_threads:
            raise ValueError("SIU matches require equal Mitsake and Macondo search worker counts")
    if collect_macondo_bestplay_wall and spec.oracle != CGP_BOT_ORACLE:
        raise ValueError(
            "collect_macondo_bestplay_wall requires a CGP bot helper oracle"
        )
    if turn_observer_capture_search_rack and turn_observer_capture_macondo_rack:
        raise ValueError("capture only one actor rack per turn telemetry stream")
    if (turn_observer_capture_search_rack or turn_observer_capture_macondo_rack) and turn_observer is None:
        raise ValueError("rack capture requires turn telemetry")
    game = Game.new(lexicon, seed=game_seed)
    search_seat = 0 if game_index % 2 == 0 else 1
    if preserve_agent_racks_across_seat_swap and game_index % 2 == 1:
        game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
        game.assert_tile_invariant()
    macondo_seat = 1 - search_seat
    initial_search_rack_fingerprint = None
    initial_opponent_rack_fingerprint = None
    initial_remaining_bag_fingerprint = None
    if preserve_agent_racks_across_seat_swap:
        initial_search_rack_fingerprint = hashlib.sha256(
            rack_token(game.racks[search_seat]).encode("ascii")
        ).hexdigest()
        initial_opponent_rack_fingerprint = hashlib.sha256(
            rack_token(game.racks[macondo_seat]).encode("ascii")
        ).hexdigest()
        ordered_bag = "".join(tile.token() for tile in game.bag)
        initial_remaining_bag_fingerprint = hashlib.sha256(
            ordered_bag.encode("ascii")
        ).hexdigest()
    search = _search_agent(
        game_seed,
        candidates=search_candidates,
        trials=search_trials,
        rollout_depth=search_rollout_depth,
        rollout_depth_ms_cap=search_rollout_depth_ms_cap,
        exact_endgame_tile_threshold=search_exact_endgame_tile_threshold,
        exact_endgame_anytime_tiles=search_exact_endgame_anytime_tiles,
        exact_endgame_anytime_win_certificate_ms=search_exact_endgame_anytime_win_certificate_ms,
        exact_endgame_keep_completed_action=search_exact_endgame_keep_completed_action,
        exact_endgame_root_order=search_exact_endgame_root_order,
        opponent_rack_model=search_opponent_rack_model,
        reject_score_sacrifice_override=search_reject_score_sacrifice_override,
        skip_sole_feasible_guard=search_skip_sole_feasible_guard,
        reply_eval=search_reply_eval,
        rollout_utility=search_rollout_utility,
        candidate_pool=search_candidate_pool,
        equity_lead_floor=search_equity_lead_floor,
        depth2_equity_gap_max=search_depth2_equity_gap_max,
        match_margin_weight=search_match_margin_weight,
        depth2_trial_rebalance_top_k=search_depth2_trial_rebalance_top_k,
        leave_weighted_rack_sample=search_leave_weighted_rack_sample,
        depth2_pv_candidate_first=search_depth2_pv_candidate_first,
        depth2_inner_eval=search_depth2_inner_eval,
        depth2_sequential_halving=search_depth2_sequential_halving,
        depth2_peg1_worlds=search_depth2_peg1_worlds,
        depth2_peg1_preendgame=search_depth2_peg1_preendgame,
        depth2_peg1_iterative_tt=search_depth2_peg1_iterative_tt,
        depth2_peg1_shared_tt=search_depth2_peg1_shared_tt,
        depth2_peg1_lmr=search_depth2_peg1_lmr,
        depth2_peg1_aspiration=search_depth2_peg1_aspiration,
        depth2_peg1_pvs=search_depth2_peg1_pvs,
        depth2_stop99=search_depth2_stop99,
        depth2_reply_topk=search_depth2_reply_topk,
        depth2_reply_tau=search_depth2_reply_tau,
        depth2_reply_score_uniform=search_depth2_reply_score_uniform,
        pair_trial_samples=search_pair_trial_samples,
        search_native_partial_opponent_rack=search_native_partial_opponent_rack,
        search_depth2_parallel_inner_movegen=search_depth2_parallel_inner_movegen,
        consider_exchanges=search_consider_exchanges,
        depth2_pure_trials=search_depth2_pure_trials,
        depth2_objective=search_depth2_objective,
        depth2_transition=search_depth2_transition,
        depth2_rack_sampling=search_depth2_rack_sampling,
        search_clock_policy=search_clock_policy,
        search_depth2_allocator=search_depth2_allocator,
        bingo_quiescence_extension=search_bingo_quiescence_extension,
        bingo_threat_extension=search_bingo_threat_extension,
        lead_flip_extension=search_lead_flip_extension,
        incremental_cross_masks=search_incremental_cross_masks,
        search_depth2_rave_rack_leave=search_depth2_rave_rack_leave,
        search_parallel_rollouts=search_parallel_rollouts,
        search_adaptive_early_game_depth4=search_adaptive_early_game_depth4,
        search_adaptive_late_game_depth=search_adaptive_late_game_depth,
        search_adaptive_late_game_depth_plies=search_adaptive_late_game_depth_plies,
        bagless_horizon_endgame=search_bagless_horizon_endgame,
        bagless_horizon_workers=search_bagless_horizon_workers,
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
        search_cached_equity_rank_keys=search_cached_equity_rank_keys,
        decision_trace=search_decision_diagnostics,
        endgame_aware_eval=search_endgame_aware_eval,
        pre_endgame_aware_eval=search_pre_endgame_aware_eval,
        immediate_rackout_override=search_immediate_rackout_override,
        terminal_rollout_eval=search_terminal_rollout_eval,
        terminal_rollout_max_bag=search_terminal_rollout_max_bag,
        terminal_rollout_worlds=search_terminal_rollout_worlds,
        terminal_rollout_deadline_ms=search_terminal_rollout_deadline_ms,
        terminal_rollout_guard=search_terminal_rollout_guard,
        terminal_rollout_bagless_min_tiles=search_terminal_rollout_bagless_min_tiles,
        terminal_rollout_bagless_max_tiles=search_terminal_rollout_bagless_max_tiles,
        terminal_rollout_bagless_candidates=search_terminal_rollout_bagless_candidates,
        terminal_rollout_bagless_opponent_replies=search_terminal_rollout_bagless_opponent_replies,
        terminal_rollout_bagless_opponent_reply_aggregate=search_terminal_rollout_bagless_opponent_reply_aggregate,
        bagless_wdl_certification=search_bagless_wdl_certification,
        bagless_wdl_certification_min_tiles=search_bagless_wdl_certification_min_tiles,
        bagless_wdl_certification_max_tiles=search_bagless_wdl_certification_max_tiles,
        bagless_wdl_certification_margin_limit=search_bagless_wdl_certification_margin_limit,
        bagless_wdl_certification_candidate_budget_ms=search_bagless_wdl_certification_candidate_budget_ms,
        exact_small_bag_enumeration_max=search_exact_small_bag_enumeration_max,
        early_rack_board_trajectory_residual=search_early_rack_board_trajectory_residual,
        early_rack_board_min_bag=search_early_rack_board_min_bag,
        early_rack_board_worlds=search_early_rack_board_worlds,
        early_rack_board_same_rack_correction=search_early_rack_board_same_rack_correction,
        early_rack_board_correction_shrink=search_early_rack_board_correction_shrink,
        learned_score_sacrifice_guard=search_learned_score_sacrifice_guard,
        reply_counter_exposure=search_reply_counter_exposure,
        bingo_access_residual=search_bingo_access_residual,
        mlmc_turn_pair=search_mlmc_turn_pair,
        g01_same_score_geometry=search_g01_same_score_geometry,
        a101_paired_advantage=search_a101_paired_advantage,
        a102_direct_match_equity=search_a102_direct_match_equity,
        a104_td_afterstate=search_a104_td_afterstate,
        a105_sparse_pairs=search_a105_sparse_pairs,
        a106_future_points=search_a106_future_points,
        a107_policy_distill=search_a107_policy_distill,
        a133_edge_migration=search_a133_edge_migration,
        a141_bingo_cost=search_a141_bingo_cost,
        value104_option_value=search_value104_option_value,
        recovery111_price=search_recovery111_price,
        value109_event_hazards=search_value109_event_hazards,
        recovery112_dupclear=search_recovery112_dupclear,
        cooperative_movegen_deadline=search_cooperative_movegen_deadline,
        decision_deadline_reserve_ms=search_decision_deadline_reserve_ms,
        total_decision_deadline_ms=total_decision_deadline_ms,
    )
    siu_client = None
    if spec.oracle == SIU_ORACLE:
        if siu_movetime_ms < 1:
            raise ValueError("siu_movetime_ms must be positive")
        siu_client = MacondoSiuClient(
            macondo_exe,
            data_path=siu_data_path or (macondo_cwd / "data"),
            lexicon=cgp_lexicon_from_game_lexicon(lexicon.name),
            threads=siu_threads,
            model=siu_model,
            onnx_runtime_lib=siu_onnx_runtime_lib,
            onnx_threads=siu_onnx_threads,
        )
        try:
            siu_client.prepare_position(
                game_to_cgp(
                    game,
                    on_turn=macondo_seat,
                    lexicon=cgp_lexicon_from_game_lexicon(lexicon.name),
                )
            )
        except BaseException:
            siu_client.close()
            raise
    started = time.perf_counter()
    mitsake_decision_wall_ms: list[float] = []
    macondo_decision_wall_ms: list[float] = []
    macondo_bestplay_wall_ms: list[float] = []
    macondo_bestplay_context_errors: list[str] = []
    current_macondo_agent: dict[str, object] = {}

    def agent_for_turn(player: int):
        if player == search_seat:
            agent = search
        else:
            agent = _MacondoAgent(
                game,
                spec=spec,
                macondo_exe=macondo_exe,
                macondo_cwd=macondo_cwd,
                lua_script=lua_script,
                cgp_bot_exe=cgp_bot_exe,
                siu_client=siu_client,
                siu_movetime_ms=siu_movetime_ms,
                total_decision_deadline_ms=total_decision_deadline_ms,
                siu_seed_base=game_seed,
                **(
                    {
                        "bestplay_wall_ms": macondo_bestplay_wall_ms,
                        "bestplay_context_errors": macondo_bestplay_context_errors,
                    }
                    if collect_macondo_bestplay_wall
                    else {}
                ),
            )
            current_macondo_agent["agent"] = agent
        if collect_decision_wall and turn_observer is None:
            sink = (
                mitsake_decision_wall_ms
                if player == search_seat
                else macondo_decision_wall_ms
            )
            return _EndToEndDecisionWallAgent(agent, sink)
        return agent

    def observe_turn(event: dict) -> None:
        if turn_observer is None:
            return
        if collect_decision_wall and event.get("event_type") == "completed_decision":
            sink = (
                mitsake_decision_wall_ms
                if event["player"] == search_seat
                else macondo_decision_wall_ms
            )
            sink.append(float(event["decision_elapsed_ms"]))
        if event.get("event_type") == "decision_error":
            turn_observer({
                **event,
                "seed": game_seed,
                "game_index": game_index,
                "search_seat": search_seat,
                "agent_id": "search" if event["player"] == search_seat else spec.opponent_id,
            })
            return
        before = event["scores_before"]
        after = event["scores_after"]
        search_stats = getattr(search, "last_stats", None)
        turn_observer(
            {
                **event,
                "seed": game_seed,
                "game_index": game_index,
                "search_seat": search_seat,
                "agent_id": "search" if event["player"] == search_seat else spec.opponent_id,
                **(
                    {"opponent_decision_provenance": dict(
                        getattr(current_macondo_agent.get("agent"), "last_turn_provenance", {}) or {}
                    )}
                    if event["player"] == macondo_seat
                    else {}
                ),
                "spread_search_before": before[search_seat] - before[macondo_seat],
                "spread_search_after": after[search_seat] - after[macondo_seat],
                **({
                    "search_full_decision_wall_ms": float(search.last_stats.full_decision_wall_ms),
                    "search_native_call_ms": float(search.last_stats.native_search_call_ms),
                    "search_algorithm_elapsed_ms": float(search.last_stats.rollout_elapsed_ms),
                    "search_completed_simulations": int(search.last_stats.simulations),
                    "search_fallback_provenance": {
                        "depth2_trials_fallback_depth1": int(search.last_stats.depth2_trials_fallback_depth1),
                        "exact_endgame_fallback": bool(search.last_stats.exact_endgame_fallback),
                        "bagless_horizon_fallback": bool(search.last_stats.bagless_horizon_fallback),
                        "posterior_fallbacks": int(search.last_stats.posterior_fallbacks),
                        "posterior_fallback_reason": search.last_stats.posterior_fallback_reason,
                    },
                } if event["player"] == search_seat and search_stats is not None else {}),
                **(
                    {
                        "initial_search_rack_fingerprint": initial_search_rack_fingerprint,
                        "initial_opponent_rack_fingerprint": initial_opponent_rack_fingerprint,
                        "initial_remaining_bag_fingerprint": initial_remaining_bag_fingerprint,
                    }
                    if preserve_agent_racks_across_seat_swap
                    else {}
                ),
                **(
                    {"m695_policy_stats": dict(search.last_m695_stats)}
                    if event["player"] == search_seat
                    and getattr(search, "last_m695_stats", None)
                    else {}
                ),
                **(
                    {
                        "search_decision_diagnostics": search.last_decision_diagnostics,
                        "search_decision_trace": (
                            search.last_decision_trace.to_dict()
                            if search.last_decision_trace is not None else None
                        ),
                    }
                    if event["player"] == search_seat and search_decision_diagnostics
                    else {}
                ),
            }
        )

    try:
        play_match(
            game,
            agent_for_turn,
            max_turns=max_turns,
            turn_observer=observe_turn if turn_observer is not None else None,
            rack_capture_player=(
                search_seat
                if turn_observer is not None and turn_observer_capture_search_rack
                else macondo_seat
                if turn_observer is not None and turn_observer_capture_macondo_rack
                else None
            ),
            public_view_capture_player=(
            search_seat
            if turn_observer is not None and turn_observer_capture_search_public_view
            else None
            ),
        )
    finally:
        if siu_client is not None:
            siu_client.close()
    elapsed = time.perf_counter() - started
    score_search = game.scores[search_seat]
    score_macondo = game.scores[macondo_seat]
    row = {
        "seed": game_seed,
        "score_search": score_search,
        "score_opponent": score_macondo,
        "spread_search": score_search - score_macondo,
        "end_reason": game.end_reason,
        "truncated": game.end_reason == "turn_limit",
        "wall_seconds": elapsed,
        "source": spec.opponent_id,
        "lexicon_label": lexicon.name,
        "search_seat": search_seat,
        "macondo_oracle": spec.oracle,
        "macondo_bot_code": spec.bot_code,
    }
    row.update(search_agent_game_diagnostics(search))
    if collect_decision_wall:
        row["mitsake_end_to_end_decision_wall_ms_by_decision"] = mitsake_decision_wall_ms
        row["mitsake_end_to_end_decision_wall_ms_total"] = sum(mitsake_decision_wall_ms)
        row["macondo_end_to_end_decision_wall_ms_by_decision"] = macondo_decision_wall_ms
        row["macondo_end_to_end_decision_wall_ms_total"] = sum(macondo_decision_wall_ms)
    if collect_macondo_bestplay_wall:
        row["macondo_bestplay_wall_ms_by_decision"] = macondo_bestplay_wall_ms
        row["macondo_bestplay_wall_ms_total"] = sum(macondo_bestplay_wall_ms)
        row["macondo_bestplay_context_errors"] = macondo_bestplay_context_errors
    return row


class _EndToEndDecisionWallAgent:
    """Record wall ms around ``choose`` only; inner agent is otherwise unused.

    Macondo timings include subprocess startup, IPC, and parsing. They do not
    measure engine-only BestPlay. Search diagnostics must keep using the
    unwrapped SearchAgent — ``agent_for_turn`` builds a fresh wrapper each turn.
    """

    def __init__(self, agent: object, sink: list[float]) -> None:
        self._agent = agent
        self._sink = sink

    def choose(self, view):  # noqa: ANN001 - agent protocol
        started = time.perf_counter()
        try:
            return self._agent.choose(view)
        finally:
            self._sink.append((time.perf_counter() - started) * 1000.0)

    @property
    def last_turn_provenance(self):
        return getattr(self._agent, "last_turn_provenance", None)


class _MacondoAgent:
    def __init__(
        self,
        game: Game,
        *,
        spec: MacondoOpponentSpec,
        macondo_exe: Path,
        macondo_cwd: Path,
        lua_script: Path | None,
        cgp_bot_exe: Path | None,
        siu_client: MacondoSiuClient | None = None,
        siu_movetime_ms: int = 1000,
        total_decision_deadline_ms: float | None = None,
        siu_seed_base: int = 1,
        bestplay_wall_ms: list[float] | None = None,
        bestplay_context_errors: list[str] | None = None,
    ) -> None:
        self._game = game
        self._spec = spec
        self._macondo_exe = macondo_exe
        self._macondo_cwd = macondo_cwd
        self._lua_script = lua_script
        self._cgp_bot_exe = cgp_bot_exe or cgp_bot_helper_path(macondo_cwd)
        self._siu_client = siu_client
        self._siu_movetime_ms = siu_movetime_ms
        self._total_decision_deadline_ms = total_decision_deadline_ms
        self._siu_seed_base = siu_seed_base
        self._bestplay_wall_ms = bestplay_wall_ms
        self._bestplay_context_errors = bestplay_context_errors
        self.last_turn_provenance = None

    def choose(self, view):  # noqa: ANN001 - agent protocol
        del view
        hard_deadline_at = None
        if self._total_decision_deadline_ms is not None:
            hard_deadline_at = (
                time.perf_counter() + self._total_decision_deadline_ms / 1000.0
            )
        player = self._game.turn
        lex_token = cgp_lexicon_from_game_lexicon(self._game.lexicon.name)
        cgp = game_to_cgp(self._game, on_turn=player, lexicon=lex_token)
        if self._spec.oracle == CGP_BOT_ORACLE:
            player = self._game.turn
            opponent = 1 - player
            bot_code = effective_cgp_bot_code(
                self._spec.bot_code,
                tiles_in_bag=len(self._game.bag),
                cgp_lexicon=lex_token,
                on_turn_rack_size=len(self._game.racks[player]),
                opponent_rack_size=len(self._game.racks[opponent]),
            )
            on_bestplay_metrics = None
            emitted_bestplay: list[float] = []
            emitted_bestplay_ns: list[int] = []
            emitted_errors: list[str] = []
            emitted_details: list[str] = []
            unseen_tiles = len(self._game.bag) + len(self._game.racks[opponent])
            bestplay_mode = (
                "exact_endgame" if unseen_tiles <= 7
                else "preendgame" if unseen_tiles == 8
                else "simming"
            )
            if self._bestplay_wall_ms is not None:
                wall_ms = self._bestplay_wall_ms
                context_errors = self._bestplay_context_errors
                if context_errors is None:
                    raise RuntimeError("bestplay wall collection requires a context-error sink")

                def on_bestplay_metrics(metrics: MacondoBestPlayMetrics) -> None:
                    elapsed_ms = metrics["bestplay_elapsed_ns"] / 1_000_000.0
                    wall_ms.append(elapsed_ms)
                    context_errors.append(metrics["context_error"])
                    emitted_bestplay.append(elapsed_ms)
                    emitted_bestplay_ns.append(metrics["bestplay_elapsed_ns"])
                    emitted_errors.append(metrics["context_error"])
                    emitted_details.append(metrics["details"])

            self.last_turn_provenance = {
                "oracle": self._spec.oracle,
                "configured_bot_code": self._spec.bot_code,
                "effective_bot_code": bot_code,
                "bestplay_mode": bestplay_mode,
                "candidate_count": None,
                "helper_bestplay_elapsed_ms": None,
                "helper_bestplay_elapsed_ns": None,
                "helper_bestplay_metric_emitted": False,
                "helper_context_error": None,
                "helper_bestplay_details": None,
                "decision_status": "started",
                "fallback_reason": None,
            }
            try:
                candidates = macondo_bot_play(
                    cgp,
                    bot_code=bot_code,
                    cgp_bot_exe=self._cgp_bot_exe,
                    macondo_data_dir=self._macondo_cwd,
                    timeout=cgp_bot_timeout_seconds(self._spec),
                    **(
                        {"on_bestplay_metrics": on_bestplay_metrics}
                        if on_bestplay_metrics is not None
                        else {}
                    ),
                )
            except Exception as exc:
                self.last_turn_provenance.update({
                    "decision_status": "error",
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                    **({
                        "helper_returncode": exc.helper_returncode,
                        "helper_stdout_sha256": exc.helper_stdout_sha256,
                        "helper_stderr_sha256": exc.helper_stderr_sha256,
                        "helper_stdout_tail": exc.helper_stdout_tail,
                        "helper_stderr_tail": exc.helper_stderr_tail,
                    } if isinstance(exc, MacondoBestPlayTelemetryError) else {}),
                    "helper_bestplay_elapsed_ms": emitted_bestplay[0] if emitted_bestplay else None,
                    "helper_bestplay_elapsed_ns": emitted_bestplay_ns[0] if emitted_bestplay_ns else None,
                    "helper_bestplay_metric_emitted": bool(emitted_bestplay),
                    "helper_context_error": emitted_errors[0] if emitted_errors else None,
                    "helper_bestplay_details": emitted_details[0] if emitted_details else None,
                    "fallback_reason": "helper_timeout" if isinstance(exc, subprocess.TimeoutExpired) else (
                        "bestplay_context_deadline_no_result"
                        if emitted_errors and emitted_errors[0] == "context deadline exceeded"
                        else "helper_or_telemetry_error"
                    ),
                })
                raise
            self.last_turn_provenance.update({
                "candidate_count": len(candidates),
                "helper_bestplay_elapsed_ms": emitted_bestplay[0] if emitted_bestplay else None,
                "helper_bestplay_elapsed_ns": emitted_bestplay_ns[0] if emitted_bestplay_ns else None,
                "helper_bestplay_metric_emitted": bool(emitted_bestplay),
                "helper_context_error": emitted_errors[0] if emitted_errors else None,
                "helper_bestplay_details": emitted_details[0] if emitted_details else None,
                "decision_cap_status": (
                    "deadline_best_so_far"
                    if emitted_errors and emitted_errors[0] == "context deadline exceeded"
                    else "completed_without_deadline"
                ),
                "decision_status": "completed",
            })
        elif self._spec.oracle == SIU_ORACLE:
            if self._siu_client is None:
                raise RuntimeError("SIU opponent client was not initialized")
            siu_seed = (
                self._siu_seed_base + len(self._game.history) * 0x9E3779B97F4A7C15
            ) & ((1 << 64) - 1)
            result = self._siu_client.search(
                cgp,
                mode="auto",
                movetime_ms=self._siu_movetime_ms,
                seed=siu_seed,
                hard_deadline_at=hard_deadline_at,
                stop_reserve_ms=DEFAULT_EXTERNAL_STOP_RESERVE_MS,
                stop_grace_ms=DEFAULT_EXTERNAL_STOP_GRACE_MS,
            )
            self.last_turn_provenance = {
                "oracle": SIU_ORACLE,
                "configured_bot_code": "auto",
                "effective_bot_code": "auto",
                "candidate_count": 1,
                "siu_bestmove": result.bestmove,
                "siu_elapsed_ms": result.elapsed_ms,
                "siu_movetime_ms": self._siu_movetime_ms,
                "siu_seed": siu_seed,
                "siu_external_stop_requested": result.stop_requested,
                "siu_external_stop_deadline_ms": self._total_decision_deadline_ms,
                "siu_external_stop_reserve_ms": DEFAULT_EXTERNAL_STOP_RESERVE_MS,
                "decision_status": "completed",
            }
            try:
                move = parse_macondo_play_line(
                    self._game.board, result.bestmove, self._game.lexicon
                )
                self.last_turn_provenance["selected_candidate_line"] = result.bestmove
                self.last_turn_provenance["illegal_candidate_count"] = 0
                return move
            except IllegalMove as exc:
                self.last_turn_provenance.update({
                    "decision_status": "illegal_move",
                    "fallback_reason": str(exc),
                })
                raise
        else:
            if self._lua_script is None:
                raise RuntimeError(f"Lua script required for opponent {self._spec.opponent_id}")
            candidates = macondo_hasty_play(
                cgp,
                macondo_exe=self._macondo_exe,
                macondo_cwd=self._macondo_cwd,
                lua_script=self._lua_script,
            )
            self.last_turn_provenance = {
                "oracle": self._spec.oracle,
                "configured_bot_code": self._spec.bot_code,
                "effective_bot_code": self._spec.bot_code,
                "candidate_count": len(candidates),
                "helper_bestplay_elapsed_ms": None,
                "helper_bestplay_elapsed_ns": None,
                "helper_bestplay_metric_emitted": False,
                "helper_context_error": None,
                "fallback_reason": None,
                "decision_status": "completed",
            }
        illegal_candidates = 0
        for play_line in candidates:
            try:
                move = parse_macondo_play_line(self._game.board, play_line, self._game.lexicon)
                self.last_turn_provenance["selected_candidate"] = len(candidates) - illegal_candidates
                self.last_turn_provenance["selected_candidate_line"] = play_line
                self.last_turn_provenance["illegal_candidate_count"] = illegal_candidates
                return move
            except IllegalMove:
                illegal_candidates += 1
                continue
        self.last_turn_provenance["illegal_candidate_count"] = illegal_candidates
        self.last_turn_provenance["fallback_reason"] = "no_legal_candidate_returned_pass"
        return pass_move()
