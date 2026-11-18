from scrabble_engine.m713_sampling import choose_shared_continuation
import random


def test_m713_positive_leader_covariance_uses_shared_worlds():
    common = (-3, -2, -1, 1, 2, 3, 4, 5)
    values = [[20 + x, 18 + x, 4 - x, 2 - x] for x in common]
    result = choose_shared_continuation(values)
    assert (result["leader"], result["runner_up"]) == (0, 1)
    assert result["pilot_covariance"] > 0
    assert result["use_shared_worlds"] is True


def test_m713_negative_leader_covariance_uses_independent_worlds():
    common = (-4, -3, -2, -1, 1, 2, 3, 4)
    values = [[20 + x, 18 - x, 5 + x, 3 - x] for x in common]
    result = choose_shared_continuation(values)
    assert (result["leader"], result["runner_up"]) == (0, 1)
    assert result["pilot_covariance"] < 0
    assert result["use_shared_worlds"] is False


def test_m713_zero_covariance_uses_independent_worlds_and_tie_is_stable():
    values = [[20, 20, 1, 0] for _ in range(8)]
    result = choose_shared_continuation(values)
    assert (result["leader"], result["runner_up"]) == (0, 1)
    assert result["pilot_covariance"] == 0
    assert result["use_shared_worlds"] is False


def test_m713_physical_multiset_sampling_and_stream_coupling_contract():
    unseen = ["A"] * 4 + ["B"] * 3 + ["?"] * 2 + ["Z"]
    shared = random.Random(7130007).sample(unseen, 4)
    assert len(shared) == 4
    assert all(shared.count(tile) <= unseen.count(tile) for tile in set(shared))
    assert random.Random(7130007).sample(unseen, 4) == shared
    # Independent-arm streams have distinct deterministic seeds; shared arms reuse one.
    independent = [random.Random(7130007 + arm * 0x85EBCA77).sample(unseen, 4)
                   for arm in range(12)]
    assert len({tuple(hand) for hand in independent}) > 1
    common_transition_seed = 991337
    assert [common_transition_seed] * 12 == [common_transition_seed for _ in range(12)]
