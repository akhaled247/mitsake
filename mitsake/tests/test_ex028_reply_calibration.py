"""Locked EX-028 statistics. Does not read experiment JSON or play a match."""

from scripts.ex028_reply_calibration import (
    average_ranks,
    champion_defaults_ok,
    cluster_bootstrap,
    decide,
    interpolated_percentile,
    spearman,
)


def test_champion_defaults_stay_off():
    assert champion_defaults_ok()


def test_spearman_perfect_and_reversed():
    assert spearman([1, 2, 3, 4], [1, 2, 3, 4]) > 0.999999
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1]) < -0.999999


def test_average_ranks_split_ties():
    assert average_ranks([10, 30, 30]) == [1.0, 2.5, 2.5]


def test_spearman_needs_three_rows_and_variance():
    assert spearman([1, 2], [1, 2]) is None
    assert spearman([5, 5, 5], [1, 2, 3]) is None


def test_percentile_interpolates_endpoints():
    assert interpolated_percentile([0.0, 10.0], 0.025) == 0.25
    assert interpolated_percentile([0.0, 10.0], 0.975) == 9.75


def test_cluster_bootstrap_is_deterministic():
    rows = [
        {"game": game, "x": float(index + game), "y": float(index + 2 * game)}
        for game in range(4)
        for index in range(4)
    ]
    first = cluster_bootstrap(rows, "x", "y", seed=20261410, draws=200)
    second = cluster_bootstrap(rows, "x", "y", seed=20261410, draws=200)
    assert first == second
    assert first["undefined"] == 0
    assert first["ci95"][0] < first["ci95"][1]


def test_decision_rule_does_not_promote_on_a_nonpositive_coefficient():
    bootstrap = {"undefined_fraction": 0.0, "ci95": [-0.4, -0.1]}
    assert decide(-0.2, bootstrap, 37) == "MECHANISM_FAILED"
    assert decide(0.0, bootstrap, 37) == "MECHANISM_FAILED"


def test_decision_rule_supports_only_a_positive_interval():
    wide = {"undefined_fraction": 0.0, "ci95": [-0.1, 0.8]}
    tight = {"undefined_fraction": 0.0, "ci95": [0.1, 0.8]}
    noisy = {"undefined_fraction": 0.21, "ci95": [0.1, 0.8]}
    assert decide(0.4, wide, 37) == "INCONCLUSIVE"
    assert decide(0.4, tight, 37) == "MECHANISM_SUPPORTED"
    assert decide(0.4, noisy, 37) == "INCONCLUSIVE"
    assert decide(0.4, tight, 29) == "INVALID"
