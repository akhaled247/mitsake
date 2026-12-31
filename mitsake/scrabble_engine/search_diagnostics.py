"""Aggregate SearchAgent telemetry for bench JSON (EX-043 / M-71)."""

from __future__ import annotations

from typing import Any

from .agents import SearchAgent


def search_agent_game_diagnostics(agent: SearchAgent) -> dict[str, Any]:
    """Per-game search-side counters after ``play_search_vs_macondo``."""
    decisions = int(agent.decision_index)
    cap_hits = int(agent.cumulative_depth2_cap_hits)
    rollout_ms = float(getattr(agent, "cumulative_rollout_elapsed_ms", 0.0))
    effective_caps = [round(float(value), 3) for value in agent.cumulative_effective_caps_ms]
    board_prob_rows = agent.cumulative_board_bingo_probabilities
    board_prob_sums: list[float] = []
    board_prob_counts: list[int] = []
    for probabilities in board_prob_rows:
        for index, probability in enumerate(probabilities):
            if len(board_prob_sums) <= index:
                board_prob_sums.append(0.0)
                board_prob_counts.append(0)
            board_prob_sums[index] += float(probability)
            board_prob_counts[index] += 1
    return {
        "search_decisions": decisions,
        "terminal_rollout_decisions": int(
            getattr(agent, "cumulative_terminal_rollout_decisions", 0)
        ),
        "terminal_rollout_worlds_completed": int(
            getattr(agent, "cumulative_terminal_rollout_worlds_completed", 0)
        ),
        "terminal_rollout_fallbacks": int(
            getattr(agent, "cumulative_terminal_rollout_fallback_count", 0)
        ),
        "terminal_rollout_elapsed_ms": round(
            float(getattr(agent, "cumulative_terminal_rollout_elapsed_ms", 0.0)), 3
        ),
        "bagless_wdl_certification_decisions": int(
            getattr(agent, "cumulative_bagless_wdl_certification_decisions", 0)
        ),
        "bagless_wdl_certification_attempts": int(
            getattr(agent, "cumulative_bagless_wdl_certification_attempts", 0)
        ),
        "bagless_wdl_certification_completions": int(
            getattr(agent, "cumulative_bagless_wdl_certification_completions", 0)
        ),
        "bagless_wdl_certification_changed": int(
            getattr(agent, "cumulative_bagless_wdl_certification_changed", 0)
        ),
        "bagless_wdl_certification_elapsed_ms": round(
            float(
                getattr(
                    agent, "cumulative_bagless_wdl_certification_elapsed_ms", 0.0
                )
            ),
            3,
        ),
        "exact_small_bag_decisions": int(
            getattr(agent, "cumulative_exact_small_bag_decisions", 0)
        ),
        "exact_small_bag_worlds": int(
            getattr(agent, "cumulative_exact_small_bag_worlds", 0)
        ),
        "exact_small_bag_candidates": int(
            getattr(agent, "cumulative_exact_small_bag_candidates", 0)
        ),
        "exact_small_bag_score_guard_overrides": int(
            getattr(agent, "cumulative_exact_small_bag_score_guard_overrides", 0)
        ),
        "exact_small_bag_selected_not_equity_top": int(
            getattr(agent, "cumulative_exact_small_bag_selected_not_equity_top", 0)
        ),
        "exact_small_bag_elapsed_ms": round(
            float(getattr(agent, "cumulative_exact_small_bag_elapsed_ms", 0.0)), 3
        ),
        "early_rack_board_trajectory_decisions": int(
            getattr(agent, "cumulative_early_rack_board_trajectory_decisions", 0)
        ),
        "early_rack_board_trajectory_aborted": int(
            getattr(agent, "cumulative_early_rack_board_trajectory_aborted", 0)
        ),
        "early_rack_board_trajectory_worlds": int(
            getattr(agent, "cumulative_early_rack_board_trajectory_worlds", 0)
        ),
        "early_rack_board_trajectory_candidates": int(
            getattr(agent, "cumulative_early_rack_board_trajectory_candidates", 0)
        ),
        "early_rack_board_trajectory_score_guard_overrides": int(
            getattr(
                agent,
                "cumulative_early_rack_board_trajectory_score_guard_overrides",
                0,
            )
        ),
        "early_rack_board_trajectory_selected_not_equity_top": int(
            getattr(
                agent,
                "cumulative_early_rack_board_trajectory_selected_not_equity_top",
                0,
            )
        ),
        "early_rack_board_trajectory_elapsed_ms": round(
            float(
                getattr(
                    agent, "cumulative_early_rack_board_trajectory_elapsed_ms", 0.0
                )
            ),
            3,
        ),
        "early_same_rack_correction_eligible": int(
            getattr(agent, "cumulative_early_same_rack_correction_eligible", 0)
        ),
        "early_same_rack_correction_active": int(
            getattr(agent, "cumulative_early_same_rack_correction_active", 0)
        ),
        "early_same_rack_correction_aborted": int(
            getattr(agent, "cumulative_early_same_rack_correction_aborted", 0)
        ),
        "early_same_rack_correction_worlds": int(
            getattr(agent, "cumulative_early_same_rack_correction_worlds", 0)
        ),
        "early_same_rack_correction_candidates": int(
            getattr(agent, "cumulative_early_same_rack_correction_candidates", 0)
        ),
        "early_same_rack_correction_score_guard_overrides": int(
            getattr(
                agent,
                "cumulative_early_same_rack_correction_score_guard_overrides",
                0,
            )
        ),
        "early_same_rack_correction_changed_vs_base": int(
            getattr(agent, "cumulative_early_same_rack_correction_changed_vs_base", 0)
        ),
        "early_same_rack_correction_selected_not_equity_top": int(
            getattr(
                agent,
                "cumulative_early_same_rack_correction_selected_not_equity_top",
                0,
            )
        ),
        "early_same_rack_correction_elapsed_ms": round(
            float(
                getattr(
                    agent, "cumulative_early_same_rack_correction_elapsed_ms", 0.0
                )
            ),
            3,
        ),
        "learned_guard_disagreements": int(
            getattr(agent, "cumulative_learned_guard_disagreements", 0)
        ),
        "learned_guard_overrides": int(
            getattr(agent, "cumulative_learned_guard_overrides", 0)
        ),
        "learned_guard_fallbacks": int(
            getattr(agent, "cumulative_learned_guard_fallbacks", 0)
        ),
        "learned_guard_elapsed_ms": round(
            float(getattr(agent, "cumulative_learned_guard_elapsed_ms", 0.0)), 3
        ),
        "counter_exposure_active_decisions": int(
            getattr(agent, "cumulative_counter_exposure_active_decisions", 0)
        ),
        "counter_exposure_reply_trials": int(
            getattr(agent, "cumulative_counter_exposure_reply_trials", 0)
        ),
        "counter_exposure_reply_switches": int(
            getattr(agent, "cumulative_counter_exposure_reply_switches", 0)
        ),
        "counter_exposure_root_comparisons": int(
            getattr(agent, "cumulative_counter_exposure_root_comparisons", 0)
        ),
        "counter_exposure_root_switches": int(
            getattr(agent, "cumulative_counter_exposure_root_switches", 0)
        ),
        "counter_exposure_counter_racks": int(
            getattr(agent, "cumulative_counter_exposure_counter_racks", 0)
        ),
        "counter_exposure_elapsed_ms": round(
            float(getattr(agent, "cumulative_counter_exposure_elapsed_ms", 0.0)),
            3,
        ),
        "counter_exposure_fallbacks": int(
            getattr(agent, "cumulative_counter_exposure_fallbacks", 0)
        ),
        "bingo_access_eligible": int(
            getattr(agent, "cumulative_bingo_access_eligible", 0)
        ),
        "bingo_access_active": int(
            getattr(agent, "cumulative_bingo_access_active", 0)
        ),
        "bingo_access_fallbacks": int(
            getattr(agent, "cumulative_bingo_access_fallbacks", 0)
        ),
        "bingo_access_candidates": int(
            getattr(agent, "cumulative_bingo_access_candidates", 0)
        ),
        "bingo_access_instances": int(
            getattr(agent, "cumulative_bingo_access_instances", 0)
        ),
        "bingo_access_worlds": int(
            getattr(agent, "cumulative_bingo_access_worlds", 0)
        ),
        "bingo_access_draws_per_world": int(
            getattr(agent, "cumulative_bingo_access_draws_per_world", 0)
        ),
        "bingo_access_draw_samples": int(
            getattr(agent, "cumulative_bingo_access_draw_samples", 0)
        ),
        "bingo_access_changed_vs_native": int(
            getattr(agent, "cumulative_bingo_access_changed_vs_native", 0)
        ),
        "bingo_access_selected_not_equity_top": int(
            getattr(agent, "cumulative_bingo_access_selected_not_equity_top", 0)
        ),
        "bingo_access_score_guard_overrides": int(
            getattr(agent, "cumulative_bingo_access_score_guard_overrides", 0)
        ),
        "bingo_access_selected_residual_sum": round(
            float(
                getattr(
                    agent, "cumulative_bingo_access_selected_residual_sum", 0.0
                )
            ),
            6,
        ),
        "bingo_access_elapsed_ms": round(
            float(getattr(agent, "cumulative_bingo_access_elapsed_ms", 0.0)), 3
        ),
        "realized_bingos": int(getattr(agent, "cumulative_realized_bingos", 0)),
        "mlmc_eligible": int(getattr(agent, "cumulative_mlmc_eligible", 0)),
        "mlmc_active": int(getattr(agent, "cumulative_mlmc_active", 0)),
        "mlmc_fallbacks": int(getattr(agent, "cumulative_mlmc_fallbacks", 0)),
        "mlmc_candidates": int(getattr(agent, "cumulative_mlmc_candidates", 0)),
        "mlmc_instances": int(getattr(agent, "cumulative_mlmc_instances", 0)),
        "mlmc_level1_worlds": int(
            getattr(agent, "cumulative_mlmc_level1_worlds", 0)
        ),
        "mlmc_level2_worlds": int(
            getattr(agent, "cumulative_mlmc_level2_worlds", 0)
        ),
        "mlmc_changed_vs_native": int(
            getattr(agent, "cumulative_mlmc_changed_vs_native", 0)
        ),
        "mlmc_selected_not_equity_top": int(
            getattr(agent, "cumulative_mlmc_selected_not_equity_top", 0)
        ),
        "mlmc_score_guard_overrides": int(
            getattr(agent, "cumulative_mlmc_score_guard_overrides", 0)
        ),
        "mlmc_selected_value_sum": round(
            float(getattr(agent, "cumulative_mlmc_selected_value_sum", 0.0)), 6
        ),
        "mlmc_level1_ms": round(
            float(getattr(agent, "cumulative_mlmc_level1_ms", 0.0)), 3
        ),
        "mlmc_level2_ms": round(
            float(getattr(agent, "cumulative_mlmc_level2_ms", 0.0)), 3
        ),
        "mlmc_elapsed_ms": round(
            float(getattr(agent, "cumulative_mlmc_elapsed_ms", 0.0)), 3
        ),
        "a101_eligible": int(getattr(agent, "cumulative_a101_eligible", 0)),
        "a101_active": int(getattr(agent, "cumulative_a101_active", 0)),
        "a101_fallbacks": int(getattr(agent, "cumulative_a101_fallbacks", 0)),
        "a101_candidates": int(getattr(agent, "cumulative_a101_candidates", 0)),
        "a101_changed_vs_native": int(
            getattr(agent, "cumulative_a101_changed_vs_native", 0)
        ),
        "a101_selected_not_equity_top": int(
            getattr(agent, "cumulative_a101_selected_not_equity_top", 0)
        ),
        "a101_score_guard_overrides": int(
            getattr(agent, "cumulative_a101_score_guard_overrides", 0)
        ),
        "a101_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_a101_selected_model_score_sum", 0.0)),
            6,
        ),
        "a101_elapsed_ms": round(
            float(getattr(agent, "cumulative_a101_elapsed_ms", 0.0)), 3
        ),
        "a102_eligible": int(getattr(agent, "cumulative_a102_eligible", 0)),
        "a102_active": int(getattr(agent, "cumulative_a102_active", 0)),
        "a102_fallbacks": int(getattr(agent, "cumulative_a102_fallbacks", 0)),
        "a102_candidates": int(getattr(agent, "cumulative_a102_candidates", 0)),
        "a102_changed_vs_native": int(
            getattr(agent, "cumulative_a102_changed_vs_native", 0)
        ),
        "a102_selected_not_equity_top": int(
            getattr(agent, "cumulative_a102_selected_not_equity_top", 0)
        ),
        "a102_score_guard_overrides": int(
            getattr(agent, "cumulative_a102_score_guard_overrides", 0)
        ),
        "a102_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_a102_selected_model_score_sum", 0.0)),
            6,
        ),
        "a102_elapsed_ms": round(
            float(getattr(agent, "cumulative_a102_elapsed_ms", 0.0)), 3
        ),
        "a104_eligible": int(getattr(agent, "cumulative_a104_eligible", 0)),
        "a104_active": int(getattr(agent, "cumulative_a104_active", 0)),
        "a104_fallbacks": int(getattr(agent, "cumulative_a104_fallbacks", 0)),
        "a104_candidates": int(getattr(agent, "cumulative_a104_candidates", 0)),
        "a104_changed_vs_native": int(
            getattr(agent, "cumulative_a104_changed_vs_native", 0)
        ),
        "a104_selected_not_equity_top": int(
            getattr(agent, "cumulative_a104_selected_not_equity_top", 0)
        ),
        "a104_score_guard_overrides": int(
            getattr(agent, "cumulative_a104_score_guard_overrides", 0)
        ),
        "a104_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_a104_selected_model_score_sum", 0.0)),
            6,
        ),
        "a104_elapsed_ms": round(
            float(getattr(agent, "cumulative_a104_elapsed_ms", 0.0)), 3
        ),
        "a105_eligible": int(getattr(agent, "cumulative_a105_eligible", 0)),
        "a105_active": int(getattr(agent, "cumulative_a105_active", 0)),
        "a105_fallbacks": int(getattr(agent, "cumulative_a105_fallbacks", 0)),
        "a105_candidates": int(getattr(agent, "cumulative_a105_candidates", 0)),
        "a105_changed_vs_native": int(
            getattr(agent, "cumulative_a105_changed_vs_native", 0)
        ),
        "a105_selected_not_equity_top": int(
            getattr(agent, "cumulative_a105_selected_not_equity_top", 0)
        ),
        "a105_score_guard_overrides": int(
            getattr(agent, "cumulative_a105_score_guard_overrides", 0)
        ),
        "a105_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_a105_selected_model_score_sum", 0.0)),
            6,
        ),
        "a105_elapsed_ms": round(
            float(getattr(agent, "cumulative_a105_elapsed_ms", 0.0)), 3
        ),
        "a106_eligible": int(getattr(agent, "cumulative_a106_eligible", 0)),
        "a106_active": int(getattr(agent, "cumulative_a106_active", 0)),
        "a106_fallbacks": int(getattr(agent, "cumulative_a106_fallbacks", 0)),
        "a106_candidates": int(getattr(agent, "cumulative_a106_candidates", 0)),
        "a106_changed_vs_native": int(
            getattr(agent, "cumulative_a106_changed_vs_native", 0)
        ),
        "a106_selected_not_equity_top": int(
            getattr(agent, "cumulative_a106_selected_not_equity_top", 0)
        ),
        "a106_score_guard_overrides": int(
            getattr(agent, "cumulative_a106_score_guard_overrides", 0)
        ),
        "a106_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_a106_selected_model_score_sum", 0.0)),
            6,
        ),
        "a106_elapsed_ms": round(
            float(getattr(agent, "cumulative_a106_elapsed_ms", 0.0)), 3
        ),
        "a107_eligible": int(getattr(agent, "cumulative_a107_eligible", 0)),
        "a107_active": int(getattr(agent, "cumulative_a107_active", 0)),
        "a107_fallbacks": int(getattr(agent, "cumulative_a107_fallbacks", 0)),
        "a107_candidates": int(getattr(agent, "cumulative_a107_candidates", 0)),
        "a107_changed_vs_native": int(
            getattr(agent, "cumulative_a107_changed_vs_native", 0)
        ),
        "a107_selected_not_equity_top": int(
            getattr(agent, "cumulative_a107_selected_not_equity_top", 0)
        ),
        "a107_score_guard_overrides": int(
            getattr(agent, "cumulative_a107_score_guard_overrides", 0)
        ),
        "a107_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_a107_selected_model_score_sum", 0.0)),
            6,
        ),
        "a107_elapsed_ms": round(
            float(getattr(agent, "cumulative_a107_elapsed_ms", 0.0)), 3
        ),
        "a133_eligible": int(getattr(agent, "cumulative_a133_eligible", 0)),
        "a133_active": int(getattr(agent, "cumulative_a133_active", 0)),
        "a133_fallbacks": int(getattr(agent, "cumulative_a133_fallbacks", 0)),
        "a133_candidates": int(getattr(agent, "cumulative_a133_candidates", 0)),
        "a133_changed_vs_native": int(
            getattr(agent, "cumulative_a133_changed_vs_native", 0)
        ),
        "a133_selected_not_equity_top": int(
            getattr(agent, "cumulative_a133_selected_not_equity_top", 0)
        ),
        "a133_score_guard_overrides": int(
            getattr(agent, "cumulative_a133_score_guard_overrides", 0)
        ),
        "a133_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_a133_selected_model_score_sum", 0.0)),
            6,
        ),
        "a133_elapsed_ms": round(
            float(getattr(agent, "cumulative_a133_elapsed_ms", 0.0)), 3
        ),
        "a141_eligible": int(getattr(agent, "cumulative_a141_eligible", 0)),
        "a141_active": int(getattr(agent, "cumulative_a141_active", 0)),
        "a141_fallbacks": int(getattr(agent, "cumulative_a141_fallbacks", 0)),
        "a141_candidates": int(getattr(agent, "cumulative_a141_candidates", 0)),
        "a141_changed_vs_native": int(
            getattr(agent, "cumulative_a141_changed_vs_native", 0)
        ),
        "a141_selected_not_equity_top": int(
            getattr(agent, "cumulative_a141_selected_not_equity_top", 0)
        ),
        "a141_score_guard_overrides": int(
            getattr(agent, "cumulative_a141_score_guard_overrides", 0)
        ),
        "a141_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_a141_selected_model_score_sum", 0.0)),
            6,
        ),
        "a141_elapsed_ms": round(
            float(getattr(agent, "cumulative_a141_elapsed_ms", 0.0)), 3
        ),
        "value104_eligible": int(getattr(agent, "cumulative_value104_eligible", 0)),
        "value104_active": int(getattr(agent, "cumulative_value104_active", 0)),
        "value104_fallbacks": int(getattr(agent, "cumulative_value104_fallbacks", 0)),
        "value104_candidates": int(getattr(agent, "cumulative_value104_candidates", 0)),
        "value104_changed_vs_native": int(
            getattr(agent, "cumulative_value104_changed_vs_native", 0)
        ),
        "value104_selected_not_equity_top": int(
            getattr(agent, "cumulative_value104_selected_not_equity_top", 0)
        ),
        "value104_score_guard_overrides": int(
            getattr(agent, "cumulative_value104_score_guard_overrides", 0)
        ),
        "value104_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_value104_selected_model_score_sum", 0.0)),
            6,
        ),
        "value104_elapsed_ms": round(
            float(getattr(agent, "cumulative_value104_elapsed_ms", 0.0)), 3
        ),
        "recovery111_eligible": int(getattr(agent, "cumulative_recovery111_eligible", 0)),
        "recovery111_active": int(getattr(agent, "cumulative_recovery111_active", 0)),
        "recovery111_fallbacks": int(getattr(agent, "cumulative_recovery111_fallbacks", 0)),
        "recovery111_candidates": int(getattr(agent, "cumulative_recovery111_candidates", 0)),
        "recovery111_changed_vs_native": int(
            getattr(agent, "cumulative_recovery111_changed_vs_native", 0)
        ),
        "recovery111_selected_not_equity_top": int(
            getattr(agent, "cumulative_recovery111_selected_not_equity_top", 0)
        ),
        "recovery111_score_guard_overrides": int(
            getattr(agent, "cumulative_recovery111_score_guard_overrides", 0)
        ),
        "recovery111_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_recovery111_selected_model_score_sum", 0.0)),
            6,
        ),
        "recovery111_elapsed_ms": round(
            float(getattr(agent, "cumulative_recovery111_elapsed_ms", 0.0)), 3
        ),
        "value109_eligible": int(getattr(agent, "cumulative_value109_eligible", 0)),
        "value109_active": int(getattr(agent, "cumulative_value109_active", 0)),
        "value109_fallbacks": int(getattr(agent, "cumulative_value109_fallbacks", 0)),
        "value109_candidates": int(getattr(agent, "cumulative_value109_candidates", 0)),
        "value109_changed_vs_native": int(
            getattr(agent, "cumulative_value109_changed_vs_native", 0)
        ),
        "value109_selected_not_equity_top": int(
            getattr(agent, "cumulative_value109_selected_not_equity_top", 0)
        ),
        "value109_score_guard_overrides": int(
            getattr(agent, "cumulative_value109_score_guard_overrides", 0)
        ),
        "value109_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_value109_selected_model_score_sum", 0.0)),
            6,
        ),
        "value109_elapsed_ms": round(
            float(getattr(agent, "cumulative_value109_elapsed_ms", 0.0)), 3
        ),
        "recovery112_eligible": int(getattr(agent, "cumulative_recovery112_eligible", 0)),
        "recovery112_active": int(getattr(agent, "cumulative_recovery112_active", 0)),
        "recovery112_fallbacks": int(getattr(agent, "cumulative_recovery112_fallbacks", 0)),
        "recovery112_candidates": int(getattr(agent, "cumulative_recovery112_candidates", 0)),
        "recovery112_changed_vs_native": int(
            getattr(agent, "cumulative_recovery112_changed_vs_native", 0)
        ),
        "recovery112_selected_not_equity_top": int(
            getattr(agent, "cumulative_recovery112_selected_not_equity_top", 0)
        ),
        "recovery112_score_guard_overrides": int(
            getattr(agent, "cumulative_recovery112_score_guard_overrides", 0)
        ),
        "recovery112_selected_model_score_sum": round(
            float(getattr(agent, "cumulative_recovery112_selected_model_score_sum", 0.0)),
            6,
        ),
        "recovery112_elapsed_ms": round(
            float(getattr(agent, "cumulative_recovery112_elapsed_ms", 0.0)), 3
        ),
        "g01_eligible": int(getattr(agent, "cumulative_g01_eligible", 0)),
        "g01_active": int(getattr(agent, "cumulative_g01_active", 0)),
        "g01_fallbacks": int(getattr(agent, "cumulative_g01_fallbacks", 0)),
        "g01_other_available": int(
            getattr(agent, "cumulative_g01_other_available", 0)
        ),
        "g01_distinct_boards": int(
            getattr(agent, "cumulative_g01_distinct_boards", 0)
        ),
        "g01_switched": int(getattr(agent, "cumulative_g01_switched", 0)),
        "g01_incumbent_reply_mean_sum": round(
            float(getattr(agent, "cumulative_g01_incumbent_reply_mean_sum", 0.0)),
            6,
        ),
        "g01_selected_reply_mean_sum": round(
            float(getattr(agent, "cumulative_g01_selected_reply_mean_sum", 0.0)),
            6,
        ),
        "g01_improvement_sum": round(
            float(getattr(agent, "cumulative_g01_improvement_sum", 0.0)), 6
        ),
        "g01_shrunk_improvement_sum": round(
            float(getattr(agent, "cumulative_g01_shrunk_improvement_sum", 0.0)),
            6,
        ),
        "g01_rack_draws": int(getattr(agent, "cumulative_g01_rack_draws", 0)),
        "g01_elapsed_ms": round(
            float(getattr(agent, "cumulative_g01_elapsed_ms", 0.0)), 3
        ),
        "g01_opening_eligible": int(
            getattr(agent, "cumulative_g01_opening_eligible", 0)
        ),
        "g01_opening_switched": int(
            getattr(agent, "cumulative_g01_opening_switched", 0)
        ),
        "g01_subsequent_eligible": int(
            getattr(agent, "cumulative_g01_subsequent_eligible", 0)
        ),
        "g01_subsequent_switched": int(
            getattr(agent, "cumulative_g01_subsequent_switched", 0)
        ),
        "rollout_depths_by_decision": list(getattr(agent, "cumulative_rollout_depths", [])),
        "phase_posterior_t3_calls": int(getattr(agent, "cumulative_phase_posterior_t3", 0)),
        "phase_posterior_t6_calls": int(getattr(agent, "cumulative_phase_posterior_t6", 0)),
        "depth2_cap_hits": cap_hits,
        "depth2_cap_hit_fraction": round(cap_hits / decisions, 4) if decisions else None,
        "cvar_active_decisions": int(agent.cumulative_cvar_active_decisions),
        "cvar_eligible_candidates": int(agent.cumulative_cvar_eligible_candidates),
        "cvar_mean_fallback_decisions": int(agent.cumulative_cvar_mean_fallback_decisions),
        "cvar_state_band_decisions": dict(agent.cumulative_cvar_state_bands),
        "cvar_lower_active_decisions": int(agent.cumulative_cvar_lower_active_decisions),
        "cvar_upper_active_decisions": int(agent.cumulative_cvar_upper_active_decisions),
        "cvar_candidate_samples": (
            list(agent.cumulative_depth2_candidate_visits)
            if agent.depth2_objective in ("cvar25", "margin_cvar25") else []
        ),
        "imm_backup_active_decisions": int(agent.cumulative_imm_backup_active_decisions),
        "imm_backup_fallback_decisions": int(agent.cumulative_imm_backup_fallback_decisions),
        "imm_backup_candidate_coverage": list(agent.cumulative_imm_backup_candidate_coverage),
        "imm_backup_legacy_means_sum": list(agent.cumulative_imm_backup_legacy_sums),
        "imm_backup_heuristic_means_sum": list(agent.cumulative_imm_backup_heuristic_sums),
        "imm_backup_mixed_means_sum": list(agent.cumulative_imm_backup_mixed_sums),
        "imm_backup_channel_decisions": int(agent.cumulative_imm_backup_channel_decisions),
        "depth2_trials_full": int(agent.cumulative_depth2_trials_full),
        "depth2_trials_fallback_depth1": int(agent.cumulative_depth2_trials_fallback_depth1),
        "move_stability_rounds": int(agent.cumulative_move_stability_rounds),
        "move_stability_leader_changes": int(agent.cumulative_move_stability_leader_changes),
        "move_stability_early_stops": int(agent.cumulative_move_stability_early_stops),
        "game_time_bank_initial_ms": (
            round(agent.game_time_bank.initial_ms, 3) if agent.game_time_bank is not None else None
        ),
        "game_time_bank_remaining_ms": (
            round(agent.game_time_bank.remaining_ms, 3) if agent.game_time_bank is not None else None
        ),
        "game_time_bank_transfer_credit_ms": (
            round(agent.game_time_bank.transfer_credit_ms, 3) if agent.game_time_bank is not None else None
        ),
        "game_time_bank_spent_ms": (
            round(agent.game_time_bank.spent_ms, 3) if agent.game_time_bank is not None else None
        ),
        "game_time_bank_overrun_ms": (
            round(agent.game_time_bank.overrun_ms, 3) if agent.game_time_bank is not None else None
        ),
        "game_time_bank_decision_overruns_ms": (
            [round(value, 3) for value in agent.game_time_bank.decision_overruns_ms]
            if agent.game_time_bank is not None else None
        ),
        "game_time_bank_assigned_caps_ms": (
            [round(value, 3) for value in agent.game_time_bank.assigned_caps_ms]
            if agent.game_time_bank is not None else None
        ),
        "game_time_bank_assigned_trial_budgets": (
            list(agent.game_time_bank.assigned_trial_budgets)
            if agent.game_time_bank is not None else None
        ),
        "depth2_bingo_extension_trials": int(agent.cumulative_bingo_extension_trials),
        "bingo_threat_tests_total": int(agent.cumulative_bingo_threat_tests),
        "bingo_threats_found_total": int(agent.cumulative_bingo_threats_found),
        "bingo_threat_extension_trials_total": int(agent.cumulative_bingo_threat_extension_trials),
        "bingo_threats_closed_total": int(agent.cumulative_bingo_threats_closed),
        "bingo_threat_opponent_bingos_total": int(agent.cumulative_bingo_threat_opponent_bingos),
        "lead_flip_extension_trials_total": int(agent.cumulative_lead_flip_extension_trials),
        "depth2_cross_mask_entries_updated": int(agent.cumulative_cross_mask_entries_updated),
        "depth2_movegen_contexts_built": int(agent.cumulative_movegen_contexts_built),
        "depth2_movegen_contexts_reused": int(agent.cumulative_movegen_contexts_reused),
        "movegen_deadline_interruptions": int(
            agent.cumulative_movegen_deadline_interruptions
        ),
        "peg1_preendgame_finalists": int(agent.cumulative_peg1_preendgame_finalists),
        "peg1_preendgame_worlds_completed": int(agent.cumulative_peg1_preendgame_worlds_completed),
        "peg1_preendgame_nodes": int(agent.cumulative_peg1_preendgame_nodes),
        "peg1_preendgame_terminal_leaves": int(agent.cumulative_peg1_preendgame_terminal_leaves),
        "peg1_preendgame_greedy_leaves": int(agent.cumulative_peg1_preendgame_greedy_leaves),
        "peg1_preendgame_fallbacks": int(agent.cumulative_peg1_preendgame_fallbacks),
        "peg1_preendgame_elapsed_ms": round(agent.cumulative_peg1_preendgame_elapsed_ms, 3),
        "peg1_preendgame_stage0_ranks": list(agent.cumulative_peg1_preendgame_stage0_ranks),
        "peg1_iterative_tt_stage0_candidates": int(agent.cumulative_peg1_iterative_tt_stage0_candidates),
        "peg1_iterative_tt_stage0_worlds_per_candidate": int(agent.cumulative_peg1_iterative_tt_stage0_worlds_per_candidate),
        "peg1_iterative_tt_probes": int(agent.cumulative_peg1_iterative_tt_probes),
        "peg1_iterative_tt_hits": int(agent.cumulative_peg1_iterative_tt_hits),
        "peg1_iterative_tt_cutoffs": int(agent.cumulative_peg1_iterative_tt_cutoffs),
        "peg1_iterative_tt_cross_world_probes": int(agent.cumulative_peg1_iterative_tt_cross_world_probes),
        "peg1_iterative_tt_cross_world_hits": int(agent.cumulative_peg1_iterative_tt_cross_world_hits),
        "peg1_iterative_tt_max_completed_depth": int(agent.cumulative_peg1_iterative_tt_max_completed_depth),
        "peg1_lmr_reductions": int(agent.cumulative_peg1_lmr_reductions),
        "peg1_lmr_researches": int(agent.cumulative_peg1_lmr_researches),
        "peg1_aspiration_fail_low": int(agent.cumulative_peg1_aspiration_fail_low),
        "peg1_aspiration_fail_high": int(agent.cumulative_peg1_aspiration_fail_high),
        "peg1_aspiration_researches": int(agent.cumulative_peg1_aspiration_researches),
        "peg1_pvs_scouts": int(agent.cumulative_peg1_pvs_scouts),
        "peg1_pvs_researches": int(agent.cumulative_peg1_pvs_researches),
        "peg1_bstar_expansions": int(agent.cumulative_peg1_bstar_expansions),
        "peg1_bstar_bound_updates": int(agent.cumulative_peg1_bstar_bound_updates),
        "peg1_bstar_proof_terminations": int(agent.cumulative_peg1_bstar_proof_terminations),
        "peg1_bstar_invalid_intervals": int(agent.cumulative_peg1_bstar_invalid_intervals),
        "depth2_candidate_visits": list(agent.cumulative_depth2_candidate_visits),
        "depth2_decision_budget_records": list(agent.depth2_decision_budget_records),
        "gumbel_policy_decisions": int(agent.cumulative_gumbel_policy_decisions),
        "gumbel_selected_root_rank_counts": list(agent.cumulative_gumbel_selected_roots),
        "gumbel_q_rank_sums": [round(value, 6) for value in agent.cumulative_gumbel_q_rank_sums],
        "depth2_active_roots_max": int(agent.max_depth2_active_roots),
        "board_bingo_candidate_probability_mean": [
            round(value / board_prob_counts[index], 6)
            for index, value in enumerate(board_prob_sums)
        ],
        "board_bingo_candidate_probabilities_by_decision": board_prob_rows,
        "board_bingo_support_fallbacks": int(agent.cumulative_board_bingo_support_fallbacks),
        "board_bingo_stratum_trials": int(agent.cumulative_board_bingo_stratum_trials),
        "rave_shared_roots": int(agent.cumulative_rave_shared_roots),
        "rave_shared_samples": int(agent.cumulative_rave_shared_samples),
        "rave_mean_abs_adjustment": (
            round(agent.cumulative_rave_adjustment_sum / agent.cumulative_rave_adjustment_decisions, 6)
            if agent.cumulative_rave_adjustment_decisions else 0.0
        ),
        "parallel_worker_jobs": list(agent.cumulative_parallel_worker_jobs),
        "root_gen_seconds_total": round(sum(agent.cumulative_root_gen_seconds_by_decision), 6),
        "root_gen_seconds_by_decision": list(agent.cumulative_root_gen_seconds_by_decision),
        "root_movegen_ms_by_decision": list(agent.cumulative_root_movegen_ms_by_decision),
        "native_search_call_ms_by_decision": list(
            agent.cumulative_native_search_call_ms_by_decision
        ),
        "full_decision_wall_ms_by_decision": list(
            agent.cumulative_full_decision_wall_ms_by_decision
        ),
        "parallel_jobs_completed": sum(agent.cumulative_parallel_worker_jobs),
        "parallel_root_visits": list(agent.cumulative_parallel_root_visits),
        "parallel_root_peak_in_flight": int(agent.cumulative_parallel_root_peak_in_flight),
        "rack_point_cv_samples": int(agent.cumulative_rack_point_cv_samples),
        "rack_point_cv_raw_variance": round(agent.cumulative_rack_point_cv_raw_variance_weighted / agent.cumulative_rack_point_cv_samples, 6) if agent.cumulative_rack_point_cv_samples else 0.0,
        "rack_point_cv_adjusted_variance": round(agent.cumulative_rack_point_cv_adjusted_variance_weighted / agent.cumulative_rack_point_cv_samples, 6) if agent.cumulative_rack_point_cv_samples else 0.0,
        "rack_point_cv_covariance": round(agent.cumulative_rack_point_cv_covariance_weighted / agent.cumulative_rack_point_cv_samples, 6) if agent.cumulative_rack_point_cv_samples else 0.0,
        "rack_point_cv_variance_ratio": round(agent.cumulative_rack_point_cv_adjusted_variance_weighted / agent.cumulative_rack_point_cv_raw_variance_weighted, 6) if agent.cumulative_rack_point_cv_raw_variance_weighted > 0 else None,
        "antithetic_pair_count": int(agent.cumulative_antithetic_pair_count),
        "antithetic_pair_decisions": int(agent.cumulative_antithetic_pair_decisions),
        "antithetic_pair_covariance": (
            round(agent.cumulative_antithetic_covariance_sum / agent.cumulative_antithetic_pair_decisions, 6)
            if agent.cumulative_antithetic_pair_decisions else 0.0
        ),
        "antithetic_pair_correlation": (
            round(agent.cumulative_antithetic_correlation_sum / agent.cumulative_antithetic_pair_decisions, 6)
            if agent.cumulative_antithetic_pair_decisions else 0.0
        ),
        "full_game_rollouts_completed": int(agent.cumulative_full_game_rollouts_completed),
        "full_game_rollouts_incomplete": int(agent.cumulative_full_game_rollouts_incomplete),
        "full_game_rollout_decisions": int(agent.cumulative_full_game_rollout_decisions),
        "full_game_rollouts_won": int(agent.cumulative_full_game_rollouts_won),
        "full_game_rollout_mean_spread": (
            round(agent.cumulative_full_game_rollout_spread_sum / agent.cumulative_full_game_rollouts_completed, 3)
            if agent.cumulative_full_game_rollouts_completed else None
        ),
        "full_game_rollout_elapsed_ms": round(agent.cumulative_full_game_rollout_elapsed_ms, 3),
        "mccfr_iterations_total": int(agent.cumulative_mccfr_iterations),
        "mccfr_response_visits_total": int(agent.cumulative_mccfr_response_visits),
        "mccfr_information_sets_total": int(agent.cumulative_mccfr_information_sets),
        "mccfr_strategy_decisions": int(agent.cumulative_mccfr_strategy_decisions),
        "mccfr_information_sets_mean": round(
            agent.cumulative_mccfr_information_sets / agent.cumulative_mccfr_strategy_decisions, 3
        ) if agent.cumulative_mccfr_strategy_decisions else 0.0,
        "mccfr_information_set_coverage_fraction": round(
            agent.cumulative_mccfr_information_sets / (48 * agent.cumulative_mccfr_strategy_decisions), 4
        ) if agent.cumulative_mccfr_strategy_decisions else 0.0,
        "mccfr_fallback_decisions": int(agent.cumulative_mccfr_fallback_decisions),
        "mccfr_root_entropy_mean": round(
            agent.cumulative_mccfr_entropy_sum / agent.cumulative_mccfr_strategy_decisions, 6
        ) if agent.cumulative_mccfr_strategy_decisions else 0.0,
        "mccfr_root_strategy_mean": [
            round(value / agent.cumulative_mccfr_strategy_decisions, 6)
            for value in agent.cumulative_mccfr_strategy_probabilities
        ] if agent.cumulative_mccfr_strategy_decisions else [],
        "ismcts_iterations_total": int(agent.cumulative_ismcts_iterations),
        "ismcts_response_visits_total": int(agent.cumulative_ismcts_response_visits),
        "ismcts_response_availability_total": int(agent.cumulative_ismcts_response_availability),
        "ismcts_information_sets_total": int(agent.cumulative_ismcts_information_sets),
        "ismcts_sampled_rack_worlds_total": int(agent.cumulative_ismcts_sampled_rack_worlds),
        "ismcts_fallback_decisions": int(agent.cumulative_ismcts_fallback_decisions),
        "ismcts_strategy_decisions": int(agent.cumulative_ismcts_strategy_decisions),
        "ismcts_root_entropy_mean": round(
            agent.cumulative_ismcts_entropy_sum / agent.cumulative_ismcts_strategy_decisions, 6
        ) if agent.cumulative_ismcts_strategy_decisions else 0.0,
        "ismcts_root_visits_total": list(agent.cumulative_ismcts_root_visits),
        "ismcts_root_values_sum": [round(value, 3) for value in agent.cumulative_ismcts_root_value_sums],
        "despot_scenarios": int(agent.cumulative_despot_scenarios),
        "despot_observation_branches": int(agent.cumulative_despot_observation_branches),
        "despot_merged_scenarios": int(agent.cumulative_despot_merged_scenarios),
        "despot_policy_nodes": int(agent.cumulative_despot_policy_nodes),
        "despot_selected_policy_size": int(agent.cumulative_despot_selected_policy_size),
        "despot_branch_penalty": round(agent.cumulative_despot_branch_penalty, 3),
        "despot_candidate_coverage": list(agent.cumulative_despot_candidate_coverage),
        "despot_bound_expansions_total": int(agent.cumulative_despot_bound_expansions),
        "despot_bound_updates_total": int(agent.cumulative_despot_bound_updates),
        "despot_bound_prunes_total": int(agent.cumulative_despot_bound_prunes),
        "despot_bound_invalid_total": int(agent.cumulative_despot_bound_invalid),
        "despot_bound_lower_mean": round(agent.cumulative_despot_bound_lower_sum / agent.cumulative_despot_bound_decisions, 3) if agent.cumulative_despot_bound_decisions else None,
        "despot_bound_upper_mean": round(agent.cumulative_despot_bound_upper_sum / agent.cumulative_despot_bound_decisions, 3) if agent.cumulative_despot_bound_decisions else None,
        "despot_bound_gap_mean": round(agent.cumulative_despot_bound_gap_sum / agent.cumulative_despot_bound_decisions, 3) if agent.cumulative_despot_bound_decisions else None,
        "despot_fidelity_decisions": int(agent.cumulative_despot_fidelity_decisions),
        "despot_policy_decisions": int(agent.cumulative_despot_policy_decisions),
        "root_playout_trials": int(agent.root_playout_trials),
        "search_rollout_elapsed_ms": round(rollout_ms, 3),
        "mean_search_ms_per_decision": round(rollout_ms / decisions, 3) if decisions else None,
        "effective_cap_ms_values": effective_caps,
        "exact_endgame_solves": int(agent.cumulative_exact_endgame_solves),
        "exact_endgame_nodes": int(agent.cumulative_exact_endgame_nodes),
        "exact_endgame_seconds": round(agent.cumulative_exact_endgame_seconds, 6),
        "exact_endgame_win_certificate_attempts": int(
            getattr(agent, "cumulative_exact_endgame_win_certificate_attempts", 0)
        ),
        "exact_endgame_win_certificate_solves": int(
            getattr(agent, "cumulative_exact_endgame_win_certificate_solves", 0)
        ),
        "exact_endgame_win_certificate_nodes": int(
            getattr(agent, "cumulative_exact_endgame_win_certificate_nodes", 0)
        ),
        "exact_endgame_win_certificate_seconds": round(
            float(getattr(agent, "cumulative_exact_endgame_win_certificate_seconds", 0.0)), 6
        ),
        "posterior_updates": int(agent.cumulative_posterior_updates),
        "posterior_particles": int(agent.cumulative_posterior_particles),
        "posterior_choice_survivors": int(agent.cumulative_posterior_choice_survivors),
        "posterior_effective_sample_size_sum": round(agent.cumulative_posterior_ess_sum, 4),
        "posterior_sampling_seconds": round(agent.cumulative_posterior_sampling_seconds, 6),
        "decision_deadline_overrun_ms_total": round(
            agent.cumulative_decision_deadline_overrun_ms, 3
        ),
        "decision_deadline_overrun_count": int(
            agent.cumulative_decision_deadline_overrun_count
        ),
        "decision_deadline_overrun_gt100ms_count": int(
            agent.cumulative_decision_deadline_overrun_gt100_count
        ),
        "decision_deadline_overrun_ms_max": round(
            agent.max_decision_deadline_overrun_ms, 3
        ),
        "posterior_fallbacks": int(agent.cumulative_posterior_fallbacks),
        "posterior_resampling_events": int(agent.cumulative_posterior_resampling_events),
        "posterior_proposal_normalizer_sum": round(agent.cumulative_posterior_proposal_normalizer, 8),
        "posterior_history_length_max": int(agent.cumulative_posterior_history_length),
        "posterior_valid_particles": int(agent.cumulative_posterior_valid_particles),
        "posterior_fallback_reasons": dict(sorted(agent.cumulative_posterior_fallback_reasons.items())),
        "resample_move_updates": int(agent.cumulative_resample_move_updates),
        "resample_move_complete_updates": int(agent.cumulative_resample_move_complete_updates),
        "resample_move_attempted": int(agent.cumulative_resample_move_attempted),
        "resample_move_accepted": int(agent.cumulative_resample_move_accepted),
        "resample_move_unique_before_sum": int(agent.cumulative_resample_move_unique_before_sum),
        "resample_move_unique_after_sum": int(agent.cumulative_resample_move_unique_after_sum),
        "resample_move_ess_before_sum": round(agent.cumulative_resample_move_ess_before_sum, 4),
        "resample_move_ess_after_sum": round(agent.cumulative_resample_move_ess_after_sum, 4),
        "draw_conditioned_updates": int(agent.cumulative_draw_conditioned_updates),
        "draw_conditioned_full_updates": int(agent.cumulative_draw_conditioned_full_updates),
    }


def aggregate_search_diagnostics(games: list[dict[str, Any]]) -> dict[str, Any]:
    """Panel-level roll-up from ``games_detail`` / Macondo row dicts."""
    decisions = 0
    rollout_depth_counts: dict[str, int] = {}
    cap_hits = 0
    rollout_ms = 0.0
    root_gen_seconds_total = 0.0
    root_gen_ms_by_decision: list[float] = []
    root_movegen_ms_by_decision: list[float] = []
    native_search_call_ms_by_decision: list[float] = []
    full_decision_wall_ms_by_decision: list[float] = []
    d2_full = 0
    d2_fb = 0
    bingo_extensions = 0
    cross_mask_updates = 0
    movegen_contexts_built = 0
    movegen_contexts_reused = 0
    movegen_deadline_interruptions = 0
    move_stability_rounds = 0
    move_stability_leader_changes = 0
    move_stability_early_stops = 0
    game_time_bank_games = 0
    game_time_bank_initial_ms = 0.0
    game_time_bank_remaining_ms = 0.0
    game_time_bank_transfer_credit_ms = 0.0
    game_time_bank_spent_ms = 0.0
    game_time_bank_overrun_ms = 0.0
    game_time_bank_decision_overruns: list[float] = []
    game_time_bank_assigned_caps: list[float] = []
    game_time_bank_assigned_trial_budgets: list[int] = []
    deadline_overrun_ms_total = 0.0
    deadline_overrun_count = 0
    deadline_overrun_gt100ms_count = 0
    deadline_overrun_ms_max = 0.0
    peg1_preendgame_finalists = 0
    peg1_preendgame_worlds_completed = 0
    peg1_preendgame_nodes = 0
    peg1_preendgame_terminal_leaves = 0
    peg1_preendgame_greedy_leaves = 0
    peg1_preendgame_fallbacks = 0
    peg1_preendgame_elapsed_ms = 0.0
    peg1_preendgame_stage0_ranks: list[list[int]] = []
    peg1_iterative_tt_stage0_candidates = 0
    peg1_iterative_tt_stage0_worlds_per_candidate = 0
    peg1_iterative_tt_probes = 0
    peg1_iterative_tt_hits = 0
    peg1_iterative_tt_cutoffs = 0
    peg1_iterative_tt_cross_world_probes = 0
    peg1_iterative_tt_cross_world_hits = 0
    peg1_iterative_tt_max_completed_depth = 0
    peg1_lmr_reductions = 0
    peg1_lmr_researches = 0
    peg1_aspiration_fail_low = 0
    peg1_aspiration_fail_high = 0
    peg1_aspiration_researches = 0
    peg1_pvs_scouts = 0
    peg1_pvs_researches = 0
    peg1_bstar_expansions = 0
    peg1_bstar_bound_updates = 0
    peg1_bstar_proof_terminations = 0
    peg1_bstar_invalid_intervals = 0
    candidate_visits: list[int] = []
    gumbel_policy_decisions = 0
    gumbel_selected_root_counts = [0] * 16
    gumbel_q_rank_sums = [0.0] * 12
    cvar_active_decisions = 0
    cvar_eligible_candidates = 0
    cvar_mean_fallback_decisions = 0
    cvar_state_band_decisions = {"lead": 0, "deficit": 0, "parity": 0}
    cvar_lower_active_decisions = 0
    cvar_upper_active_decisions = 0
    cvar_candidate_samples: list[int] = []
    imm_backup_active_decisions = 0
    imm_backup_fallback_decisions = 0
    imm_backup_candidate_coverage = [0] * 12
    imm_backup_legacy_sums = [0.0] * 12
    imm_backup_heuristic_sums = [0.0] * 12
    imm_backup_mixed_sums = [0.0] * 12
    imm_backup_channel_decisions = 0
    active_roots_max = 0
    board_probability_sums: list[float] = []
    board_probability_counts: list[int] = []
    board_bingo_support_fallbacks = 0
    board_bingo_stratum_trials = 0
    rave_shared_roots = 0
    rave_shared_samples = 0
    rave_adjustment_weighted = 0.0
    rave_adjustment_decisions = 0
    parallel_worker_jobs: list[int] = []
    parallel_root_visits = [0] * 12
    parallel_root_peak_in_flight = 0
    rack_point_cv_samples = 0
    rack_point_cv_raw_variance_weighted = 0.0
    rack_point_cv_adjusted_variance_weighted = 0.0
    rack_point_cv_covariance_weighted = 0.0
    antithetic_pair_count = 0
    antithetic_pair_decisions = 0
    antithetic_covariance_sum = 0.0
    antithetic_correlation_sum = 0.0
    full_game_completed = 0
    full_game_incomplete = 0
    full_game_decisions = 0
    full_game_won = 0
    full_game_spread_sum = 0.0
    full_game_elapsed_ms = 0.0
    mccfr_iterations = 0
    mccfr_response_visits = 0
    mccfr_information_sets = 0
    mccfr_fallback_decisions = 0
    mccfr_entropy_weighted = 0.0
    mccfr_decisions = 0
    mccfr_strategy_sums = [0.0] * 12
    ismcts_iterations = 0
    ismcts_response_visits = 0
    ismcts_response_availability = 0
    ismcts_information_sets = 0
    ismcts_rack_worlds = 0
    ismcts_fallback_decisions = 0
    ismcts_entropy_weighted = 0.0
    ismcts_decisions = 0
    ismcts_root_visits = [0] * 12
    ismcts_root_values = [0.0] * 12
    despot_scenarios = 0
    despot_observation_branches = 0
    despot_merged_scenarios = 0
    despot_policy_nodes = 0
    despot_selected_policy_size = 0
    despot_branch_penalty = 0.0
    despot_candidate_coverage = [0] * 12
    despot_bound_expansions = 0
    despot_bound_updates = 0
    despot_bound_prunes = 0
    despot_bound_invalid = 0
    despot_bound_lower_sum = 0.0
    despot_bound_upper_sum = 0.0
    despot_bound_gap_sum = 0.0
    despot_bound_decisions = 0
    despot_fidelity_decisions = 0
    despot_policy_decisions = 0
    exact_solves = 0
    exact_nodes = 0
    exact_seconds = 0.0
    win_certificate_attempts = 0
    win_certificate_solves = 0
    win_certificate_nodes = 0
    win_certificate_seconds = 0.0
    posterior_updates = 0
    posterior_particles = 0
    posterior_choice_survivors = 0
    posterior_ess = 0.0
    posterior_seconds = 0.0
    posterior_fallbacks = 0
    posterior_resampling_events = 0
    posterior_proposal_normalizer = 0.0
    posterior_history_length_max = 0
    posterior_valid_particles = 0
    posterior_fallback_reasons: dict[str, int] = {}
    resample_move_updates = 0
    resample_move_complete_updates = 0
    resample_move_attempted = 0
    resample_move_accepted = 0
    resample_move_unique_before_sum = 0
    resample_move_unique_after_sum = 0
    resample_move_ess_before_sum = 0.0
    resample_move_ess_after_sum = 0.0
    draw_conditioned_updates = 0
    draw_conditioned_full_updates = 0
    bagless_wdl_certification_decisions = 0
    bagless_wdl_certification_attempts = 0
    bagless_wdl_certification_completions = 0
    bagless_wdl_certification_changed = 0
    bagless_wdl_certification_elapsed_ms = 0.0
    exact_small_bag_decisions = 0
    exact_small_bag_worlds = 0
    exact_small_bag_candidates = 0
    exact_small_bag_score_guard_overrides = 0
    exact_small_bag_selected_not_equity_top = 0
    exact_small_bag_elapsed_ms = 0.0
    early_rack_board_trajectory_decisions = 0
    early_rack_board_trajectory_aborted = 0
    early_rack_board_trajectory_worlds = 0
    early_rack_board_trajectory_candidates = 0
    early_rack_board_trajectory_score_guard_overrides = 0
    early_rack_board_trajectory_selected_not_equity_top = 0
    early_rack_board_trajectory_elapsed_ms = 0.0
    games_with = 0
    effective_caps: list[float] = []
    for row in games:
        if row.get("search_decisions") is None:
            continue
        games_with += 1
        decisions += int(row["search_decisions"])
        for depth in row.get("rollout_depths_by_decision", []):
            key = str(int(depth))
            rollout_depth_counts[key] = rollout_depth_counts.get(key, 0) + 1
        cap_hits += int(row.get("depth2_cap_hits", 0))
        rollout_ms += float(row.get("search_rollout_elapsed_ms", 0.0))
        root_gen_seconds_total += float(row.get("root_gen_seconds_total", 0.0))
        root_gen_ms_by_decision.extend(
            float(value) * 1000.0 for value in row.get("root_gen_seconds_by_decision", [])
        )
        root_movegen_ms_by_decision.extend(
            float(value) for value in row.get("root_movegen_ms_by_decision", [])
        )
        native_search_call_ms_by_decision.extend(
            float(value) for value in row.get("native_search_call_ms_by_decision", [])
        )
        full_decision_wall_ms_by_decision.extend(
            float(value) for value in row.get("full_decision_wall_ms_by_decision", [])
        )
        d2_full += int(row.get("depth2_trials_full", 0))
        d2_fb += int(row.get("depth2_trials_fallback_depth1", 0))
        bingo_extensions += int(row.get("depth2_bingo_extension_trials", 0))
        cross_mask_updates += int(row.get("depth2_cross_mask_entries_updated", 0))
        movegen_contexts_built += int(row.get("depth2_movegen_contexts_built", 0))
        movegen_contexts_reused += int(row.get("depth2_movegen_contexts_reused", 0))
        movegen_deadline_interruptions += int(
            row.get("movegen_deadline_interruptions", 0)
        )
        move_stability_rounds += int(row.get("move_stability_rounds", 0))
        move_stability_leader_changes += int(row.get("move_stability_leader_changes", 0))
        move_stability_early_stops += int(row.get("move_stability_early_stops", 0))
        if row.get("game_time_bank_initial_ms") is not None:
            game_time_bank_games += 1
            game_time_bank_initial_ms += float(row.get("game_time_bank_initial_ms", 0.0))
            game_time_bank_remaining_ms += float(row.get("game_time_bank_remaining_ms", 0.0))
            game_time_bank_transfer_credit_ms += float(row.get("game_time_bank_transfer_credit_ms", 0.0))
            game_time_bank_spent_ms += float(row.get("game_time_bank_spent_ms", 0.0))
            game_time_bank_overrun_ms += float(row.get("game_time_bank_overrun_ms", 0.0))
            game_time_bank_decision_overruns.extend(
                float(value) for value in row.get("game_time_bank_decision_overruns_ms", [])
            )
            game_time_bank_assigned_caps.extend(
                float(value) for value in row.get("game_time_bank_assigned_caps_ms", [])
            )
            game_time_bank_assigned_trial_budgets.extend(
                int(value) for value in row.get("game_time_bank_assigned_trial_budgets", [])
            )
        deadline_overrun_ms_total += float(
            row.get("decision_deadline_overrun_ms_total", 0.0)
        )
        deadline_overrun_count += int(row.get("decision_deadline_overrun_count", 0))
        deadline_overrun_gt100ms_count += int(
            row.get("decision_deadline_overrun_gt100ms_count", 0)
        )
        deadline_overrun_ms_max = max(
            deadline_overrun_ms_max,
            float(row.get("decision_deadline_overrun_ms_max", 0.0)),
        )
        peg1_preendgame_finalists += int(row.get("peg1_preendgame_finalists", 0))
        peg1_preendgame_worlds_completed += int(row.get("peg1_preendgame_worlds_completed", 0))
        peg1_preendgame_nodes += int(row.get("peg1_preendgame_nodes", 0))
        peg1_preendgame_terminal_leaves += int(row.get("peg1_preendgame_terminal_leaves", 0))
        peg1_preendgame_greedy_leaves += int(row.get("peg1_preendgame_greedy_leaves", 0))
        peg1_preendgame_fallbacks += int(row.get("peg1_preendgame_fallbacks", 0))
        peg1_preendgame_elapsed_ms += float(row.get("peg1_preendgame_elapsed_ms", 0.0))
        peg1_preendgame_stage0_ranks.extend(
            row.get("peg1_preendgame_stage0_ranks", [])
        )
        peg1_iterative_tt_stage0_candidates += int(row.get("peg1_iterative_tt_stage0_candidates", 0))
        peg1_iterative_tt_stage0_worlds_per_candidate = max(
            peg1_iterative_tt_stage0_worlds_per_candidate,
            int(row.get("peg1_iterative_tt_stage0_worlds_per_candidate", 0)),
        )
        peg1_iterative_tt_probes += int(row.get("peg1_iterative_tt_probes", 0))
        peg1_iterative_tt_hits += int(row.get("peg1_iterative_tt_hits", 0))
        peg1_iterative_tt_cutoffs += int(row.get("peg1_iterative_tt_cutoffs", 0))
        peg1_iterative_tt_cross_world_probes += int(row.get("peg1_iterative_tt_cross_world_probes", 0))
        peg1_iterative_tt_cross_world_hits += int(row.get("peg1_iterative_tt_cross_world_hits", 0))
        peg1_iterative_tt_max_completed_depth = max(
            peg1_iterative_tt_max_completed_depth,
            int(row.get("peg1_iterative_tt_max_completed_depth", 0)),
        )
        peg1_lmr_reductions += int(row.get("peg1_lmr_reductions", 0))
        peg1_lmr_researches += int(row.get("peg1_lmr_researches", 0))
        peg1_aspiration_fail_low += int(row.get("peg1_aspiration_fail_low", 0))
        peg1_aspiration_fail_high += int(row.get("peg1_aspiration_fail_high", 0))
        peg1_aspiration_researches += int(row.get("peg1_aspiration_researches", 0))
        peg1_pvs_scouts += int(row.get("peg1_pvs_scouts", 0))
        peg1_pvs_researches += int(row.get("peg1_pvs_researches", 0))
        peg1_bstar_expansions += int(row.get("peg1_bstar_expansions", 0))
        peg1_bstar_bound_updates += int(row.get("peg1_bstar_bound_updates", 0))
        peg1_bstar_proof_terminations += int(row.get("peg1_bstar_proof_terminations", 0))
        peg1_bstar_invalid_intervals += int(row.get("peg1_bstar_invalid_intervals", 0))
        for index, visits in enumerate(row.get("depth2_candidate_visits", [])):
            if len(candidate_visits) <= index:
                candidate_visits.extend([0] * (index + 1 - len(candidate_visits)))
            candidate_visits[index] += int(visits)
        gumbel_policy_decisions += int(row.get("gumbel_policy_decisions", 0))
        for index, count in enumerate(row.get("gumbel_selected_root_rank_counts", [])[:16]):
            gumbel_selected_root_counts[index] += int(count)
        for index, value in enumerate(row.get("gumbel_q_rank_sums", [])[:12]):
            gumbel_q_rank_sums[index] += float(value)
        cvar_active_decisions += int(row.get("cvar_active_decisions", 0))
        cvar_eligible_candidates += int(row.get("cvar_eligible_candidates", 0))
        cvar_mean_fallback_decisions += int(row.get("cvar_mean_fallback_decisions", 0))
        for band in cvar_state_band_decisions:
            cvar_state_band_decisions[band] += int(
                row.get("cvar_state_band_decisions", {}).get(band, 0)
            )
        cvar_lower_active_decisions += int(row.get("cvar_lower_active_decisions", 0))
        cvar_upper_active_decisions += int(row.get("cvar_upper_active_decisions", 0))
        for index, samples in enumerate(row.get("cvar_candidate_samples", [])):
            if len(cvar_candidate_samples) <= index:
                cvar_candidate_samples.extend([0] * (index + 1 - len(cvar_candidate_samples)))
            cvar_candidate_samples[index] += int(samples)
        imm_backup_active_decisions += int(row.get("imm_backup_active_decisions", 0))
        imm_backup_fallback_decisions += int(row.get("imm_backup_fallback_decisions", 0))
        imm_backup_channel_decisions += int(row.get("imm_backup_channel_decisions", 0))
        for key, totals in (
            ("imm_backup_candidate_coverage", imm_backup_candidate_coverage),
            ("imm_backup_legacy_means_sum", imm_backup_legacy_sums),
            ("imm_backup_heuristic_means_sum", imm_backup_heuristic_sums),
            ("imm_backup_mixed_means_sum", imm_backup_mixed_sums),
        ):
            for index, value in enumerate(row.get(key, [])[:12]):
                totals[index] += value
        active_roots_max = max(active_roots_max, int(row.get("depth2_active_roots_max", 0)))
        board_bingo_support_fallbacks += int(row.get("board_bingo_support_fallbacks", 0))
        board_bingo_stratum_trials += int(row.get("board_bingo_stratum_trials", 0))
        rave_shared_roots += int(row.get("rave_shared_roots", 0))
        rave_shared_samples += int(row.get("rave_shared_samples", 0))
        if int(row.get("rave_shared_roots", 0)) > 0:
            rave_adjustment_weighted += float(row.get("rave_mean_abs_adjustment", 0.0))
            rave_adjustment_decisions += 1
        for index, jobs in enumerate(row.get("parallel_worker_jobs", [])):
            if len(parallel_worker_jobs) <= index:
                parallel_worker_jobs.extend([0] * (index + 1 - len(parallel_worker_jobs)))
            parallel_worker_jobs[index] += int(jobs)
        for index, visits in enumerate(row.get("parallel_root_visits", [])[:12]):
            parallel_root_visits[index] += int(visits)
        parallel_root_peak_in_flight = max(parallel_root_peak_in_flight, int(row.get("parallel_root_peak_in_flight", 0)))
        cv_samples = int(row.get("rack_point_cv_samples", 0))
        rack_point_cv_samples += cv_samples
        rack_point_cv_raw_variance_weighted += float(row.get("rack_point_cv_raw_variance", 0.0)) * cv_samples
        rack_point_cv_adjusted_variance_weighted += float(row.get("rack_point_cv_adjusted_variance", 0.0)) * cv_samples
        rack_point_cv_covariance_weighted += float(row.get("rack_point_cv_covariance", 0.0)) * cv_samples
        antithetic_pair_count += int(row.get("antithetic_pair_count", 0))
        antithetic_pair_decisions += int(row.get("antithetic_pair_decisions", 0))
        antithetic_covariance_sum += float(row.get("antithetic_pair_covariance", 0.0)) * int(row.get("antithetic_pair_decisions", 0))
        antithetic_correlation_sum += float(row.get("antithetic_pair_correlation", 0.0)) * int(row.get("antithetic_pair_decisions", 0))
        full_game_completed += int(row.get("full_game_rollouts_completed", 0))
        full_game_incomplete += int(row.get("full_game_rollouts_incomplete", 0))
        full_game_decisions += int(row.get("full_game_rollout_decisions", 0))
        full_game_won += int(row.get("full_game_rollouts_won", 0))
        if row.get("full_game_rollout_mean_spread") is not None:
            full_game_spread_sum += float(row["full_game_rollout_mean_spread"]) * int(row.get("full_game_rollouts_completed", 0))
        full_game_elapsed_ms += float(row.get("full_game_rollout_elapsed_ms", 0.0))
        mccfr_iterations += int(row.get("mccfr_iterations_total", 0))
        mccfr_response_visits += int(row.get("mccfr_response_visits_total", 0))
        mccfr_information_sets += int(row.get("mccfr_information_sets_total", 0))
        mccfr_fallback_decisions += int(row.get("mccfr_fallback_decisions", 0))
        row_mccfr_decisions = int(row.get("mccfr_strategy_decisions", 0))
        if row_mccfr_decisions == 0:
            # Older per-game diagnostics only expose total search decisions.
            row_mccfr_decisions = int(row.get("mccfr_decisions", 0))
        mccfr_decisions += row_mccfr_decisions
        mccfr_entropy_weighted += float(row.get("mccfr_root_entropy_mean", 0.0)) * row_mccfr_decisions
        for index, probability in enumerate(row.get("mccfr_root_strategy_mean", [])[:12]):
            mccfr_strategy_sums[index] += float(probability) * row_mccfr_decisions
        ismcts_iterations += int(row.get("ismcts_iterations_total", 0))
        ismcts_response_visits += int(row.get("ismcts_response_visits_total", 0))
        ismcts_response_availability += int(row.get("ismcts_response_availability_total", 0))
        ismcts_information_sets += int(row.get("ismcts_information_sets_total", 0))
        ismcts_rack_worlds += int(row.get("ismcts_sampled_rack_worlds_total", 0))
        ismcts_fallback_decisions += int(row.get("ismcts_fallback_decisions", 0))
        row_ismcts_decisions = int(row.get("ismcts_strategy_decisions", 0))
        ismcts_decisions += row_ismcts_decisions
        ismcts_entropy_weighted += float(row.get("ismcts_root_entropy_mean", 0.0)) * row_ismcts_decisions
        for index, visits in enumerate(row.get("ismcts_root_visits_total", [])[:12]):
            ismcts_root_visits[index] += int(visits)
        for index, value in enumerate(row.get("ismcts_root_values_sum", [])[:12]):
            ismcts_root_values[index] += float(value)
        despot_scenarios += int(row.get("despot_scenarios", 0))
        despot_observation_branches += int(row.get("despot_observation_branches", 0))
        despot_merged_scenarios += int(row.get("despot_merged_scenarios", 0))
        despot_policy_nodes += int(row.get("despot_policy_nodes", 0))
        despot_selected_policy_size += int(row.get("despot_selected_policy_size", 0))
        despot_branch_penalty += float(row.get("despot_branch_penalty", 0.0))
        despot_fidelity_decisions += int(row.get("despot_fidelity_decisions", 0))
        despot_policy_decisions += int(row.get("despot_policy_decisions", 0))
        for index, count in enumerate(row.get("despot_candidate_coverage", [])[:12]):
            despot_candidate_coverage[index] += int(count)
        despot_bound_expansions += int(row.get("despot_bound_expansions_total", 0))
        despot_bound_updates += int(row.get("despot_bound_updates_total", 0))
        despot_bound_prunes += int(row.get("despot_bound_prunes_total", 0))
        despot_bound_invalid += int(row.get("despot_bound_invalid_total", 0))
        if row.get("despot_bound_upper_mean") is not None:
            despot_bound_lower_sum += float(row.get("despot_bound_lower_mean", 0.0)) * int(row.get("search_decisions", 0))
            despot_bound_upper_sum += float(row["despot_bound_upper_mean"]) * int(row.get("search_decisions", 0))
            despot_bound_gap_sum += float(row.get("despot_bound_gap_mean", 0.0)) * int(row.get("search_decisions", 0))
            despot_bound_decisions += int(row.get("search_decisions", 0))
        probability_means = row.get("board_bingo_candidate_probability_mean", [])
        for index, probability in enumerate(probability_means):
            if len(board_probability_sums) <= index:
                board_probability_sums.append(0.0)
                board_probability_counts.append(0)
            board_probability_sums[index] += float(probability) * int(row.get("search_decisions", 0))
            board_probability_counts[index] += int(row.get("search_decisions", 0))
        exact_solves += int(row.get("exact_endgame_solves", 0))
        exact_nodes += int(row.get("exact_endgame_nodes", 0))
        exact_seconds += float(row.get("exact_endgame_seconds", 0.0))
        win_certificate_attempts += int(
            row.get("exact_endgame_win_certificate_attempts", 0)
        )
        win_certificate_solves += int(
            row.get("exact_endgame_win_certificate_solves", 0)
        )
        win_certificate_nodes += int(
            row.get("exact_endgame_win_certificate_nodes", 0)
        )
        win_certificate_seconds += float(
            row.get("exact_endgame_win_certificate_seconds", 0.0)
        )
        posterior_updates += int(row.get("posterior_updates", 0))
        posterior_particles += int(row.get("posterior_particles", 0))
        posterior_choice_survivors += int(row.get("posterior_choice_survivors", 0))
        posterior_ess += float(row.get("posterior_effective_sample_size_sum", 0.0))
        posterior_seconds += float(row.get("posterior_sampling_seconds", 0.0))
        posterior_fallbacks += int(row.get("posterior_fallbacks", 0))
        posterior_resampling_events += int(row.get("posterior_resampling_events", 0))
        posterior_proposal_normalizer += float(row.get("posterior_proposal_normalizer_sum", 0.0))
        posterior_history_length_max = max(
            posterior_history_length_max, int(row.get("posterior_history_length_max", 0))
        )
        posterior_valid_particles += int(row.get("posterior_valid_particles", 0))
        resample_move_updates += int(row.get("resample_move_updates", 0))
        resample_move_complete_updates += int(row.get("resample_move_complete_updates", 0))
        resample_move_attempted += int(row.get("resample_move_attempted", 0))
        resample_move_accepted += int(row.get("resample_move_accepted", 0))
        resample_move_unique_before_sum += int(row.get("resample_move_unique_before_sum", 0))
        resample_move_unique_after_sum += int(row.get("resample_move_unique_after_sum", 0))
        resample_move_ess_before_sum += float(row.get("resample_move_ess_before_sum", 0.0))
        resample_move_ess_after_sum += float(row.get("resample_move_ess_after_sum", 0.0))
        draw_conditioned_updates += int(row.get("draw_conditioned_updates", 0))
        draw_conditioned_full_updates += int(row.get("draw_conditioned_full_updates", 0))
        bagless_wdl_certification_decisions += int(
            row.get("bagless_wdl_certification_decisions", 0)
        )
        bagless_wdl_certification_attempts += int(
            row.get("bagless_wdl_certification_attempts", 0)
        )
        bagless_wdl_certification_completions += int(
            row.get("bagless_wdl_certification_completions", 0)
        )
        bagless_wdl_certification_changed += int(
            row.get("bagless_wdl_certification_changed", 0)
        )
        bagless_wdl_certification_elapsed_ms += float(
            row.get("bagless_wdl_certification_elapsed_ms", 0.0)
        )
        exact_small_bag_decisions += int(row.get("exact_small_bag_decisions", 0))
        exact_small_bag_worlds += int(row.get("exact_small_bag_worlds", 0))
        exact_small_bag_candidates += int(row.get("exact_small_bag_candidates", 0))
        exact_small_bag_score_guard_overrides += int(
            row.get("exact_small_bag_score_guard_overrides", 0)
        )
        exact_small_bag_selected_not_equity_top += int(
            row.get("exact_small_bag_selected_not_equity_top", 0)
        )
        exact_small_bag_elapsed_ms += float(
            row.get("exact_small_bag_elapsed_ms", 0.0)
        )
        early_rack_board_trajectory_decisions += int(
            row.get("early_rack_board_trajectory_decisions", 0)
        )
        early_rack_board_trajectory_aborted += int(
            row.get("early_rack_board_trajectory_aborted", 0)
        )
        early_rack_board_trajectory_worlds += int(
            row.get("early_rack_board_trajectory_worlds", 0)
        )
        early_rack_board_trajectory_candidates += int(
            row.get("early_rack_board_trajectory_candidates", 0)
        )
        early_rack_board_trajectory_score_guard_overrides += int(
            row.get("early_rack_board_trajectory_score_guard_overrides", 0)
        )
        early_rack_board_trajectory_selected_not_equity_top += int(
            row.get("early_rack_board_trajectory_selected_not_equity_top", 0)
        )
        early_rack_board_trajectory_elapsed_ms += float(
            row.get("early_rack_board_trajectory_elapsed_ms", 0.0)
        )
        for reason, count in row.get("posterior_fallback_reasons", {}).items():
            key = str(reason)
            posterior_fallback_reasons[key] = posterior_fallback_reasons.get(key, 0) + int(count)
        effective_caps.extend(float(value) for value in row.get("effective_cap_ms_values", []))
    if games_with == 0:
        return {}
    effective_caps.sort()
    def cap_quantile(q: float) -> float | None:
        if not effective_caps:
            return None
        index = round((len(effective_caps) - 1) * q)
        return round(effective_caps[index], 3)
    root_gen_ms_by_decision.sort()
    if root_gen_ms_by_decision:
        middle = len(root_gen_ms_by_decision) // 2
        median_root_gen_ms = (
            root_gen_ms_by_decision[middle]
            if len(root_gen_ms_by_decision) % 2
            else (root_gen_ms_by_decision[middle - 1] + root_gen_ms_by_decision[middle]) / 2.0
        )
    else:
        median_root_gen_ms = None
    paired_timing_count = min(
        len(root_movegen_ms_by_decision),
        len(native_search_call_ms_by_decision),
        len(full_decision_wall_ms_by_decision),
    )
    timing_lengths = (
        len(root_movegen_ms_by_decision),
        len(native_search_call_ms_by_decision),
        len(full_decision_wall_ms_by_decision),
    )
    if any(timing_lengths) and len(set(timing_lengths)) != 1:
        raise ValueError("nested search timing arrays must have matching lengths")
    native_post_root_ms_by_decision: list[float] = []
    python_and_outer_ms_by_decision: list[float] = []
    for index in range(paired_timing_count):
        root_ms = root_movegen_ms_by_decision[index]
        native_ms = native_search_call_ms_by_decision[index]
        full_ms = full_decision_wall_ms_by_decision[index]
        if native_ms < root_ms - 2.0 or full_ms < native_ms - 2.0:
            raise ValueError("nested search timing intervals overlap beyond 2 ms tolerance")
        native_post_root_ms_by_decision.append(max(0.0, native_ms - root_ms))
        python_and_outer_ms_by_decision.append(max(0.0, full_ms - native_ms))
    root_movegen_ms_total = sum(root_movegen_ms_by_decision)
    native_search_call_ms_total = sum(native_search_call_ms_by_decision)
    full_decision_wall_ms_total = sum(full_decision_wall_ms_by_decision)
    native_post_root_ms_total = sum(native_post_root_ms_by_decision)
    python_and_outer_ms_total = sum(python_and_outer_ms_by_decision)
    return {
        "games_with_search_diagnostics": games_with,
        "search_decisions_total": decisions,
        "rollout_depth_counts": rollout_depth_counts,
        "depth2_cap_hits_total": cap_hits,
        "depth2_cap_hit_fraction": round(cap_hits / decisions, 4) if decisions else None,
        "depth2_trials_full_total": d2_full,
        "depth2_trials_fallback_depth1_total": d2_fb,
        "depth2_bingo_extension_trials_total": bingo_extensions,
        "depth2_cross_mask_entries_updated_total": cross_mask_updates,
        "depth2_movegen_contexts_built_total": movegen_contexts_built,
        "depth2_movegen_contexts_reused_total": movegen_contexts_reused,
        "movegen_deadline_interruptions_total": movegen_deadline_interruptions,
        "move_stability_rounds_total": move_stability_rounds,
        "move_stability_leader_changes_total": move_stability_leader_changes,
        "move_stability_early_stops_total": move_stability_early_stops,
        "game_time_bank_games": game_time_bank_games,
        "game_time_bank_initial_ms_total": round(game_time_bank_initial_ms, 3),
        "game_time_bank_remaining_ms_total": round(game_time_bank_remaining_ms, 3),
        "game_time_bank_transfer_credit_ms_total": round(game_time_bank_transfer_credit_ms, 3),
        "game_time_bank_spent_ms_total": round(game_time_bank_spent_ms, 3),
        "game_time_bank_overrun_ms_total": round(game_time_bank_overrun_ms, 3),
        "game_time_bank_decision_overruns_ms": [round(value, 3) for value in game_time_bank_decision_overruns],
        "game_time_bank_assigned_caps_ms": [round(value, 3) for value in game_time_bank_assigned_caps],
        "game_time_bank_assigned_trial_budgets": game_time_bank_assigned_trial_budgets,
        "decision_deadline_overrun_ms_total": round(deadline_overrun_ms_total, 3),
        "decision_deadline_overrun_count": deadline_overrun_count,
        "decision_deadline_overrun_gt100ms_count": deadline_overrun_gt100ms_count,
        "decision_deadline_overrun_ms_max": round(deadline_overrun_ms_max, 3),
        "peg1_preendgame_finalists_total": peg1_preendgame_finalists,
        "peg1_preendgame_worlds_completed_total": peg1_preendgame_worlds_completed,
        "peg1_preendgame_nodes_total": peg1_preendgame_nodes,
        "peg1_preendgame_terminal_leaves_total": peg1_preendgame_terminal_leaves,
        "peg1_preendgame_greedy_leaves_total": peg1_preendgame_greedy_leaves,
        "peg1_preendgame_fallbacks_total": peg1_preendgame_fallbacks,
        "peg1_preendgame_elapsed_ms_total": round(peg1_preendgame_elapsed_ms, 3),
        "peg1_preendgame_stage0_ranks": peg1_preendgame_stage0_ranks,
        "peg1_iterative_tt_stage0_candidates_total": peg1_iterative_tt_stage0_candidates,
        "peg1_iterative_tt_stage0_worlds_per_candidate_max": peg1_iterative_tt_stage0_worlds_per_candidate,
        "peg1_iterative_tt_probes_total": peg1_iterative_tt_probes,
        "peg1_iterative_tt_hits_total": peg1_iterative_tt_hits,
        "peg1_iterative_tt_cutoffs_total": peg1_iterative_tt_cutoffs,
        "peg1_iterative_tt_cross_world_probes_total": peg1_iterative_tt_cross_world_probes,
        "peg1_iterative_tt_cross_world_hits_total": peg1_iterative_tt_cross_world_hits,
        "peg1_iterative_tt_max_completed_depth": peg1_iterative_tt_max_completed_depth,
        "peg1_lmr_reductions_total": peg1_lmr_reductions,
        "peg1_lmr_researches_total": peg1_lmr_researches,
        "peg1_aspiration_fail_low_total": peg1_aspiration_fail_low,
        "peg1_aspiration_fail_high_total": peg1_aspiration_fail_high,
        "peg1_aspiration_researches_total": peg1_aspiration_researches,
        "peg1_pvs_scouts_total": peg1_pvs_scouts,
        "peg1_pvs_researches_total": peg1_pvs_researches,
        "peg1_bstar_expansions_total": peg1_bstar_expansions,
        "peg1_bstar_bound_updates_total": peg1_bstar_bound_updates,
        "peg1_bstar_proof_terminations_total": peg1_bstar_proof_terminations,
        "peg1_bstar_invalid_intervals_total": peg1_bstar_invalid_intervals,
        "depth2_candidate_visits_total": candidate_visits,
        "gumbel_policy_decisions_total": gumbel_policy_decisions,
        "gumbel_selected_root_rank_counts_total": gumbel_selected_root_counts,
        "gumbel_q_rank_sums_total": [round(value, 6) for value in gumbel_q_rank_sums],
        "cvar_active_decisions": cvar_active_decisions,
        "cvar_eligible_candidates_total": cvar_eligible_candidates,
        "cvar_mean_fallback_decisions": cvar_mean_fallback_decisions,
        "cvar_state_band_decisions": cvar_state_band_decisions,
        "cvar_lower_active_decisions": cvar_lower_active_decisions,
        "cvar_upper_active_decisions": cvar_upper_active_decisions,
        "cvar_candidate_samples_total": cvar_candidate_samples,
        "imm_backup_active_decisions": imm_backup_active_decisions,
        "imm_backup_active_fraction": round(imm_backup_active_decisions / imm_backup_channel_decisions, 4) if imm_backup_channel_decisions else 0.0,
        "imm_backup_fallback_decisions": imm_backup_fallback_decisions,
        "imm_backup_candidate_coverage_total": imm_backup_candidate_coverage,
        "imm_backup_channel_decisions": imm_backup_channel_decisions,
        "imm_backup_legacy_mean_by_candidate": [round(value / imm_backup_channel_decisions, 3) for value in imm_backup_legacy_sums] if imm_backup_channel_decisions else [],
        "imm_backup_heuristic_mean_by_candidate": [round(value / imm_backup_channel_decisions, 3) for value in imm_backup_heuristic_sums] if imm_backup_channel_decisions else [],
        "imm_backup_mixed_mean_by_candidate": [round(value / imm_backup_channel_decisions, 3) for value in imm_backup_mixed_sums] if imm_backup_channel_decisions else [],
        "depth2_active_roots_max": active_roots_max,
        "board_bingo_candidate_probability_mean": [
            round(value / board_probability_counts[index], 6)
            for index, value in enumerate(board_probability_sums)
        ],
        "board_bingo_support_fallbacks_total": board_bingo_support_fallbacks,
        "board_bingo_stratum_trials_total": board_bingo_stratum_trials,
        "rave_shared_roots_total": rave_shared_roots,
        "rave_shared_samples_total": rave_shared_samples,
        "rave_mean_abs_adjustment": round(
            rave_adjustment_weighted / rave_adjustment_decisions, 6
        ) if rave_adjustment_decisions else 0.0,
        "parallel_worker_jobs_total": parallel_worker_jobs,
        "parallel_jobs_completed_total": sum(parallel_worker_jobs),
        "parallel_root_visits_total": parallel_root_visits,
        "parallel_root_peak_in_flight_max": parallel_root_peak_in_flight,
        "rack_point_cv_samples_total": rack_point_cv_samples,
        "rack_point_cv_raw_variance": round(rack_point_cv_raw_variance_weighted / rack_point_cv_samples, 6) if rack_point_cv_samples else 0.0,
        "rack_point_cv_adjusted_variance": round(rack_point_cv_adjusted_variance_weighted / rack_point_cv_samples, 6) if rack_point_cv_samples else 0.0,
        "rack_point_cv_covariance": round(rack_point_cv_covariance_weighted / rack_point_cv_samples, 6) if rack_point_cv_samples else 0.0,
        "rack_point_cv_variance_ratio": round(rack_point_cv_adjusted_variance_weighted / rack_point_cv_raw_variance_weighted, 6) if rack_point_cv_raw_variance_weighted > 0 else None,
        "antithetic_pair_count_total": antithetic_pair_count,
        "antithetic_pair_decisions_total": antithetic_pair_decisions,
        "antithetic_pair_covariance_mean": round(antithetic_covariance_sum / antithetic_pair_decisions, 6) if antithetic_pair_decisions else 0.0,
        "antithetic_pair_correlation_mean": round(antithetic_correlation_sum / antithetic_pair_decisions, 6) if antithetic_pair_decisions else 0.0,
        "full_game_rollouts_completed_total": full_game_completed,
        "full_game_rollouts_incomplete_total": full_game_incomplete,
        "full_game_rollout_decisions_total": full_game_decisions,
        "full_game_rollouts_won_total": full_game_won,
        "full_game_rollout_mean_spread": round(full_game_spread_sum / full_game_completed, 3) if full_game_completed else None,
        "full_game_rollout_elapsed_ms_total": round(full_game_elapsed_ms, 3),
        "mccfr_iterations_total": mccfr_iterations,
        "mccfr_response_visits_total": mccfr_response_visits,
        "mccfr_information_sets_total": mccfr_information_sets,
        "mccfr_information_set_coverage_fraction": round(
            mccfr_information_sets / (48 * mccfr_decisions), 4
        ) if mccfr_decisions else 0.0,
        "mccfr_fallback_decisions_total": mccfr_fallback_decisions,
        "mccfr_strategy_decisions_total": mccfr_decisions,
        "mccfr_root_entropy_mean": round(mccfr_entropy_weighted / mccfr_decisions, 6) if mccfr_decisions else 0.0,
        "mccfr_root_strategy_mean": [round(value / mccfr_decisions, 6) for value in mccfr_strategy_sums]
        if mccfr_decisions else [],
        "ismcts_iterations_total": ismcts_iterations,
        "ismcts_response_visits_total": ismcts_response_visits,
        "ismcts_response_availability_total": ismcts_response_availability,
        "ismcts_information_sets_total": ismcts_information_sets,
        "ismcts_sampled_rack_worlds_total": ismcts_rack_worlds,
        "ismcts_fallback_decisions_total": ismcts_fallback_decisions,
        "ismcts_strategy_decisions_total": ismcts_decisions,
        "ismcts_root_entropy_mean": round(ismcts_entropy_weighted / ismcts_decisions, 6) if ismcts_decisions else 0.0,
        "ismcts_root_visits_total": ismcts_root_visits,
        "ismcts_root_values_sum": [round(value, 3) for value in ismcts_root_values],
        "despot_scenarios_total": despot_scenarios,
        "despot_observation_branches_total": despot_observation_branches,
        "despot_merged_scenarios_total": despot_merged_scenarios,
        "despot_policy_nodes_total": despot_policy_nodes,
        "despot_selected_policy_size_total": despot_selected_policy_size,
        "despot_branch_penalty_total": round(despot_branch_penalty, 3),
        "despot_candidate_coverage_total": despot_candidate_coverage,
        "despot_fidelity_decisions_total": despot_fidelity_decisions,
        "despot_policy_decisions_total": despot_policy_decisions,
        "despot_bound_expansions_total": despot_bound_expansions,
        "despot_bound_updates_total": despot_bound_updates,
        "despot_bound_prunes_total": despot_bound_prunes,
        "despot_bound_invalid_total": despot_bound_invalid,
        "despot_bound_lower_mean": round(despot_bound_lower_sum / despot_bound_decisions, 3) if despot_bound_decisions else None,
        "despot_bound_upper_mean": round(despot_bound_upper_sum / despot_bound_decisions, 3) if despot_bound_decisions else None,
        "despot_bound_gap_mean": round(despot_bound_gap_sum / despot_bound_decisions, 3) if despot_bound_decisions else None,
        "search_rollout_elapsed_ms_total": round(rollout_ms, 3),
        "mean_search_ms_per_decision": round(rollout_ms / decisions, 3) if decisions else None,
        "root_gen_seconds_total": round(root_gen_seconds_total, 6),
        "mean_root_gen_ms_per_decision": round(root_gen_seconds_total * 1000.0 / decisions, 3) if decisions else None,
        "median_root_gen_ms_per_decision": round(median_root_gen_ms, 3) if median_root_gen_ms is not None else None,
        "root_movegen_ms_total": round(root_movegen_ms_total, 3),
        "root_movegen_ms_per_decision": round(
            root_movegen_ms_total / len(root_movegen_ms_by_decision), 3
        ) if root_movegen_ms_by_decision else None,
        "native_search_call_ms_total": round(native_search_call_ms_total, 3),
        "native_search_call_ms_per_decision": round(
            native_search_call_ms_total / len(native_search_call_ms_by_decision), 3
        ) if native_search_call_ms_by_decision else None,
        "full_decision_wall_ms_total": round(full_decision_wall_ms_total, 3),
        "full_decision_wall_ms_per_decision": round(
            full_decision_wall_ms_total / len(full_decision_wall_ms_by_decision), 3
        ) if full_decision_wall_ms_by_decision else None,
        "native_post_root_ms_total": round(native_post_root_ms_total, 3),
        "native_post_root_ms_per_decision": round(
            native_post_root_ms_total / len(native_post_root_ms_by_decision), 3
        ) if native_post_root_ms_by_decision else None,
        "python_and_outer_ms_total": round(python_and_outer_ms_total, 3),
        "python_and_outer_ms_per_decision": round(
            python_and_outer_ms_total / len(python_and_outer_ms_by_decision), 3
        ) if python_and_outer_ms_by_decision else None,
        "effective_cap_decisions": len(effective_caps),
        "effective_cap_ms_min": round(effective_caps[0], 3) if effective_caps else None,
        "effective_cap_ms_p50": cap_quantile(0.5),
        "effective_cap_ms_p90": cap_quantile(0.9),
        "effective_cap_ms_max": round(effective_caps[-1], 3) if effective_caps else None,
        "exact_endgame_solves_total": exact_solves,
        "exact_endgame_nodes_total": exact_nodes,
        "exact_endgame_seconds_total": round(exact_seconds, 6),
        "exact_endgame_win_certificate_attempts_total": win_certificate_attempts,
        "exact_endgame_win_certificate_solves_total": win_certificate_solves,
        "exact_endgame_win_certificate_nodes_total": win_certificate_nodes,
        "exact_endgame_win_certificate_seconds_total": round(
            win_certificate_seconds, 6
        ),
        "posterior_updates_total": posterior_updates,
        "posterior_particles_total": posterior_particles,
        "posterior_choice_survivors_total": posterior_choice_survivors,
        "posterior_effective_sample_size_sum": round(posterior_ess, 4),
        "posterior_sampling_seconds_total": round(posterior_seconds, 6),
        "posterior_fallbacks_total": posterior_fallbacks,
        "posterior_resampling_events_total": posterior_resampling_events,
        "posterior_proposal_normalizer_sum": round(posterior_proposal_normalizer, 8),
        "posterior_history_length_max": posterior_history_length_max,
        "posterior_valid_particles_total": posterior_valid_particles,
        "posterior_fallback_reasons": dict(sorted(posterior_fallback_reasons.items())),
        "resample_move_updates_total": resample_move_updates,
        "resample_move_complete_updates_total": resample_move_complete_updates,
        "resample_move_completion_fraction": round(resample_move_complete_updates / resample_move_updates, 4) if resample_move_updates else None,
        "resample_move_attempted_total": resample_move_attempted,
        "resample_move_accepted_total": resample_move_accepted,
        "resample_move_acceptance_fraction": round(resample_move_accepted / resample_move_attempted, 4) if resample_move_attempted else None,
        "resample_move_unique_before_mean": round(resample_move_unique_before_sum / resample_move_updates, 3) if resample_move_updates else None,
        "resample_move_unique_after_mean": round(resample_move_unique_after_sum / resample_move_updates, 3) if resample_move_updates else None,
        "resample_move_ess_before_mean": round(resample_move_ess_before_sum / resample_move_updates, 3) if resample_move_updates else None,
        "resample_move_ess_after_mean": round(resample_move_ess_after_sum / resample_move_updates, 3) if resample_move_updates else None,
        "draw_conditioned_updates_total": draw_conditioned_updates,
        "draw_conditioned_full_updates_total": draw_conditioned_full_updates,
        "draw_conditioned_full_update_fraction": round(draw_conditioned_full_updates / draw_conditioned_updates, 4) if draw_conditioned_updates else None,
        "bagless_wdl_certification_decisions_total": bagless_wdl_certification_decisions,
        "bagless_wdl_certification_attempts_total": bagless_wdl_certification_attempts,
        "bagless_wdl_certification_completions_total": bagless_wdl_certification_completions,
        "bagless_wdl_certification_changed_total": bagless_wdl_certification_changed,
        "bagless_wdl_certification_elapsed_ms_total": round(
            bagless_wdl_certification_elapsed_ms, 3
        ),
        "exact_small_bag_decisions_total": exact_small_bag_decisions,
        "exact_small_bag_worlds_total": exact_small_bag_worlds,
        "exact_small_bag_candidates_total": exact_small_bag_candidates,
        "exact_small_bag_score_guard_overrides_total": exact_small_bag_score_guard_overrides,
        "exact_small_bag_selected_not_equity_top_total": exact_small_bag_selected_not_equity_top,
        "exact_small_bag_elapsed_ms_total": round(exact_small_bag_elapsed_ms, 3),
        "early_rack_board_trajectory_decisions_total": early_rack_board_trajectory_decisions,
        "early_rack_board_trajectory_aborted_total": early_rack_board_trajectory_aborted,
        "early_rack_board_trajectory_worlds_total": early_rack_board_trajectory_worlds,
        "early_rack_board_trajectory_candidates_total": early_rack_board_trajectory_candidates,
        "early_rack_board_trajectory_score_guard_overrides_total": early_rack_board_trajectory_score_guard_overrides,
        "early_rack_board_trajectory_selected_not_equity_top_total": early_rack_board_trajectory_selected_not_equity_top,
        "early_rack_board_trajectory_elapsed_ms_total": round(
            early_rack_board_trajectory_elapsed_ms, 3
        ),
    }
