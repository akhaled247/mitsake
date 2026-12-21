import json

import pytest

from scripts.m1084_magpie_strength_panel import (
    audit_search_provenance,
    bootstrap_summary,
    cluster_outcome,
)


def _game(seed, seat, winner, spread):
    return {
        "source_seed": seed,
        "magpie_seat": seat,
        "winner": winner,
        "spread": spread,
        "forfeit_player": None,
        "end_reason": "playout",
        "charged_game_wall_ms_by_engine": {
            "MAGPIE": 1000.0 + seat,
            "Mitsake champion": 500.0 + seat,
        },
    }


def test_cluster_uses_candidate_identity_across_seat_swap():
    result = cluster_outcome([
        _game(80, 1, 0, 12),
        _game(80, 0, 0, 8),
    ])
    assert result["magpie_match_points"] == 0.5
    assert result["magpie_wins"] == 1
    assert result["magpie_losses"] == 1
    assert result["magpie_mean_spread"] == -2.0


def test_bootstrap_reports_seed_cluster_interval_and_resource_totals():
    first = cluster_outcome([_game(81, 1, 1, 10), _game(81, 0, 0, 5)])
    second = cluster_outcome([_game(82, 1, 1, 20), _game(82, 0, 1, 5)])
    result = bootstrap_summary([first, second])
    assert result["clusters"] == 2
    assert result["games"] == 4
    assert result["magpie_score_rate"] == 0.75
    assert result["paired_score_rate_delta_ci95_cluster_bootstrap"][1] > 0
    assert result["charged_wall_total_ms"]["MAGPIE"] == 4002.0


def test_search_provenance_requires_native_unseen_and_finished_exact(tmp_path):
    trace = tmp_path / "trace.jsonl"
    rows = [
        {"event_type": "completed_decision", "actor": "MAGPIE",
         "public_view_before": {"bag_count": 5},
         "search_provenance": {"mode": "monte_carlo_native_unseen", "iterations": 12,
                               "rack_policy": "magpie_native_random_unseen"}},
        {"event_type": "completed_decision", "actor": "MAGPIE",
         "public_view_before": {"bag_count": 0},
         "search_provenance": {"mode": "exact_bag_empty", "exact_complete": True,
                               "status": "finished", "rack_policy": "publicly_deduced_empty_bag"}},
    ]
    trace.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    assert audit_search_provenance(trace) == {"magpie_decisions": 2, "finished_exact_decisions": 1}
    rows[1]["search_provenance"]["exact_complete"] = False
    trace.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    with pytest.raises(ValueError, match="incomplete exact-search provenance"):
        audit_search_provenance(trace)
