from scrabble_engine.root_census_audit import audit_root_census


def _native_turn(*visits, schema="native-depth2-root-work-v1"):
    candidates = [{"observed_trials": visit, "mean_utility": 1.0} for visit in visits]
    return {
        "agent_id": "search",
        "search_decision_diagnostics": {
            "schema": schema,
            "candidate_count": len(candidates),
            "candidates": candidates,
        },
    }


def _endgame_turn():
    return {
        "agent_id": "search",
        "search_decision_diagnostics": {
            "schema": "exact-endgame-decision-v1",
            "candidate_count": 0,
            "candidates": [],
        },
    }


def _empty_candidates_turn():
    return {
        "agent_id": "search",
        "search_decision_diagnostics": {
            "schema": "native-depth2-root-work-v1",
            "candidate_count": 0,
            "candidates": [],
        },
    }


def test_census_continues_after_early_visit_quota_violation():
    turns = [
        _native_turn(8, 8),
        _native_turn(7, 8),
        _native_turn(8, 8),
    ]
    result = audit_root_census(
        turns,
        {"depth2_trials_full": 47, "depth2_cap_hits": 1, "depth2_trials_fallback_depth1": 1},
    )
    assert result.scanned_all_turns is True
    assert len(result.turn_observations) == 3
    assert [row.visit_sum for row in result.turn_observations] == [16, 15, 16]
    assert result.observed_root_visits == 47
    assert result.native_depth2_decisions == 3
    assert result.per_root_visit_quota_ok is False
    assert result.visit_total_reconciles is True
    assert result.cap_fallback_ok is False
    assert "per_root_visit_quota" in result.reasons
    assert "cap_fallback_nonzero" in result.reasons
    assert "visit_total_mismatch" not in result.reasons
    assert result.census_integrity_ok is False


def test_visit_total_reconcile_uses_complete_sum_not_prefix():
    turns = [_native_turn(8, 8), _native_turn(7), _native_turn(8)]
    complete = 8 + 8 + 7 + 8
    prefix_before_violation = 16
    result = audit_root_census(
        turns,
        {"depth2_trials_full": complete, "depth2_cap_hits": 0, "depth2_trials_fallback_depth1": 0},
    )
    assert result.observed_root_visits == complete
    assert result.observed_root_visits != prefix_before_violation
    assert result.visit_total_reconciles is True
    assert result.cap_fallback_ok is True
    assert result.per_root_visit_quota_ok is False


def test_cap_fallback_check_is_independent_of_visit_total():
    turns = [_native_turn(8), _native_turn(8)]
    matching = audit_root_census(
        turns,
        {"depth2_trials_full": 16, "depth2_cap_hits": 1, "depth2_trials_fallback_depth1": 1},
    )
    assert matching.visit_total_reconciles is True
    assert matching.cap_fallback_ok is False
    assert matching.per_root_visit_quota_ok is True

    mismatched = audit_root_census(
        turns,
        {"depth2_trials_full": 99, "depth2_cap_hits": 0, "depth2_trials_fallback_depth1": 0},
    )
    assert mismatched.visit_total_reconciles is False
    assert mismatched.cap_fallback_ok is True
    assert "visit_total_mismatch" in mismatched.reasons
    assert "cap_fallback_nonzero" not in mismatched.reasons


def test_malformed_candidates_do_not_stop_later_turns():
    bad_list = {
        "search_decision_diagnostics": {
            "schema": "native-depth2-root-work-v1",
            "candidate_count": 2,
            "candidates": "not-a-list",
        }
    }
    missing_visits = {
        "search_decision_diagnostics": {
            "schema": "native-depth2-root-work-v1",
            "candidate_count": 1,
            "candidates": [{"mean_utility": 0.5}],
        }
    }
    result = audit_root_census(
        [bad_list, missing_visits, _native_turn(8, 8)],
        {"depth2_trials_full": 16, "depth2_cap_hits": 0, "depth2_trials_fallback_depth1": 0},
    )
    assert result.scanned_all_turns is True
    assert len(result.turn_observations) == 3
    assert result.turn_observations[2].visit_sum == 16
    assert result.observed_root_visits == 16
    assert result.native_depth2_decisions == 2
    assert result.records_well_formed is False
    assert result.per_root_visit_quota_ok is False
    assert result.visit_total_reconciles is True
    assert "malformed_candidate_list" in result.reasons
    assert "malformed_observed_trials" in result.reasons


def test_non_mapping_turn_and_missing_game_are_recorded():
    result = audit_root_census(["not-a-turn", _native_turn(8)], game=None)
    assert result.scanned_all_turns is True
    assert result.observed_root_visits == 8
    assert result.native_depth2_decisions == 1
    assert result.records_well_formed is False
    assert result.visit_total_reconciles is False
    assert result.cap_fallback_ok is False
    assert "search_turn_not_mapping" in result.reasons
    assert "missing_or_malformed_game" in result.reasons


def test_exact_endgame_and_empty_candidates_are_skipped_from_visit_totals():
    result = audit_root_census(
        [_endgame_turn(), _empty_candidates_turn(), _native_turn(8)],
        {"depth2_trials_full": 8, "depth2_cap_hits": 0, "depth2_trials_fallback_depth1": 0},
    )
    assert [row.counted_as_native_depth2 for row in result.turn_observations] == [False, False, True]
    assert result.observed_root_visits == 8
    assert result.native_depth2_decisions == 1
    assert result.census_integrity_ok is True
    assert result.as_dict()["census_integrity_ok"] is True
