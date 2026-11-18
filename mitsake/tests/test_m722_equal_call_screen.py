import json

import pytest

from scrabble_engine.m722_equal_call_screen import (
    DISCOVERY_CALLS,
    VALIDATION_WORLDS,
    discovery_world_counts,
    make_result_shell,
    screen_actions,
    stable_best,
    validate_paired_values,
)


@pytest.mark.parametrize("actions", [12, 13, 20, 225, 300])
def test_discovery_allocation_uses_exact_budget_with_balanced_world_counts(actions):
    counts = discovery_world_counts(actions)
    assert len(counts) == actions
    assert sum(counts) == DISCOVERY_CALLS
    assert max(counts) - min(counts) <= 1
    assert counts == tuple(DISCOVERY_CALLS // actions + (i < DISCOVERY_CALLS % actions)
                           for i in range(actions))


def test_discovery_allocation_rejects_ineligible_support_and_uncovered_actions():
    with pytest.raises(ValueError, match="at least 12"):
        discovery_world_counts(11)
    with pytest.raises(ValueError, match="sample every"):
        discovery_world_counts(20, budget=19)


def test_stable_choice_uses_first_index_for_ties_and_rejects_nonfinite():
    assert stable_best([1.0, 3.0, 3.0, -1.0]) == 1
    with pytest.raises(ValueError, match="finite"):
        stable_best([0.0, float("nan")])


def test_independent_validation_summary_is_paired_and_complete():
    broad = [float(i) for i in range(VALIDATION_WORLDS)]
    shortlist = [value - 2.0 for value in broad]
    result = validate_paired_values(broad, shortlist)
    assert result["broad_minus_shortlist_validation_mean"] == 2.0
    assert result["paired_validation_differences"] == [2.0] * VALIDATION_WORLDS
    with pytest.raises(ValueError, match="exactly 128"):
        validate_paired_values(broad[:-1], shortlist)


def test_result_shell_is_complete_and_serializable_before_native_calls():
    keys = [[[i, "A"]] for i in range(12)]
    counts = discovery_world_counts(12)
    root = {"source_seed": 1, "turn_index": 14, "search_seat": 0,
            "opponent_profile": "greedy"}
    row = make_result_shell(root, keys, counts, keys, [400] * 12)
    assert row["total_calls"] == 9856
    assert row["broad_discovery_values"] is None
    assert len(json.dumps(row, allow_nan=False)) > 0
    with pytest.raises(ValueError, match="duplicate"):
        make_result_shell(root, keys + [keys[0]], discovery_world_counts(13), keys, [400] * 12)


def test_screen_actions_makes_equal_discovery_calls_and_paired_validation_calls():
    broad = list(range(20))
    shortlist = broad[:12]
    discovery = list(range(400))
    validation = list(range(1000, 1128))
    seen = []

    def evaluate(action, world):
        seen.append((action, world))
        return float(action)

    result = screen_actions(broad, shortlist, discovery, validation, evaluate)
    assert result["calls"] == 9856
    assert result["broad_choice"] == 19
    assert result["shortlist_choice"] == 11
    assert result["broad_minus_shortlist_validation_mean"] == 8.0
    assert len(seen) == 9856
    # All actions share the same prefix of discovery worlds; validation is separate.
    broad_counts = result["broad_discovery_counts"]
    assert seen[0][1] == 0
    assert seen[broad_counts[0]][1] == 0
    assert seen[-256][1] == 1000
    assert seen[-255][1] == 1000
