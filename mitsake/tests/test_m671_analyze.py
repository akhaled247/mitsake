from __future__ import annotations

from scripts.m671_analyze import config_checks, screen_futility_stop


def _panel(arm: str) -> dict:
    treatment = arm == "treatment"
    seed = 20296128
    return {
        "experiment_id": f"M-671_screen_{arm}",
        "games": 1,
        "scheduled_games": 1,
        "games_detail": [{"seed": seed, "truncated": False, "end_reason": "playout"}],
        "truncated_games": 0,
        "search_candidate_pool": "equity4_score8_budget96" if treatment else "equity",
        "candidates": 12 if treatment else 6,
        "trials": 8 if treatment else 4,
        "search_rollout_depth": 2 if treatment else 1,
        "search_rollout_depth_ms_cap": 1200.0,
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_exact_endgame_tile_threshold": 6,
        "search_opponent_rack_model": "uniform",
        "search_depth2_objective": "spread",
        "search_depth2_transition": "legacy",
        "search_depth2_rack_sampling": "uniform",
        "search_depth2_allocator": "uniform",
        "search_clock_policy": "flat",
        "search_reject_score_sacrifice_override": True,
        "search_total_decision_deadline_ms": None,
        "search_decision_deadline_reserve_ms": 0.0,
        "search_cooperative_movegen_deadline": False,
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "opponent_bot": "macondo-simming",
    }


def test_m671_config_integrity_accepts_registered_arms() -> None:
    seeds = {20296128}
    assert all(config_checks(_panel(arm), arm, seeds).values() for arm in ("control", "treatment"))


def test_m671_config_integrity_rejects_wrong_pool_and_clock() -> None:
    panel = _panel("treatment")
    panel["search_candidate_pool"] = "equity_score_union"
    panel["search_rollout_depth_ms_cap"] = 6000.0
    checks = config_checks(panel, "treatment", {20296128})
    assert checks["arm_config"] is False
    assert checks["common_clock"] is False


def test_m671_screen_futility_requires_all_five_losses_and_large_mean_loss() -> None:
    assert screen_futility_stop([-50, -41, -44, -60, -45])
    assert not screen_futility_stop([-50, -41, -44, -60, 1])
    assert not screen_futility_stop([-20, -30, -40, -50, -59])
    assert not screen_futility_stop([-100, -100, -100, -100])
