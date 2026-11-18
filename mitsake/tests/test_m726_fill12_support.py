import pytest

from scrabble_engine.m726_fill12_support import (
    DISCOVERY_BUDGET,
    TOTAL_CALLS,
    balanced_counts,
    compare_supports,
    requested_support,
    validate_support,
)


@pytest.mark.parametrize("n", [1, 8, 11, 12])
def test_balanced_allocation_spends_exact_calls_even_when_control_underfills(n):
    counts = balanced_counts(n)
    assert len(counts) == n
    assert sum(counts) == DISCOVERY_BUDGET
    assert max(counts) - min(counts) <= 1


def test_support_validation_allows_underfilled_control_but_requires_fill12_treatment():
    legal = list(range(20))
    result = validate_support(legal, legal[::-1], list(range(11)), list(range(12)))
    assert result["passed"] and result["control_action_count"] == 11
    with pytest.raises(ValueError, match="integrity failure"):
        validate_support(legal, legal, list(range(12)), list(range(11)))


def test_requested_support_applies_post_union_search_width_cap():
    assert requested_support(tuple(range(24))) == tuple(range(12))
    assert requested_support(tuple(range(9))) == tuple(range(9))


def test_equal_call_comparison_uses_shared_discovery_and_independent_paired_validation():
    control, treatment = list(range(11)), list(range(1, 13))
    discovery = [(f"d{i}", i) for i in range(18)]
    validation = [(f"v{i}", i + 100) for i in range(128)]
    seen = []

    def evaluate(action, world):
        seen.append((action, world[0]))
        return float(action)

    result = compare_supports(control, treatment, discovery, validation, evaluate)
    assert result["calls"] == TOTAL_CALLS == 640
    assert sum(result["control_counts"]) == sum(result["treatment_counts"]) == 192
    assert result["control_choice"] == 10 and result["treatment_choice"] == 11
    assert result["treatment_minus_control_validation_mean"] == 2.0
    assert seen[-256][1] == seen[-255][1] == "v0"
    # Shared action/world pairs are evaluated in both arms with common IDs.
    assert (1, "d0") in seen and seen.count((1, "d0")) == 2


def test_comparison_rejects_colliding_streams_and_bad_support_widths():
    control, treatment = list(range(11)), list(range(12))
    worlds = [f"d{i}" for i in range(18)]
    with pytest.raises(ValueError, match="disjoint"):
        compare_supports(control, treatment, worlds, ["d0"] + [f"v{i}" for i in range(127)],
                         lambda a, w: 0.0)
    with pytest.raises(ValueError, match="exactly 12"):
        compare_supports(control, treatment[:-1], worlds, [f"v{i}" for i in range(128)],
                         lambda a, w: 0.0)
