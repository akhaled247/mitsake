"""M-387 allocation schedule and transition isolation checks."""

import time

import pytest

from scripts import m386_fresh_position_paired_racing as m386
from scripts import m387_transition_robustness as m387


@pytest.mark.parametrize("transition", ["legacy", "legal_state"])
def test_m387_allocation_arms_use_96_calls_per_transition(monkeypatch, transition):
    observed = []

    def value(_view, candidate, _world, seed, deadline, passed_transition):
        observed.append(passed_transition)
        return float(candidate) + (seed % 3)

    monkeypatch.setattr(m387, "_value", value)
    candidates = list(range(12))
    unseen = list("ABCDEFGH")
    deadline = time.perf_counter() + 10
    methods = (
        m387._uniform(candidates, None, unseen, 2, 387, False, deadline, transition),
        m387._uniform(candidates, None, unseen, 2, 387, True, deadline, transition),
        m387._sequential(candidates, None, unseen, 2, 387, False, deadline, transition),
        m387._sequential(candidates, None, unseen, 2, 387, True, deadline, transition),
    )
    assert all(method["evaluations"] == 96 for method in methods)
    assert all(sum(method["counts"]) == 96 for method in methods)
    assert set(observed) == {transition}


def test_m387_stream_namespace_and_transition_labels_are_disjoint():
    row = {"seed": 20266819, "game_index": 0, "turn_index": 2}
    labels = [
        "discovery:legacy:paired_sequential",
        "discovery:legal_state:paired_sequential",
        "holdout:legacy",
        "holdout:legal_state",
    ]
    ids = [m387._seed(label, row) for label in labels]
    assert len(set(ids)) == len(ids)
    assert m386._stream_seed("holdout", row) not in ids


def test_m387_cohort_validation_rejects_wrong_frozen_source_hash(tmp_path, monkeypatch):
    trace = tmp_path / "trace.jsonl"
    audit = tmp_path / "audit.json"
    trace.write_text("{}\n", encoding="utf-8")
    audit.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(m387, "_sha256", lambda _path: "wrong-hash")
    with pytest.raises(ValueError, match="trace/audit hash"):
        m387._validate_inputs(trace, audit)
