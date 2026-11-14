"""M-386 fixed-budget schedule checks without game or rack data."""

import time

from scripts import m385_low_budget_paired_racing as m385
from scripts import m386_fresh_position_paired_racing as m386


def test_m386_four_methods_keep_the_96_evaluation_budget(monkeypatch):
    monkeypatch.setattr(
        m386,
        "_value",
        lambda _view, candidate, _world, seed, _deadline: float(candidate) + seed % 5,
    )
    candidates = list(range(12))
    unseen = ["A", "B", "C", "D", "E", "F", "G", "H"]
    deadline = time.perf_counter() + 10.0
    methods = (
        m386._uniform(candidates, None, unseen, 2, 386, False, deadline),
        m386._uniform(candidates, None, unseen, 2, 386, True, deadline),
        m386._sequential(candidates, None, unseen, 2, 386, False, deadline),
        m386._sequential(candidates, None, unseen, 2, 386, True, deadline),
    )
    assert all(method["evaluations"] == 96 for method in methods)
    assert all(sum(method["counts"]) == 96 for method in methods)
    assert methods[0]["counts"] == [8] * 12
    assert methods[1]["counts"] == [8] * 12
    assert sorted(methods[2]["counts"]) == [2] * 6 + [6] * 3 + [14] + [26] * 2
    assert sorted(methods[3]["counts"]) == [2] * 6 + [6] * 3 + [14] + [26] * 2


def test_m386_random_stream_namespace_is_independent_from_m385():
    root = {"seed": 20266819, "game_index": 0, "turn_index": 1}
    assert m386._stream_seed("holdout", root) != m385._stream_seed("holdout", root)


def test_m386_cohort_validator_rejects_stale_experiment_id():
    audit = {
        "experiment_id": "M-377-observation",
        "integrity_pass": True,
        "summary": {"scheduled_games": 40, "completed_valid_games": 40},
    }
    try:
        m386._validate_cohort(audit, [])
    except ValueError as exc:
        assert "M-310 M-386" in str(exc)
    else:
        raise AssertionError("stale audit must be rejected")
