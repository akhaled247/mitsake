from scripts import m1247_view_generation_audit as audit_module

GAMES = audit_module.GAMES
audit_records = audit_module.audit_records


def _complete_fixture(workers=1):
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.moves import pass_move

    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    seeds = [20302611 + i // 2 for i in range(GAMES)]
    progress = [
        {"record_type": "panel_start", "experiment_id": "M1247"},
        {"record_type": "panel_seed_schedule", "game_seeds": seeds},
    ]
    panel = {
        "experiment_id": "M1247",
        "scheduled_games": GAMES,
        "opponent_bot": "macondo-zig-auto",
        "opponent_version": "macondo-zig-v1.0.8+NWL23",
        "macondo_oracle": "siu",
        "siu_movetime_ms": 2000,
        "search_total_decision_deadline_ms": 2000.0,
        "search_decision_deadline_reserve_ms": 20.0,
        "siu_external_stop_reserve_ms": 20.0,
        "siu_external_stop_grace_ms": 100.0,
        "search_workers": workers,
        "siu_threads": workers,
        "seat_swap_pairs": True,
        "preserve_agent_racks": True,
        "turn_telemetry_includes_search_rack": False,
        "turn_telemetry_includes_macondo_rack": False,
        "games_detail": [{"index": i, "seed": seeds[i]} for i in range(GAMES)],
    }
    turns = []
    for i, seed in enumerate(seeds):
        game = Game.new(lexicon, seed=seed)
        if i % 2:
            game.racks[0], game.racks[1] = game.racks[1], game.racks[0]
        game_turns = []
        while not game.over:
            player = game.turn
            board_before = ["".join("." if tile is None else tile.token() for tile in row)
                            for row in game.board.grid]
            scores_before = list(game.scores)
            bag_before = len(game.bag)
            game.apply(pass_move())
            board_after = ["".join("." if tile is None else tile.token() for tile in row)
                           for row in game.board.grid]
            game_turns.append({
                "game_index": i, "seed": seed, "event_type": "completed_decision",
                "turn_index": len(game_turns), "player": player, "search_seat": i % 2,
                "agent_id": "search" if player == i % 2 else "macondo-zig-auto",
                "move_kind": "pass", "move_notation": "PASS",
                "move_score": game.scores[player] - scores_before[player],
                "decision_elapsed_ms": 5.0 if player == i % 2 else 8.0,
                "board_before": board_before, "board_after": board_after,
                "scores_before": scores_before, "scores_after": list(game.scores),
                "bag_count_before": bag_before, "bag_count_after": len(game.bag),
                "initial_search_rack_fingerprint": f"s{seed}",
                "initial_opponent_rack_fingerprint": f"o{seed}",
                "initial_remaining_bag_fingerprint": f"b{seed}",
                "game_over": game.over, "end_reason": game.end_reason,
            })
        progress.extend([
            {"record_type": "game_start", "game_index": i, "seed": seed},
            {"record_type": "game_complete", "game_index": i, "seed": seed,
             "row": {"seed": seed, "search_seat": i % 2, "truncated": False,
                     "end_reason": game.end_reason,
                     "mitsake_end_to_end_decision_wall_ms_by_decision": [5.0] * (len(game_turns) // 2),
                     "macondo_end_to_end_decision_wall_ms_by_decision": [8.0] * (len(game_turns) // 2)}},
        ])
        turns.extend(game_turns)
    return panel, progress, turns


def test_m1247_integrity_audit_excludes_outcome_fields():
    panel, progress, turns = _complete_fixture()
    audit = audit_records(panel, progress, turns)
    assert audit["stage"] == "integrity_pass"
    assert audit["strength_inference_permitted"] is False
    assert audit["outcome_fields_excluded"] is True
    assert not any(k in audit for k in ("wins", "draws", "losses", "mean_spread"))


def test_m1247_integrity_audit_rejects_decision_over_clock():
    panel, progress, turns = _complete_fixture()
    turns[0]["decision_elapsed_ms"] = 2200.1
    audit = audit_records(panel, progress, turns)
    assert audit["stage"] == "integrity_failed"
    assert audit["strength_inference_permitted"] is False


def test_integrity_audit_supports_matched_four_worker_panel(monkeypatch):
    monkeypatch.setattr(audit_module, "EXPECTED_WORKERS", 4)
    panel, progress, turns = _complete_fixture(workers=4)
    result = audit_records(panel, progress, turns)
    assert result["stage"] == "integrity_pass"
    panel["siu_threads"] = 1
    result = audit_records(panel, progress, turns)
    assert result["stage"] == "integrity_failed"
    assert "worker count mismatch; expected 4" in result["integrity_errors"]


def test_integrity_audit_checks_pinned_siu_model(monkeypatch):
    monkeypatch.setattr(audit_module, "EXPECTED_SIU_MODEL", "macondo-tf")
    panel, progress, turns = _complete_fixture()
    panel["siu_model"] = "macondo-tf"
    assert audit_records(panel, progress, turns)["stage"] == "integrity_pass"
    panel["siu_model"] = "default"
    result = audit_records(panel, progress, turns)
    assert result["stage"] == "integrity_failed"
    assert "SIU model mismatch; expected macondo-tf" in result["integrity_errors"]
