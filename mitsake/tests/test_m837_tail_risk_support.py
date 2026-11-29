import pytest

from scripts.m837_tail_risk_support import lower_tail_mean, support_indices


def test_lower_tail_uses_mean_of_worst_two_of_sixteen():
    assert lower_tail_mean(list(range(16))) == 0.5


def test_lower_tail_rejects_wrong_width_and_nonfinite_values():
    with pytest.raises(ValueError, match="16 finite"):
        lower_tail_mean([1.0] * 15)
    with pytest.raises(ValueError, match="16 finite"):
        lower_tail_mean([1.0] * 15 + [float("nan")])


def test_support_keeps_base_twelve_and_four_best_tail_candidates():
    tails = [float(i) for i in range(24)]
    control, treatment = support_indices(tails)
    assert control == list(range(16))
    assert treatment == list(range(12)) + [23, 22, 21, 20]
    assert len(treatment) == len(set(treatment)) == 16


def test_support_ties_break_by_equity_score_union_order():
    control, treatment = support_indices([0.0] * 24)
    assert control == list(range(16))
    assert treatment == list(range(16))

