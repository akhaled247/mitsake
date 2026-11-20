import pytest

from scripts.m732_analyze_confirmatory import (
    throughput_ratio,
    validate_seed_ids,
)


def test_registered_minimum_accepts_29_and_30_paired_game_ids():
    assert len(validate_seed_ids([{"seed": s} for s in range(20296878, 20296907)], "macondo-hasty")) == 29
    assert len(validate_seed_ids([{"seed": s} for s in range(20296878, 20296908)], "macondo-hasty")) == 30


@pytest.mark.parametrize("seeds", [
    list(range(20296878, 20296906)),
    [20296878] * 29,
    list(range(20296878, 20296907)) + [20296908],
])
def test_seed_ids_reject_undercoverage_duplicates_and_out_of_block(seeds):
    with pytest.raises(AssertionError):
        validate_seed_ids([{"seed": s} for s in seeds], "macondo-hasty")


def test_paired_trial_throughput_uses_seedwise_median():
    games = {
        "max-score": {1: {"depth2_trials_full": 10}, 2: {"depth2_trials_full": 20},
                      3: {"depth2_trials_full": 10}},
        "hasty-t2": {1: {"depth2_trials_full": 8}, 2: {"depth2_trials_full": 10},
                     3: {"depth2_trials_full": 11}},
    }
    assert throughput_ratio(games, "macondo-hasty", "hasty-t2") == pytest.approx(0.8)
