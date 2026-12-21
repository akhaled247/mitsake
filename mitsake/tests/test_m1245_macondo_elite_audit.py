from __future__ import annotations

import json

from scripts.m1245_macondo_elite_audit import BASE_SEED, GAMES, NWL23_KLV2_SHA256, OPPONENT_VERSION, audit_records, main


def _fixture(overrun: bool = False):
    progress = [
        {"record_type": "panel_start", "experiment_id": "M1245", "base_seed": BASE_SEED, "games": GAMES},
        {"record_type": "panel_seed_schedule", "game_seeds": [BASE_SEED + i // 2 for i in range(GAMES)]},
    ]
    panel_games = []
    turns = []
    for index in range(GAMES):
        seed = BASE_SEED + index // 2
        seat = index % 2
        progress.append({"record_type": "game_start", "game_index": index, "seed": seed})
        score_search = (400, 410, 390)[index % 3]
        score_macondo = (390, 410, 400)[index % 3]
        search_times = [1101.0 if overrun and index == 0 else 100.0]
        macondo_times = [120.0]
        row = {
            "seed": seed,
            "search_seat": seat,
            "score_search": score_search,
            "score_opponent": score_macondo,
            "spread_search": score_search - score_macondo,
            "end_reason": "playout",
            "truncated": False,
            "mitsake_end_to_end_decision_wall_ms_by_decision": search_times,
            "mitsake_end_to_end_decision_wall_ms_total": sum(search_times),
            "macondo_end_to_end_decision_wall_ms_by_decision": macondo_times,
            "macondo_end_to_end_decision_wall_ms_total": sum(macondo_times),
        }
        progress.append({"record_type": "game_complete", "game_index": index, "seed": seed, "row": row})
        outcome = 1.0 if score_search > score_macondo else 0.5 if score_search == score_macondo else 0.0
        panel_games.append({"index": index, "seed": seed, "score_a": score_search, "score_b": score_macondo, "outcome_a": outcome})
        fingerprints = (f"rack-a-{seed}", f"rack-b-{seed}", f"bag-{seed}")
        player_scores = [score_search, score_macondo] if seat == 0 else [score_macondo, score_search]
        empty_board = ["." * 15 for _ in range(15)]
        for player in (0, 1):
            is_search = player == seat
            agent_id = "search" if is_search else "macondo-zig-auto"
            elapsed = search_times[0] if is_search else macondo_times[0]
            scores_before = [0, 0] if player == 0 else [player_scores[0], 0]
            scores_after = [player_scores[0], 0] if player == 0 else player_scores
            turns.append({
                "event_type": "completed_decision",
                "game_index": index,
                "seed": seed,
                "search_seat": seat,
                "player": player,
                "agent_id": agent_id,
                "turn_index": player,
                "decision_elapsed_ms": elapsed,
                "board_before": empty_board,
                "board_after": empty_board,
                "scores_before": scores_before,
                "scores_after": scores_after,
                "game_over": player == 1,
                "end_reason": "playout" if player == 1 else None,
                "initial_search_rack_fingerprint": fingerprints[0],
                "initial_opponent_rack_fingerprint": fingerprints[1],
                "initial_remaining_bag_fingerprint": fingerprints[2],
            })
    panel = {
        "experiment_id": "M1245",
        "scheduled_games": GAMES,
        "opponent_bot": "macondo-zig-auto",
        "macondo_oracle": "siu",
        "opponent_version": OPPONENT_VERSION,
        "search_total_decision_deadline_ms": 1000.0,
        "siu_movetime_ms": 1000,
        "search_workers": 1,
        "siu_threads": 1,
        "seat_swap_pairs": True,
        "preserve_agent_racks": True,
        "turn_telemetry_includes_search_rack": False,
        "turn_telemetry_includes_macondo_rack": False,
        "candidates": 6,
        "trials": 4,
        "search_rollout_depth": 1,
        "search_rollout_utility": "legacy",
        "search_reply_eval": "max_score",
        "lexicon": "NWL23",
        "search_nwl23_klv2_loaded": True,
        "search_nwl23_klv2_sha256": NWL23_KLV2_SHA256,
        "games_detail": panel_games,
    }
    return panel, progress, turns


def test_m1245_audit_passes_complete_pair_schedule_and_computes_cluster_result():
    panel, progress, turns = _fixture()
    result = audit_records(panel, progress, turns)
    assert result["stage"] == "integrity_pass_strength_summary_complete"
    assert result["wins"] + result["draws"] + result["losses"] == GAMES
    assert len(result["cluster_match_points"]) == 100
    assert len(result["match_point_rate_cluster_bootstrap_95ci"]) == 2


def test_m1245_audit_withholds_strength_result_after_one_overrun():
    panel, progress, turns = _fixture(overrun=True)
    result = audit_records(panel, progress, turns)
    assert result["stage"] == "integrity_failed"
    assert not result["strength_inference_permitted"]
    assert any("clock limit exceeded" in error for error in result["integrity_errors"])
    assert "match_point_rate" not in result


def test_m1245_audit_rejects_missing_nwl23_klv2_leave_table():
    panel, progress, turns = _fixture()
    panel["search_nwl23_klv2_loaded"] = False
    result = audit_records(panel, progress, turns)
    assert result["stage"] == "integrity_failed"
    assert any("KLV2 leave table" in error for error in result["integrity_errors"])
    assert "match_point_rate" not in result


def test_m1245_audit_rejects_different_nwl23_klv2_data():
    panel, progress, turns = _fixture()
    panel["search_nwl23_klv2_sha256"] = "0" * 64
    result = audit_records(panel, progress, turns)
    assert result["stage"] == "integrity_failed"
    assert any("KLV2 leave table hash mismatch" in error for error in result["integrity_errors"])
    assert "match_point_rate" not in result


def test_m1245_audit_rejects_discontinuous_persisted_board_trace():
    panel, progress, turns = _fixture()
    turns[1]["board_before"] = ["A" + "." * 14] + turns[1]["board_before"][1:]
    result = audit_records(panel, progress, turns)
    assert result["stage"] == "integrity_failed"
    assert any("board/score discontinuity" in error for error in result["integrity_errors"])
    assert "match_point_rate" not in result


def test_m1245_audit_cli_reads_persisted_inputs_and_writes_hashed_result(tmp_path):
    panel, progress, turns = _fixture()
    panel_path = tmp_path / "panel.json"
    progress_path = tmp_path / "progress.jsonl"
    turns_path = tmp_path / "turns.jsonl"
    output_path = tmp_path / "audit.json"
    panel_path.write_text(json.dumps(panel), encoding="utf-8")
    progress_path.write_text("".join(json.dumps(row) + "\n" for row in progress), encoding="utf-8")
    turns_path.write_text("".join(json.dumps(row) + "\n" for row in turns), encoding="utf-8")
    assert main([
        "--panel", str(panel_path), "--progress", str(progress_path),
        "--turns", str(turns_path), "--out", str(output_path),
    ]) == 0
    result = json.loads(output_path.read_text(encoding="utf-8"))
    assert result["stage"] == "integrity_pass_strength_summary_complete"
    assert set(result["inputs"]) == {"panel_sha256", "progress_sha256", "turns_sha256", "paths"}
