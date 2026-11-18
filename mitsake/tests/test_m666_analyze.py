import json

import pytest

from scripts.m666_analyze import SEEDS, analyze, load_panel


def panel(threshold, spread_adjust=0):
    rows = []
    for seed in SEEDS:
        for side in range(2):
            rows.append({
                "seed": seed,
                "pairing_key": seed,
                "index": (seed - SEEDS[0]) * 2 + side,
                "agent_a_starts": bool(side),
                "spread_search": float(seed % 7 + side + spread_adjust),
                "truncated": False,
                "end_reason": "consecutive_scoreless_turns",
                "decision_deadline_overrun_count": 0,
                "illegal_move_count": 0,
            })
    return {
        "games": 40,
        "scheduled_games": 40,
        "truncated_games": 0,
        "opponent_bot": "macondo-simming",
        "search_exact_endgame_tile_threshold": threshold,
        "search_total_decision_deadline_ms": 2000.0,
        "search_decision_deadline_reserve_ms": 50.0,
        "search_cooperative_movegen_deadline": True,
        "search_candidate_pool": "equity4_score8_budget96",
        "search_depth2_objective": "spread",
        "search_depth2_transition": "legacy",
        "search_depth2_rack_sampling": "uniform",
        "search_depth2_allocator": "uniform",
        "search_opponent_rack_model": "uniform",
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_rollout_depth": 2,
        "search_rollout_depth_ms_cap": 1200.0,
        "seat_swap_pairs": True,
        "preserve_agent_racks": False,
        "mean_spread": sum(row["spread_search"] for row in rows) / 40,
        "wins": 40,
        "draws": 0,
        "losses": 0,
        "games_detail": rows,
    }


def test_m666_analyzer_checks_pairing_and_computes_paired_seed_deltas(tmp_path):
    control_path = tmp_path / "control.json"
    treatment_path = tmp_path / "treatment.json"
    control_path.write_text(json.dumps(panel(6)), encoding="utf-8")
    treatment_path.write_text(json.dumps(panel(8, 9)), encoding="utf-8")
    result = analyze(load_panel(control_path, 6), load_panel(treatment_path, 8))
    assert result["seed_groups"] == 20
    assert result["paired_mean_spread_delta_treatment_minus_control"] == 9
    assert result["advancement_gate"]["passed"]


def test_m666_analyzer_rejects_unpaired_seats(tmp_path):
    control_path = tmp_path / "control.json"
    bad = panel(6)
    bad["games_detail"][1]["agent_a_starts"] = False
    control_path.write_text(json.dumps(bad), encoding="utf-8")
    with pytest.raises(ValueError, match="seat swap mismatch"):
        load_panel(control_path, 6)
