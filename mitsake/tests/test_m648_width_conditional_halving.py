import pytest

from scripts.m648_width_conditional_halving import _extra_world_counts


@pytest.mark.parametrize("width", range(8, 13))
def test_m648_sequential_halving_uses_exact_equal_call_budget_for_width(width):
    survivors = [f"a{i}" for i in range((width + 1) // 2)]
    extras = _extra_world_counts(width, survivors)
    assert sum(extras.values()) == 2 * width
    assert all(count >= 1 for count in extras.values())
    treatment_total = 6 * width + sum(extras.values())
    control_total = 8 * width
    assert treatment_total == control_total


def test_m648_remainder_calls_go_to_earlier_ranked_survivors():
    extras = _extra_world_counts(9, ["best", "second", "third", "fourth", "fifth"])
    assert extras == {"best": 4, "second": 4, "third": 4, "fourth": 3, "fifth": 3}


def test_m648_rejects_out_of_range_width_and_empty_survivors():
    with pytest.raises(ValueError):
        _extra_world_counts(7, ["x"])
    with pytest.raises(ValueError):
        _extra_world_counts(8, [])
