import pytest

from scrabble_engine.m724_successive_halving import (
    TOTAL_CALLS,
    run_paired_race,
    stable_best,
)


def test_treatment_schedule_is_paired_exact_budget_and_independently_validated():
    actions = list(range(12))
    stages = [[f"t{stage}-{i}" for i in range(count)]
              for stage, count in enumerate((4, 8, 16, 24))]
    control = [f"c{i}" for i in range(16)]
    validation = [f"v{i}" for i in range(128)]
    calls = []

    def evaluate(action, world):
        calls.append((action, world))
        return float(action)

    result = run_paired_race(actions, stages, control, validation, evaluate)
    assert result["calls"] == TOTAL_CALLS == len(calls) == 640
    assert result["stage_survivors"] == [[11, 10, 9, 8, 7, 6], [11, 10, 9], [11, 10], [11]]
    assert result["treatment_choice"] == result["control_choice"] == 11
    assert result["treatment_world_counts"] == [4, 4, 4, 4, 4, 4, 12, 12, 12, 28, 52, 52]
    assert result["treatment_minus_control_validation_mean"] == 0.0
    # Each stage's physical worlds are shared among all actions active at that stage.
    assert sum(world == "t0-0" for _, world in calls) == 12
    assert sum(world == "t3-0" for _, world in calls) == 2
    assert calls[-256][1] == calls[-255][1] == "v0"


def test_race_rejects_stream_collisions_and_wrong_shapes():
    actions = list(range(12))
    stages = [[f"t{s}-{i}" for i in range(n)] for s, n in enumerate((4, 8, 16, 24))]
    with pytest.raises(ValueError, match="unique"):
        run_paired_race([0] * 12, stages, [f"c{i}" for i in range(16)],
                        [f"v{i}" for i in range(128)], lambda a, w: 0.0)
    with pytest.raises(ValueError, match="unique across"):
        run_paired_race(actions, stages, ["t0-0"] + [f"c{i}" for i in range(1, 16)],
                        [f"v{i}" for i in range(128)], lambda a, w: 0.0)


def test_stable_best_rejects_nonfinite_and_breaks_ties_by_index():
    assert stable_best([2.0, 3.0, 3.0]) == 1
    with pytest.raises(ValueError, match="finite"):
        stable_best([float("nan")])
