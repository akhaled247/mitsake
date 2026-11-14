"""M-385 fixed-budget schedule checks without Scrabble evaluation data."""

import time

from scripts import m385_low_budget_paired_racing as m385


def test_m385_four_algorithms_use_exactly_96_discovery_evaluations(monkeypatch):
    monkeypatch.setattr(
        m385,
        "_value",
        lambda _view, candidate, _world, seed, _deadline: float(candidate) + (seed % 3),
    )
    candidates = list(range(12))
    unseen = ["A", "B", "C", "D", "E", "F", "G", "H"]
    deadline = time.perf_counter() + 10.0

    independent_uniform = m385._uniform(candidates, None, unseen, 2, 385, False, deadline)
    paired_uniform = m385._uniform(candidates, None, unseen, 2, 385, True, deadline)
    independent_seq = m385._sequential(candidates, None, unseen, 2, 386, False, deadline)
    paired_seq = m385._sequential(candidates, None, unseen, 2, 386, True, deadline)

    for method in (independent_uniform, paired_uniform, independent_seq, paired_seq):
        assert method["evaluations"] == 96
        assert sum(method["counts"]) == 96
    assert independent_uniform["counts"] == [8] * 12
    assert paired_uniform["counts"] == [8] * 12
    assert sorted(independent_seq["counts"]) == [2] * 6 + [6] * 3 + [14] + [26] * 2
    assert sorted(paired_seq["counts"]) == [2] * 6 + [6] * 3 + [14] + [26] * 2
    assert len(independent_seq["finalists"]) == 1
    assert len(paired_seq["finalists"]) == 1
