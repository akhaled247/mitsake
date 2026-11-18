from __future__ import annotations

from scripts.m649_analyze_screen import analyze_panels


def _panel(reply: str, shift: float) -> dict:
    panel = {
        "games": 10,
        "scheduled_games": 10,
        "search_rollout_depth": 2,
        "candidates": 12,
        "trials": 8,
        "search_rollout_depth_ms_cap": 1200.0,
        "search_exact_endgame_tile_threshold": 6,
        "search_depth2_objective": "spread",
        "search_depth2_transition": "legacy",
        "search_rollout_utility": "legacy",
        "search_candidate_pool": "equity_score_union",
        "search_opponent_rack_model": "uniform",
        "search_depth2_rack_sampling": "uniform",
        "search_depth2_allocator": "uniform",
        "search_clock_policy": "flat",
        "search_depth2_reply_topk": 0,
        "search_depth2_reply_tau": 10.0,
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "seat_swap_pairs": True,
        "search_total_decision_deadline_ms": None,
        "search_decision_deadline_reserve_ms": 0.0,
        "search_cooperative_movegen_deadline": False,
        "search_reply_eval": reply,
        "truncated_games": 0,
        "mean_spread": shift,
        "spread_ci95": [0.0, 1.0],
        "total_wall_seconds": 1.0,
        "games_detail": [],
    }
    for seed in range(20271223, 20271228):
        for index, starts in ((0, True), (1, False)):
            panel["games_detail"].append({
                "seed": seed,
                "index": index,
                "agent_a_starts": starts,
                "spread_search": shift,
                "truncated": False,
                "end_reason": "playout",
            })
    return panel


def test_pairs_by_seed_and_seat_swapped_index():
    result = analyze_panels(
        _panel("max_score", 0.0),
        _panel("equity_softmax_phase_stream", 10.0),
    )
    assert result["integrity_passed"]
    assert result["mean_treatment_minus_control"] == 10.0
    assert result["screen_pass"]


def test_integrity_failure_seals_outcome_statistics():
    control = _panel("max_score", 0.0)
    treatment = _panel("equity_softmax_phase_stream", 100.0)
    treatment["games_detail"].pop()
    result = analyze_panels(control, treatment)
    assert not result["integrity_passed"]
    assert "mean_treatment_minus_control" not in result
