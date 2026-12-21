from types import SimpleNamespace

import pytest

from scripts.m980_native_draw_order_profile import audit, dispatch_check, make_agent, summarize


@pytest.mark.parametrize("n", [12, 17, 24])
def test_native_complete_variable_root_work(n):
    stats = SimpleNamespace(
        depth2_candidate_root_ids=[str(i) for i in range(n)],
        depth2_candidate_visits=[8] * n,
        depth2_trials_full=8 * n,
        depth2_trials_fallback_depth1=0,
        depth2_cap_hit=False,
        native_search_call_ms=35.0,
        rollout_depth_used=2,
    )
    check, census = audit(stats, 123)
    assert check["failed_checks"] == []
    assert len(census[0]) == n
    assert check["counters"]["sum_visits"] == 8 * n


def test_missing_trace_or_native_call_fails_without_exposing_identity():
    stats = SimpleNamespace(
        depth2_candidate_root_ids=[], depth2_candidate_visits=[],
        depth2_trials_full=136, depth2_trials_fallback_depth1=0,
        depth2_cap_hit=False, native_search_call_ms=0, rollout_depth_used=0,
    )
    check, census = audit(stats, 123)
    assert census is None
    assert {"root_count", "visit_length", "visits_eight", "native_call",
            "rollout_depth"} <= set(check["failed_checks"])

    stats.depth2_candidate_root_ids = ["private-identity"] * 12
    stats.depth2_candidate_visits = [8] * 12
    check, _ = audit(stats, 123)
    assert "private-identity" not in repr(check)


def test_dispatch_with_required_settings_uses_rust(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    agent = make_agent(980000)
    assert agent.isolated_trial_sampling is False
    assert agent.decision_trace is True
    assert dispatch_check(agent) == {
        "rust_engine_enabled": True, "rust_rollout_eligible": True,
    }


def test_summary_gate_and_missing_pair():
    pairs = [{"position_index": i, "repeat": r,
              "control": {"wall_ns": 100, "full_trials": 96},
              "treatment": {"wall_ns": 90, "full_trials": 96}}
             for i in range(20) for r in range(3)]
    result = summarize(pairs)
    assert result["verdict"] == "EVALUATE_MORE"
    assert result["position_bootstrap_ci95"] == pytest.approx([0.9, 0.9])
    assert result["total_full_trials_by_arm"] == {"control": 5760, "treatment": 5760}
    with pytest.raises(RuntimeError, match="incomplete"):
        summarize(pairs[:-1])
