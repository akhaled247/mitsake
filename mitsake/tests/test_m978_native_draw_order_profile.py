from types import SimpleNamespace

from scripts.m978_native_draw_order_profile import audit


def test_variable_root_count_complete_work():
    stats = SimpleNamespace(
        depth2_candidate_root_ids=list(range(19)),
        depth2_candidate_visits=[8] * 19,
        depth2_trials_full=152,
        simulations=152,
        depth2_trials_fallback_depth1=0,
        depth2_cap_hit=False,
    )
    check = audit(stats, 123, 0, 0, "control")
    assert check["root_count"] == 19
    assert check["failed_fields"] == []


def test_failed_fields_record_actual_values():
    stats = SimpleNamespace(
        depth2_candidate_root_ids=[1, 2],
        depth2_candidate_visits=[8],
        depth2_trials_full=15,
        simulations=16,
        depth2_trials_fallback_depth1=1,
        depth2_cap_hit=True,
    )
    check = audit(stats, 0, 0, 0, "control")
    assert set(check["failed_fields"]) == {
        "visits_length", "full_trials", "fallback", "cap_hit", "wall_ns",
    }
    assert check["full_trials"] == 15
    assert check["visits"] == [8]
