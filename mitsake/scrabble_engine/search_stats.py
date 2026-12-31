"""Instrumentation for search and move-generation benchmarks."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SearchStats:
    root_legal_moves: int = 0
    candidates: int = 0
    trials: int = 0
    simulations: int = 0
    opponent_reply_generations: int = 0
    root_generations: int = 0
    opponent_reply_max_score_calls: int = 0
    opponent_reply_play_generations: int = 0
    our_counter_generations: int = 0
    rollout_elapsed_ms: float = 0.0
    root_movegen_ms: float = 0.0
    native_search_call_ms: float = 0.0
    full_decision_wall_ms: float = 0.0
    depth2_cap_hit: bool = False
    depth2_effective_cap_ms: float = 0.0
    rollout_depth_used: int = 0
    depth2_cap_meter_elapsed_ms: float = 0.0
    root_movegen_interrupted: bool = False
    immediate_rackout_override: bool = False
    move_stability_rounds: int = 0
    move_stability_leader_changes: int = 0
    move_stability_early_stop: bool = False
    depth2_candidate_visits: list[int] = field(default_factory=list)
    depth2_candidate_root_ids: list[int] = field(default_factory=list)
    depth2_candidate_trial_elapsed_ms: list[list[float]] = field(default_factory=list)
    depth2_candidate_trial_elapsed_ns: list[list[int]] = field(default_factory=list)
    depth2_candidate_mean_values: list[float | None] = field(default_factory=list)
    depth2_selected_candidate_index: int | None = None
    gumbel_pool_ranks: list[int] = field(default_factory=list)
    gumbel_selected_roots: list[int] = field(default_factory=list)
    gumbel_q_ranks: list[float] = field(default_factory=list)
    cvar_active: bool = False
    cvar_eligible_candidates: int = 0
    cvar_mean_fallback: bool = False
    cvar_state_band: int = 0
    cvar_lower_active: bool = False
    cvar_upper_active: bool = False
    imm_backup_active: bool = False
    imm_backup_fallback: bool = False
    imm_backup_candidate_coverage: list[int] = field(default_factory=list)
    imm_backup_legacy_means: list[float] = field(default_factory=list)
    imm_backup_heuristic_means: list[float] = field(default_factory=list)
    imm_backup_mixed_means: list[float] = field(default_factory=list)
    resample_move_attempted: int = 0
    resample_move_accepted: int = 0
    resample_move_unique_before: int = 0
    resample_move_unique_after: int = 0
    resample_move_ess_before: float = 0.0
    resample_move_ess_after: float = 0.0
    resample_move_complete: bool = False
    resample_move_eligible: bool = False
    draw_conditioned_eligible: bool = False
    draw_conditioned_full_update: bool = False
    depth2_bingo_extension_trials: int = 0
    bingo_threat_tests: int = 0
    bingo_threats_found: int = 0
    bingo_threat_extension_trials: int = 0
    bingo_threats_closed: int = 0
    bingo_threat_opponent_bingos: int = 0
    lead_flip_extension_trials: int = 0
    depth2_cross_mask_entries_updated: int = 0
    depth2_movegen_contexts_built: int = 0
    depth2_movegen_contexts_reused: int = 0
    movegen_deadline_interrupted: bool = False
    board_bingo_probabilities: list[float] = field(default_factory=list)
    board_bingo_support_fallbacks: int = 0
    board_bingo_stratum_trials: int = 0
    rave_shared_roots: int = 0
    rave_shared_samples: int = 0
    rave_mean_abs_adjustment: float = 0.0
    parallel_worker_jobs: list[int] = field(default_factory=list)
    parallel_root_visits: list[int] = field(default_factory=list)
    parallel_root_peak_in_flight: int = 0
    rack_point_cv_samples: int = 0
    rack_point_cv_raw_variance: float = 0.0
    rack_point_cv_adjusted_variance: float = 0.0
    rack_point_cv_covariance: float = 0.0
    native_partial_opponent_rack_active: bool = False
    antithetic_pair_count: int = 0
    antithetic_pair_covariance: float = 0.0
    antithetic_pair_correlation: float = 0.0
    full_game_rollouts_completed: int = 0
    full_game_rollouts_incomplete: int = 0
    full_game_rollout_decisions: int = 0
    full_game_rollouts_won: int = 0
    full_game_rollout_spread_sum: float = 0.0
    full_game_rollout_elapsed_ms: float = 0.0
    mccfr_iterations: int = 0
    mccfr_root_strategy: list[float] = field(default_factory=list)
    mccfr_root_entropy: float = 0.0
    mccfr_response_visits: int = 0
    mccfr_information_sets: int = 0
    mccfr_fallback: bool = False
    ismcts_iterations: int = 0
    ismcts_root_visits: list[int] = field(default_factory=list)
    ismcts_root_values: list[float] = field(default_factory=list)
    ismcts_root_entropy: float = 0.0
    ismcts_response_visits: int = 0
    ismcts_response_availability: int = 0
    ismcts_information_sets: int = 0
    ismcts_sampled_rack_worlds: int = 0
    ismcts_fallback: bool = False
    despot_scenarios: int = 0
    despot_observation_branches: int = 0
    despot_merged_scenarios: int = 0
    despot_policy_nodes: int = 0
    despot_selected_policy_size: int = 0
    despot_branch_penalty: float = 0.0
    despot_candidate_coverage: list[int] = field(default_factory=list)
    despot_bound_lower: float = 0.0
    despot_bound_upper: float = 0.0
    despot_bound_gap: float = 0.0
    despot_bound_expansions: int = 0
    despot_bound_updates: int = 0
    despot_bound_prunes: int = 0
    despot_bound_invalid: int = 0
    peg1_preendgame_finalists: int = 0
    peg1_preendgame_worlds_completed: int = 0
    peg1_preendgame_nodes: int = 0
    peg1_preendgame_terminal_leaves: int = 0
    peg1_preendgame_greedy_leaves: int = 0
    peg1_preendgame_fallback: bool = False
    peg1_preendgame_elapsed_ms: float = 0.0
    peg1_preendgame_stage0_ranks: list[int] = field(default_factory=list)
    peg1_iterative_tt_stage0_candidates: int = 0
    peg1_iterative_tt_stage0_worlds_per_candidate: int = 0
    peg1_iterative_tt_probes: int = 0
    peg1_iterative_tt_hits: int = 0
    peg1_iterative_tt_cutoffs: int = 0
    peg1_iterative_tt_cross_world_probes: int = 0
    peg1_iterative_tt_cross_world_hits: int = 0
    peg1_iterative_tt_max_completed_depth: int = 0
    peg1_lmr_reductions: int = 0
    peg1_lmr_researches: int = 0
    peg1_aspiration_fail_low: int = 0
    peg1_aspiration_fail_high: int = 0
    peg1_aspiration_researches: int = 0
    peg1_pvs_scouts: int = 0
    peg1_pvs_researches: int = 0
    peg1_bstar_expansions: int = 0
    peg1_bstar_bound_updates: int = 0
    peg1_bstar_proof_terminations: int = 0
    peg1_bstar_invalid_intervals: int = 0
    depth2_equity_gated: bool = False
    depth2_trials_full: int = 0
    depth2_trials_fallback_depth1: int = 0
    bai_samples_scheduled: int = 0
    bai_samples_folded: int = 0
    bai_trials_full: int = 0
    bai_trials_fallback: int = 0
    bai_stop_reason: str = ""
    root_playout_trials: int = 0
    opponent_legal_moves_total: int = 0
    opponent_legal_moves_max: int = 0
    board_gen_context_lookups: int = 0
    board_gen_context_hits: int = 0
    exact_seconds: float = 0.0
    exact_solves: int = 0
    exact_nodes: int = 0
    exact_endgame_fallback: bool = False
    exact_win_certificate_attempted: bool = False
    exact_win_certificate_completed: bool = False
    exact_win_certificate_nodes: int = 0
    exact_win_certificate_seconds: float = 0.0
    bagless_horizon_calls: int = 0
    bagless_horizon_candidate_count: int = 0
    bagless_horizon_valid_candidates: int = 0
    bagless_horizon_completed_depth: int = 0
    bagless_horizon_nodes: int = 0
    bagless_horizon_value: int | None = None
    bagless_horizon_fallback: bool = False
    bagless_horizon_elapsed_ms: float = 0.0
    terminal_rollout_active: bool = False
    terminal_rollout_candidates: int = 0
    terminal_rollout_worlds_completed: int = 0
    terminal_rollout_selected_index: int | None = None
    terminal_rollout_fallback: bool = False
    terminal_rollout_elapsed_ms: float = 0.0
    bagless_wdl_certification_active: bool = False
    bagless_wdl_certification_attempts: int = 0
    bagless_wdl_certification_completions: int = 0
    bagless_wdl_certification_selected_changed: bool = False
    bagless_wdl_certification_control_category: int | None = None
    bagless_wdl_certification_selected_category: int | None = None
    bagless_wdl_certification_elapsed_ms: float = 0.0
    exact_small_bag_active: bool = False
    exact_small_bag_worlds: int = 0
    exact_small_bag_candidates: int = 0
    exact_small_bag_score_guard_overrides: int = 0
    exact_small_bag_selected_not_equity_top: bool = False
    exact_small_bag_elapsed_ms: float = 0.0
    early_rack_board_trajectory_active: bool = False
    early_rack_board_trajectory_aborted: bool = False
    early_rack_board_trajectory_worlds: int = 0
    early_rack_board_trajectory_candidates: int = 0
    early_rack_board_trajectory_score_guard_overrides: int = 0
    early_rack_board_trajectory_selected_not_equity_top: bool = False
    early_rack_board_trajectory_elapsed_ms: float = 0.0
    early_same_rack_correction_eligible: bool = False
    early_same_rack_correction_active: bool = False
    early_same_rack_correction_aborted: bool = False
    early_same_rack_correction_worlds: int = 0
    early_same_rack_correction_candidates: int = 0
    early_same_rack_correction_score_guard_overrides: int = 0
    early_same_rack_correction_changed_vs_base: bool = False
    early_same_rack_correction_selected_not_equity_top: bool = False
    early_same_rack_correction_elapsed_ms: float = 0.0
    learned_guard_disagreement: bool = False
    learned_guard_override: bool = False
    learned_guard_fallback: bool = False
    learned_guard_probability: float = 0.0
    learned_guard_elapsed_ms: float = 0.0
    counter_exposure_active: bool = False
    counter_exposure_reply_trials: int = 0
    counter_exposure_reply_switches: int = 0
    counter_exposure_root_comparisons: int = 0
    counter_exposure_root_switches: int = 0
    counter_exposure_counter_racks: int = 0
    counter_exposure_elapsed_ms: float = 0.0
    counter_exposure_fallback: bool = False
    bingo_access_eligible: bool = False
    bingo_access_active: bool = False
    bingo_access_fallback: bool = False
    bingo_access_candidates: int = 0
    bingo_access_worlds: int = 0
    bingo_access_draws_per_world: int = 0
    bingo_access_draw_samples: int = 0
    bingo_access_changed_vs_native: bool = False
    bingo_access_selected_not_equity_top: bool = False
    bingo_access_score_guard_overrides: int = 0
    bingo_access_selected_residual: float = 0.0
    bingo_access_elapsed_ms: float = 0.0
    mlmc_eligible: bool = False
    mlmc_active: bool = False
    mlmc_fallback: bool = False
    mlmc_candidates: int = 0
    mlmc_level1_worlds: int = 0
    mlmc_level2_worlds: int = 0
    mlmc_changed_vs_native: bool = False
    mlmc_selected_not_equity_top: bool = False
    mlmc_score_guard_overrides: int = 0
    mlmc_selected_value: float = 0.0
    mlmc_level1_ms: float = 0.0
    mlmc_level2_ms: float = 0.0
    mlmc_elapsed_ms: float = 0.0
    a101_eligible: bool = False
    a101_active: bool = False
    a101_fallback: bool = False
    a101_candidates: int = 0
    a101_changed_vs_native: bool = False
    a101_selected_not_equity_top: bool = False
    a101_score_guard_overrides: int = 0
    a101_selected_model_score: float = 0.0
    a101_elapsed_ms: float = 0.0
    a102_eligible: bool = False
    a102_active: bool = False
    a102_fallback: bool = False
    a102_candidates: int = 0
    a102_changed_vs_native: bool = False
    a102_selected_not_equity_top: bool = False
    a102_score_guard_overrides: int = 0
    a102_selected_model_score: float = 0.0
    a102_elapsed_ms: float = 0.0
    a104_eligible: bool = False
    a104_active: bool = False
    a104_fallback: bool = False
    a104_candidates: int = 0
    a104_changed_vs_native: bool = False
    a104_selected_not_equity_top: bool = False
    a104_score_guard_overrides: int = 0
    a104_selected_model_score: float = 0.0
    a104_elapsed_ms: float = 0.0
    a105_eligible: bool = False
    a105_active: bool = False
    a105_fallback: bool = False
    a105_candidates: int = 0
    a105_changed_vs_native: bool = False
    a105_selected_not_equity_top: bool = False
    a105_score_guard_overrides: int = 0
    a105_selected_model_score: float = 0.0
    a105_elapsed_ms: float = 0.0
    a106_eligible: bool = False
    a106_active: bool = False
    a106_fallback: bool = False
    a106_candidates: int = 0
    a106_changed_vs_native: bool = False
    a106_selected_not_equity_top: bool = False
    a106_score_guard_overrides: int = 0
    a106_selected_model_score: float = 0.0
    a106_elapsed_ms: float = 0.0
    a107_eligible: bool = False
    a107_active: bool = False
    a107_fallback: bool = False
    a107_candidates: int = 0
    a107_changed_vs_native: bool = False
    a107_selected_not_equity_top: bool = False
    a107_score_guard_overrides: int = 0
    a107_selected_model_score: float = 0.0
    a107_elapsed_ms: float = 0.0
    a133_eligible: bool = False
    a133_active: bool = False
    a133_fallback: bool = False
    a133_candidates: int = 0
    a133_changed_vs_native: bool = False
    a133_selected_not_equity_top: bool = False
    a133_score_guard_overrides: int = 0
    a133_selected_model_score: float = 0.0
    a133_elapsed_ms: float = 0.0
    a141_eligible: bool = False
    a141_active: bool = False
    a141_fallback: bool = False
    a141_candidates: int = 0
    a141_changed_vs_native: bool = False
    a141_selected_not_equity_top: bool = False
    a141_score_guard_overrides: int = 0
    a141_selected_model_score: float = 0.0
    a141_elapsed_ms: float = 0.0
    value104_eligible: bool = False
    value104_active: bool = False
    value104_fallback: bool = False
    value104_candidates: int = 0
    value104_changed_vs_native: bool = False
    value104_selected_not_equity_top: bool = False
    value104_score_guard_overrides: int = 0
    value104_selected_model_score: float = 0.0
    value104_elapsed_ms: float = 0.0
    recovery111_eligible: bool = False
    recovery111_active: bool = False
    recovery111_fallback: bool = False
    recovery111_candidates: int = 0
    recovery111_changed_vs_native: bool = False
    recovery111_selected_not_equity_top: bool = False
    recovery111_score_guard_overrides: int = 0
    recovery111_selected_model_score: float = 0.0
    recovery111_elapsed_ms: float = 0.0
    value109_eligible: bool = False
    value109_active: bool = False
    value109_fallback: bool = False
    value109_candidates: int = 0
    value109_changed_vs_native: bool = False
    value109_selected_not_equity_top: bool = False
    value109_score_guard_overrides: int = 0
    value109_selected_model_score: float = 0.0
    value109_elapsed_ms: float = 0.0
    recovery112_eligible: bool = False
    recovery112_active: bool = False
    recovery112_fallback: bool = False
    recovery112_candidates: int = 0
    recovery112_changed_vs_native: bool = False
    recovery112_selected_not_equity_top: bool = False
    recovery112_score_guard_overrides: int = 0
    recovery112_selected_model_score: float = 0.0
    recovery112_elapsed_ms: float = 0.0
    g01_eligible: bool = False
    g01_active: bool = False
    g01_fallback: bool = False
    g01_other_available: bool = False
    g01_distinct_boards: int = 0
    g01_switched: bool = False
    g01_incumbent_reply_mean: float = 0.0
    g01_selected_reply_mean: float = 0.0
    g01_improvement: float = 0.0
    g01_shrunk_improvement: float = 0.0
    g01_rack_draws: int = 0
    g01_elapsed_ms: float = 0.0
    g01_opening_eligible: bool = False
    g01_opening_switched: bool = False
    g01_subsequent_eligible: bool = False
    g01_subsequent_switched: bool = False
    a103_eligible: bool = False
    a103_active: bool = False
    a103_fallback: bool = False
    a103_candidates: int = 0
    a103_changed_vs_native: bool = False
    a103_selected_value: float = 0.0
    a103_elapsed_ms: float = 0.0
    posterior_updates: int = 0
    posterior_particles: int = 0
    posterior_effective_sample_size: float = 0.0
    posterior_choice_survivors: int = 0
    posterior_sampling_seconds: float = 0.0
    decision_deadline_overrun_ms: float = 0.0
    posterior_fallbacks: int = 0
    posterior_resampling_events: int = 0
    posterior_history_length: int = 0
    posterior_valid_particles: int = 0
    posterior_proposal_normalizer: float = 0.0
    posterior_fallback_reason: str | None = None
    root_gen_seconds: float = 0.0
    sampling_seconds: float = 0.0
    reply_seconds: float = 0.0
    sample_draws: int = 0
    wall_seconds: float = 0.0

    def replies_per_second(self) -> float | None:
        if self.wall_seconds <= 0:
            return None
        return self.opponent_reply_generations / self.wall_seconds

    @property
    def completed_trials(self) -> int:
        """Return completed rollout trials, including depth-1 fallbacks.

        ``simulations`` retains its configured-product meaning on the native
        depth-2 path for compatibility with existing experiment artifacts.
        """
        if self.rollout_depth_used == 2:
            return self.depth2_trials_full + self.depth2_trials_fallback_depth1
        return self.simulations

    def to_dict(self) -> dict:
        rps = self.replies_per_second()
        return {
            "root_legal_moves": self.root_legal_moves,
            "candidates": self.candidates,
            "trials": self.trials,
            "simulations": self.simulations,
            "completed_trials": self.completed_trials,
            "opponent_reply_generations": self.opponent_reply_generations,
            "root_generations": self.root_generations,
            "opponent_reply_max_score_calls": self.opponent_reply_max_score_calls,
            "opponent_reply_play_generations": self.opponent_reply_play_generations,
            "our_counter_generations": self.our_counter_generations,
            "rollout_elapsed_ms": round(self.rollout_elapsed_ms, 3),
            "root_movegen_ms": round(self.root_movegen_ms, 3),
            "native_search_call_ms": round(self.native_search_call_ms, 3),
            "full_decision_wall_ms": round(self.full_decision_wall_ms, 3),
            "depth2_cap_hit": self.depth2_cap_hit,
            "depth2_effective_cap_ms": round(self.depth2_effective_cap_ms, 3),
            "rollout_depth_used": self.rollout_depth_used,
            "depth2_cap_meter_elapsed_ms": round(self.depth2_cap_meter_elapsed_ms, 3),
            "root_movegen_interrupted": self.root_movegen_interrupted,
            "immediate_rackout_override": self.immediate_rackout_override,
            "move_stability_rounds": self.move_stability_rounds,
            "move_stability_leader_changes": self.move_stability_leader_changes,
            "move_stability_early_stop": self.move_stability_early_stop,
            "depth2_candidate_visits": list(self.depth2_candidate_visits),
            "depth2_candidate_trial_elapsed_ms": [list(values) for values in self.depth2_candidate_trial_elapsed_ms],
            "depth2_candidate_trial_elapsed_ns": [list(values) for values in self.depth2_candidate_trial_elapsed_ns],
            "gumbel_pool_ranks": list(self.gumbel_pool_ranks),
            "gumbel_selected_roots": list(self.gumbel_selected_roots),
            "gumbel_q_ranks": list(self.gumbel_q_ranks),
            "cvar_active": self.cvar_active,
            "cvar_eligible_candidates": self.cvar_eligible_candidates,
            "cvar_mean_fallback": self.cvar_mean_fallback,
            "cvar_state_band": self.cvar_state_band,
            "cvar_lower_active": self.cvar_lower_active,
            "cvar_upper_active": self.cvar_upper_active,
            "imm_backup_active": self.imm_backup_active,
            "imm_backup_fallback": self.imm_backup_fallback,
            "imm_backup_candidate_coverage": list(self.imm_backup_candidate_coverage),
            "imm_backup_legacy_means": [round(value, 3) for value in self.imm_backup_legacy_means],
            "imm_backup_heuristic_means": [round(value, 3) for value in self.imm_backup_heuristic_means],
            "imm_backup_mixed_means": [round(value, 3) for value in self.imm_backup_mixed_means],
            "depth2_bingo_extension_trials": self.depth2_bingo_extension_trials,
            "bingo_threat_tests": self.bingo_threat_tests,
            "bingo_threats_found": self.bingo_threats_found,
            "bingo_threat_extension_trials": self.bingo_threat_extension_trials,
            "bingo_threats_closed": self.bingo_threats_closed,
            "bingo_threat_opponent_bingos": self.bingo_threat_opponent_bingos,
            "lead_flip_extension_trials": self.lead_flip_extension_trials,
            "depth2_movegen_contexts_built": self.depth2_movegen_contexts_built,
            "depth2_movegen_contexts_reused": self.depth2_movegen_contexts_reused,
            "movegen_deadline_interrupted": self.movegen_deadline_interrupted,
            "board_bingo_probabilities": list(self.board_bingo_probabilities),
            "board_bingo_support_fallbacks": self.board_bingo_support_fallbacks,
            "board_bingo_stratum_trials": self.board_bingo_stratum_trials,
            "rave_shared_roots": self.rave_shared_roots,
            "rave_shared_samples": self.rave_shared_samples,
            "rave_mean_abs_adjustment": round(self.rave_mean_abs_adjustment, 6),
            "parallel_worker_jobs": list(self.parallel_worker_jobs),
            "parallel_root_visits": list(self.parallel_root_visits),
            "parallel_root_peak_in_flight": self.parallel_root_peak_in_flight,
            "rack_point_cv_samples": self.rack_point_cv_samples,
            "rack_point_cv_raw_variance": round(self.rack_point_cv_raw_variance, 6),
            "rack_point_cv_adjusted_variance": round(self.rack_point_cv_adjusted_variance, 6),
            "rack_point_cv_covariance": round(self.rack_point_cv_covariance, 6),
            "antithetic_pair_count": self.antithetic_pair_count,
            "antithetic_pair_covariance": round(self.antithetic_pair_covariance, 6),
            "antithetic_pair_correlation": round(self.antithetic_pair_correlation, 6),
            "full_game_rollouts_completed": self.full_game_rollouts_completed,
            "full_game_rollouts_incomplete": self.full_game_rollouts_incomplete,
            "full_game_rollout_decisions": self.full_game_rollout_decisions,
            "full_game_rollouts_won": self.full_game_rollouts_won,
            "full_game_rollout_mean_spread": (
                round(self.full_game_rollout_spread_sum / self.full_game_rollouts_completed, 3)
                if self.full_game_rollouts_completed else None
            ),
            "full_game_rollout_elapsed_ms": round(self.full_game_rollout_elapsed_ms, 3),
            "mccfr_iterations": self.mccfr_iterations,
            "mccfr_root_strategy": [round(value, 6) for value in self.mccfr_root_strategy],
            "mccfr_root_entropy": round(self.mccfr_root_entropy, 6),
            "mccfr_response_visits": self.mccfr_response_visits,
            "mccfr_information_sets": self.mccfr_information_sets,
            "mccfr_fallback": self.mccfr_fallback,
            "ismcts_iterations": self.ismcts_iterations,
            "ismcts_root_visits": list(self.ismcts_root_visits),
            "ismcts_root_values": [round(value, 3) for value in self.ismcts_root_values],
            "ismcts_root_entropy": round(self.ismcts_root_entropy, 6),
            "ismcts_response_visits": self.ismcts_response_visits,
            "ismcts_response_availability": self.ismcts_response_availability,
            "ismcts_information_sets": self.ismcts_information_sets,
            "ismcts_sampled_rack_worlds": self.ismcts_sampled_rack_worlds,
            "ismcts_fallback": self.ismcts_fallback,
            "despot_scenarios": self.despot_scenarios,
            "despot_observation_branches": self.despot_observation_branches,
            "despot_merged_scenarios": self.despot_merged_scenarios,
            "despot_policy_nodes": self.despot_policy_nodes,
            "despot_selected_policy_size": self.despot_selected_policy_size,
            "despot_branch_penalty": round(self.despot_branch_penalty, 3),
            "despot_candidate_coverage": list(self.despot_candidate_coverage),
            "despot_bound_lower": round(self.despot_bound_lower, 3),
            "despot_bound_upper": round(self.despot_bound_upper, 3),
            "despot_bound_gap": round(self.despot_bound_gap, 3),
            "despot_bound_expansions": self.despot_bound_expansions,
            "despot_bound_updates": self.despot_bound_updates,
            "despot_bound_prunes": self.despot_bound_prunes,
            "despot_bound_invalid": self.despot_bound_invalid,
            "peg1_preendgame_finalists": self.peg1_preendgame_finalists,
            "peg1_preendgame_worlds_completed": self.peg1_preendgame_worlds_completed,
            "peg1_preendgame_nodes": self.peg1_preendgame_nodes,
            "peg1_preendgame_terminal_leaves": self.peg1_preendgame_terminal_leaves,
            "peg1_preendgame_greedy_leaves": self.peg1_preendgame_greedy_leaves,
            "peg1_preendgame_fallback": self.peg1_preendgame_fallback,
            "peg1_preendgame_elapsed_ms": round(self.peg1_preendgame_elapsed_ms, 3),
            "peg1_preendgame_stage0_ranks": list(self.peg1_preendgame_stage0_ranks),
            "peg1_iterative_tt_stage0_candidates": self.peg1_iterative_tt_stage0_candidates,
            "peg1_iterative_tt_stage0_worlds_per_candidate": self.peg1_iterative_tt_stage0_worlds_per_candidate,
            "peg1_iterative_tt_probes": self.peg1_iterative_tt_probes,
            "peg1_iterative_tt_hits": self.peg1_iterative_tt_hits,
            "peg1_iterative_tt_cutoffs": self.peg1_iterative_tt_cutoffs,
            "peg1_iterative_tt_max_completed_depth": self.peg1_iterative_tt_max_completed_depth,
            "peg1_lmr_reductions": self.peg1_lmr_reductions,
            "peg1_lmr_researches": self.peg1_lmr_researches,
            "peg1_aspiration_fail_low": self.peg1_aspiration_fail_low,
            "peg1_aspiration_fail_high": self.peg1_aspiration_fail_high,
            "peg1_aspiration_researches": self.peg1_aspiration_researches,
            "peg1_pvs_scouts": self.peg1_pvs_scouts,
            "peg1_pvs_researches": self.peg1_pvs_researches,
            "peg1_bstar_expansions": self.peg1_bstar_expansions,
            "peg1_bstar_bound_updates": self.peg1_bstar_bound_updates,
            "peg1_bstar_proof_terminations": self.peg1_bstar_proof_terminations,
            "peg1_bstar_invalid_intervals": self.peg1_bstar_invalid_intervals,
            "depth2_equity_gated": self.depth2_equity_gated,
            "depth2_trials_full": self.depth2_trials_full,
            "depth2_trials_fallback_depth1": self.depth2_trials_fallback_depth1,
            "root_playout_trials": self.root_playout_trials,
            "opponent_legal_moves_total": self.opponent_legal_moves_total,
            "opponent_legal_moves_max": self.opponent_legal_moves_max,
            "board_gen_context_lookups": self.board_gen_context_lookups,
            "board_gen_context_hits": self.board_gen_context_hits,
            "exact_seconds": round(self.exact_seconds, 6),
            "exact_solves": self.exact_solves,
            "exact_nodes": self.exact_nodes,
            "exact_endgame_fallback": self.exact_endgame_fallback,
            "exact_win_certificate_attempted": self.exact_win_certificate_attempted,
            "exact_win_certificate_completed": self.exact_win_certificate_completed,
            "exact_win_certificate_nodes": self.exact_win_certificate_nodes,
            "exact_win_certificate_seconds": round(self.exact_win_certificate_seconds, 6),
            "terminal_rollout_active": self.terminal_rollout_active,
            "terminal_rollout_candidates": self.terminal_rollout_candidates,
            "terminal_rollout_worlds_completed": self.terminal_rollout_worlds_completed,
            "terminal_rollout_selected_index": self.terminal_rollout_selected_index,
            "terminal_rollout_fallback": self.terminal_rollout_fallback,
            "terminal_rollout_elapsed_ms": round(self.terminal_rollout_elapsed_ms, 3),
            "bagless_wdl_certification_active": self.bagless_wdl_certification_active,
            "bagless_wdl_certification_attempts": self.bagless_wdl_certification_attempts,
            "bagless_wdl_certification_completions": self.bagless_wdl_certification_completions,
            "bagless_wdl_certification_selected_changed": self.bagless_wdl_certification_selected_changed,
            "bagless_wdl_certification_control_category": self.bagless_wdl_certification_control_category,
            "bagless_wdl_certification_selected_category": self.bagless_wdl_certification_selected_category,
            "bagless_wdl_certification_elapsed_ms": round(self.bagless_wdl_certification_elapsed_ms, 3),
            "exact_small_bag_active": self.exact_small_bag_active,
            "exact_small_bag_worlds": self.exact_small_bag_worlds,
            "exact_small_bag_candidates": self.exact_small_bag_candidates,
            "exact_small_bag_score_guard_overrides": self.exact_small_bag_score_guard_overrides,
            "exact_small_bag_selected_not_equity_top": self.exact_small_bag_selected_not_equity_top,
            "exact_small_bag_elapsed_ms": round(self.exact_small_bag_elapsed_ms, 3),
            "early_rack_board_trajectory_active": self.early_rack_board_trajectory_active,
            "early_rack_board_trajectory_aborted": self.early_rack_board_trajectory_aborted,
            "early_rack_board_trajectory_worlds": self.early_rack_board_trajectory_worlds,
            "early_rack_board_trajectory_candidates": self.early_rack_board_trajectory_candidates,
            "early_rack_board_trajectory_score_guard_overrides": self.early_rack_board_trajectory_score_guard_overrides,
            "early_rack_board_trajectory_selected_not_equity_top": self.early_rack_board_trajectory_selected_not_equity_top,
            "early_rack_board_trajectory_elapsed_ms": round(self.early_rack_board_trajectory_elapsed_ms, 3),
            "early_same_rack_correction_eligible": self.early_same_rack_correction_eligible,
            "early_same_rack_correction_active": self.early_same_rack_correction_active,
            "early_same_rack_correction_aborted": self.early_same_rack_correction_aborted,
            "early_same_rack_correction_worlds": self.early_same_rack_correction_worlds,
            "early_same_rack_correction_candidates": self.early_same_rack_correction_candidates,
            "early_same_rack_correction_score_guard_overrides": self.early_same_rack_correction_score_guard_overrides,
            "early_same_rack_correction_changed_vs_base": self.early_same_rack_correction_changed_vs_base,
            "early_same_rack_correction_selected_not_equity_top": self.early_same_rack_correction_selected_not_equity_top,
            "early_same_rack_correction_elapsed_ms": round(self.early_same_rack_correction_elapsed_ms, 3),
            "learned_guard_disagreement": self.learned_guard_disagreement,
            "learned_guard_override": self.learned_guard_override,
            "learned_guard_fallback": self.learned_guard_fallback,
            "learned_guard_probability": round(self.learned_guard_probability, 6),
            "learned_guard_elapsed_ms": round(self.learned_guard_elapsed_ms, 3),
            "counter_exposure_active": self.counter_exposure_active,
            "counter_exposure_reply_trials": self.counter_exposure_reply_trials,
            "counter_exposure_reply_switches": self.counter_exposure_reply_switches,
            "counter_exposure_root_comparisons": self.counter_exposure_root_comparisons,
            "counter_exposure_root_switches": self.counter_exposure_root_switches,
            "counter_exposure_counter_racks": self.counter_exposure_counter_racks,
            "counter_exposure_elapsed_ms": round(self.counter_exposure_elapsed_ms, 3),
            "counter_exposure_fallback": self.counter_exposure_fallback,
            "bingo_access_eligible": self.bingo_access_eligible,
            "bingo_access_active": self.bingo_access_active,
            "bingo_access_fallback": self.bingo_access_fallback,
            "bingo_access_candidates": self.bingo_access_candidates,
            "bingo_access_worlds": self.bingo_access_worlds,
            "bingo_access_draws_per_world": self.bingo_access_draws_per_world,
            "bingo_access_draw_samples": self.bingo_access_draw_samples,
            "bingo_access_changed_vs_native": self.bingo_access_changed_vs_native,
            "bingo_access_selected_not_equity_top": self.bingo_access_selected_not_equity_top,
            "bingo_access_score_guard_overrides": self.bingo_access_score_guard_overrides,
            "bingo_access_selected_residual": round(self.bingo_access_selected_residual, 6),
            "bingo_access_elapsed_ms": round(self.bingo_access_elapsed_ms, 3),
            "mlmc_eligible": self.mlmc_eligible,
            "mlmc_active": self.mlmc_active,
            "mlmc_fallback": self.mlmc_fallback,
            "mlmc_candidates": self.mlmc_candidates,
            "mlmc_level1_worlds": self.mlmc_level1_worlds,
            "mlmc_level2_worlds": self.mlmc_level2_worlds,
            "mlmc_changed_vs_native": self.mlmc_changed_vs_native,
            "mlmc_selected_not_equity_top": self.mlmc_selected_not_equity_top,
            "mlmc_score_guard_overrides": self.mlmc_score_guard_overrides,
            "mlmc_selected_value": round(self.mlmc_selected_value, 6),
            "mlmc_level1_ms": round(self.mlmc_level1_ms, 3),
            "mlmc_level2_ms": round(self.mlmc_level2_ms, 3),
            "mlmc_elapsed_ms": round(self.mlmc_elapsed_ms, 3),
            "a101_eligible": self.a101_eligible,
            "a101_active": self.a101_active,
            "a101_fallback": self.a101_fallback,
            "a101_candidates": self.a101_candidates,
            "a101_changed_vs_native": self.a101_changed_vs_native,
            "a101_selected_not_equity_top": self.a101_selected_not_equity_top,
            "a101_score_guard_overrides": self.a101_score_guard_overrides,
            "a101_selected_model_score": round(self.a101_selected_model_score, 6),
            "a101_elapsed_ms": round(self.a101_elapsed_ms, 3),
            "a102_eligible": self.a102_eligible,
            "a102_active": self.a102_active,
            "a102_fallback": self.a102_fallback,
            "a102_candidates": self.a102_candidates,
            "a102_changed_vs_native": self.a102_changed_vs_native,
            "a102_selected_not_equity_top": self.a102_selected_not_equity_top,
            "a102_score_guard_overrides": self.a102_score_guard_overrides,
            "a102_selected_model_score": round(self.a102_selected_model_score, 6),
            "a102_elapsed_ms": round(self.a102_elapsed_ms, 3),
            "a104_eligible": self.a104_eligible,
            "a104_active": self.a104_active,
            "a104_fallback": self.a104_fallback,
            "a104_candidates": self.a104_candidates,
            "a104_changed_vs_native": self.a104_changed_vs_native,
            "a104_selected_not_equity_top": self.a104_selected_not_equity_top,
            "a104_score_guard_overrides": self.a104_score_guard_overrides,
            "a104_selected_model_score": round(self.a104_selected_model_score, 6),
            "a104_elapsed_ms": round(self.a104_elapsed_ms, 3),
            "a105_eligible": self.a105_eligible,
            "a105_active": self.a105_active,
            "a105_fallback": self.a105_fallback,
            "a105_candidates": self.a105_candidates,
            "a105_changed_vs_native": self.a105_changed_vs_native,
            "a105_selected_not_equity_top": self.a105_selected_not_equity_top,
            "a105_score_guard_overrides": self.a105_score_guard_overrides,
            "a105_selected_model_score": round(self.a105_selected_model_score, 6),
            "a105_elapsed_ms": round(self.a105_elapsed_ms, 3),
            "a106_eligible": self.a106_eligible,
            "a106_active": self.a106_active,
            "a106_fallback": self.a106_fallback,
            "a106_candidates": self.a106_candidates,
            "a106_changed_vs_native": self.a106_changed_vs_native,
            "a106_selected_not_equity_top": self.a106_selected_not_equity_top,
            "a106_score_guard_overrides": self.a106_score_guard_overrides,
            "a106_selected_model_score": round(self.a106_selected_model_score, 6),
            "a106_elapsed_ms": round(self.a106_elapsed_ms, 3),
            "a107_eligible": self.a107_eligible,
            "a107_active": self.a107_active,
            "a107_fallback": self.a107_fallback,
            "a107_candidates": self.a107_candidates,
            "a107_changed_vs_native": self.a107_changed_vs_native,
            "a107_selected_not_equity_top": self.a107_selected_not_equity_top,
            "a107_score_guard_overrides": self.a107_score_guard_overrides,
            "a107_selected_model_score": round(self.a107_selected_model_score, 6),
            "a107_elapsed_ms": round(self.a107_elapsed_ms, 3),
            "a133_eligible": self.a133_eligible,
            "a133_active": self.a133_active,
            "a133_fallback": self.a133_fallback,
            "a133_candidates": self.a133_candidates,
            "a133_changed_vs_native": self.a133_changed_vs_native,
            "a133_selected_not_equity_top": self.a133_selected_not_equity_top,
            "a133_score_guard_overrides": self.a133_score_guard_overrides,
            "a133_selected_model_score": round(self.a133_selected_model_score, 6),
            "a133_elapsed_ms": round(self.a133_elapsed_ms, 3),
            "a141_eligible": self.a141_eligible,
            "a141_active": self.a141_active,
            "a141_fallback": self.a141_fallback,
            "a141_candidates": self.a141_candidates,
            "a141_changed_vs_native": self.a141_changed_vs_native,
            "a141_selected_not_equity_top": self.a141_selected_not_equity_top,
            "a141_score_guard_overrides": self.a141_score_guard_overrides,
            "a141_selected_model_score": round(self.a141_selected_model_score, 6),
            "a141_elapsed_ms": round(self.a141_elapsed_ms, 3),
            "value104_eligible": self.value104_eligible,
            "value104_active": self.value104_active,
            "value104_fallback": self.value104_fallback,
            "value104_candidates": self.value104_candidates,
            "value104_changed_vs_native": self.value104_changed_vs_native,
            "value104_selected_not_equity_top": self.value104_selected_not_equity_top,
            "value104_score_guard_overrides": self.value104_score_guard_overrides,
            "value104_selected_model_score": round(self.value104_selected_model_score, 6),
            "value104_elapsed_ms": round(self.value104_elapsed_ms, 3),
            "recovery111_eligible": self.recovery111_eligible,
            "recovery111_active": self.recovery111_active,
            "recovery111_fallback": self.recovery111_fallback,
            "recovery111_candidates": self.recovery111_candidates,
            "recovery111_changed_vs_native": self.recovery111_changed_vs_native,
            "recovery111_selected_not_equity_top": self.recovery111_selected_not_equity_top,
            "recovery111_score_guard_overrides": self.recovery111_score_guard_overrides,
            "recovery111_selected_model_score": round(self.recovery111_selected_model_score, 6),
            "recovery111_elapsed_ms": round(self.recovery111_elapsed_ms, 3),
            "value109_eligible": self.value109_eligible,
            "value109_active": self.value109_active,
            "value109_fallback": self.value109_fallback,
            "value109_candidates": self.value109_candidates,
            "value109_changed_vs_native": self.value109_changed_vs_native,
            "value109_selected_not_equity_top": self.value109_selected_not_equity_top,
            "value109_score_guard_overrides": self.value109_score_guard_overrides,
            "value109_selected_model_score": round(self.value109_selected_model_score, 6),
            "value109_elapsed_ms": round(self.value109_elapsed_ms, 3),
            "recovery112_eligible": self.recovery112_eligible,
            "recovery112_active": self.recovery112_active,
            "recovery112_fallback": self.recovery112_fallback,
            "recovery112_candidates": self.recovery112_candidates,
            "recovery112_changed_vs_native": self.recovery112_changed_vs_native,
            "recovery112_selected_not_equity_top": self.recovery112_selected_not_equity_top,
            "recovery112_score_guard_overrides": self.recovery112_score_guard_overrides,
            "recovery112_selected_model_score": round(self.recovery112_selected_model_score, 6),
            "recovery112_elapsed_ms": round(self.recovery112_elapsed_ms, 3),
            "g01_eligible": self.g01_eligible,
            "g01_active": self.g01_active,
            "g01_fallback": self.g01_fallback,
            "g01_other_available": self.g01_other_available,
            "g01_distinct_boards": self.g01_distinct_boards,
            "g01_switched": self.g01_switched,
            "g01_incumbent_reply_mean": round(self.g01_incumbent_reply_mean, 6),
            "g01_selected_reply_mean": round(self.g01_selected_reply_mean, 6),
            "g01_improvement": round(self.g01_improvement, 6),
            "g01_shrunk_improvement": round(self.g01_shrunk_improvement, 6),
            "g01_rack_draws": self.g01_rack_draws,
            "g01_elapsed_ms": round(self.g01_elapsed_ms, 3),
            "g01_opening_eligible": self.g01_opening_eligible,
            "g01_opening_switched": self.g01_opening_switched,
            "g01_subsequent_eligible": self.g01_subsequent_eligible,
            "g01_subsequent_switched": self.g01_subsequent_switched,
            "a103_eligible": self.a103_eligible,
            "a103_active": self.a103_active,
            "a103_fallback": self.a103_fallback,
            "a103_candidates": self.a103_candidates,
            "a103_changed_vs_native": self.a103_changed_vs_native,
            "a103_selected_value": round(self.a103_selected_value, 6),
            "a103_elapsed_ms": round(self.a103_elapsed_ms, 3),
            "posterior_updates": self.posterior_updates,
            "posterior_particles": self.posterior_particles,
            "posterior_effective_sample_size": round(self.posterior_effective_sample_size, 4),
            "posterior_choice_survivors": self.posterior_choice_survivors,
            "posterior_sampling_seconds": round(self.posterior_sampling_seconds, 6),
            "decision_deadline_overrun_ms": round(self.decision_deadline_overrun_ms, 3),
            "posterior_fallbacks": self.posterior_fallbacks,
            "posterior_resampling_events": self.posterior_resampling_events,
            "posterior_history_length": self.posterior_history_length,
            "posterior_valid_particles": self.posterior_valid_particles,
            "posterior_proposal_normalizer": self.posterior_proposal_normalizer,
            "posterior_fallback_reason": self.posterior_fallback_reason,
            "root_gen_seconds": round(self.root_gen_seconds, 6),
            "sampling_seconds": round(self.sampling_seconds, 6),
            "reply_seconds": round(self.reply_seconds, 6),
            "sample_draws": self.sample_draws,
            "wall_seconds": round(self.wall_seconds, 6),
            "opponent_reply_generations_per_second": round(rps, 3) if rps is not None else None,
        }


@dataclass
class MoveGenStats:
    calls: int = 0
    legal_moves_total: int = 0
    wall_seconds: float = 0.0

    def to_dict(self) -> dict:
        return {
            "calls": self.calls,
            "legal_moves_total": self.legal_moves_total,
            "wall_seconds": round(self.wall_seconds, 6),
            "mean_moves_per_call": (
                round(self.legal_moves_total / self.calls, 2) if self.calls else None
            ),
        }
