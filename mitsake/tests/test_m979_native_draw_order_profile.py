from types import SimpleNamespace

import pytest

from scripts.m979_native_draw_order_profile import audit, summarize


@pytest.mark.parametrize("n", [12, 17, 24])
def test_variable_root_complete_work(n):
    stats = SimpleNamespace(
        depth2_candidate_root_ids=[str(i) for i in range(n)],
        depth2_candidate_visits=[8] * n,
        depth2_trials_full=8 * n,
        depth2_trials_fallback_depth1=0,
        depth2_cap_hit=False,
        simulations=96,
    )
    check, census = audit(stats, 123)
    assert check["failed_checks"] == []
    assert check["counters"]["sum_visits"] == 8 * n
    assert len(census[0]) == n


def test_failures_record_counters_without_identity_or_action():
    stats = SimpleNamespace(
        depth2_candidate_root_ids=["secret"],
        depth2_candidate_visits=[7],
        depth2_trials_full=136,
        depth2_trials_fallback_depth1=2,
        depth2_cap_hit=True,
    )
    check, census = audit(stats, 0)
    assert census is None
    assert {"trace", "root_count", "visits_eight", "full_trials", "visit_sum",
            "fallback", "cap", "wall"} <= set(check["failed_checks"])
    assert check["counters"]["full_trials"] == 136
    assert check["counters"]["sum_visits"] == 7
    assert "secret" not in repr(check)


def test_empty_trace_does_not_pass_even_with_full_work():
    stats = SimpleNamespace(depth2_candidate_root_ids=[], depth2_candidate_visits=[],
                            depth2_trials_full=136, depth2_trials_fallback_depth1=0,
                            depth2_cap_hit=False)
    check, _ = audit(stats, 123)
    assert "trace" in check["failed_checks"]
    assert check["counters"]["full_trials"] == 136


def test_summary_gate_and_complete_pair_requirement():
    pairs = [{"position_index": i, "repeat": r,
              "control": {"wall_ns": 100}, "treatment": {"wall_ns": 90}}
             for i in range(20) for r in range(3)]
    result = summarize(pairs)
    assert result["verdict"] == "EVALUATE_MORE"
    assert result["position_bootstrap_ci95"] == pytest.approx([0.9, 0.9])
    with pytest.raises(RuntimeError, match="incomplete"):
        summarize(pairs[:-1])
