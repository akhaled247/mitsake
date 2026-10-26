"""Locked EX-029 and EX-030 gates. No replay."""

from scripts.ex028_reply_calibration import champion_defaults_ok
from scripts.ex029_ex030_position_ranks import budget_summary, mean_of, rank_label, sampling_signal


def test_champion_defaults_stay_off():
    assert champion_defaults_ok()


def test_rank_shift_uses_the_ex026_fraction():
    assert rank_label(0.20) == "RANK_SHIFT"
    assert rank_label(0.199) == "NO_RANK_SHIFT"


def test_sampling_signal_uses_either_ex026_bar():
    assert sampling_signal(0.20, 0.0) == "SIGNAL"
    assert sampling_signal(0.0, 0.10) == "SIGNAL"
    assert sampling_signal(0.199, 0.099) == "NO_SIGNAL"


def test_budget_summary_counts_notation_and_overrides():
    rows = [
        {
            "left": "A",
            "right": "B",
            "left_index": 1,
            "right_index": 0,
        },
        {
            "left": "A",
            "right": "A",
            "left_index": 0,
            "right_index": 0,
        },
    ]
    summary = budget_summary(rows, "left", "right")
    assert summary["notation_changes"] == 1
    assert summary["independent_override_rate"] == 0.5
    assert summary["shared_override_rate"] == 0.0
    assert summary["label"] == "SIGNAL"


def test_two_trial_mean_is_the_arithmetic_mean():
    assert mean_of([1.0, 3.0]) == 2.0
