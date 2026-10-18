"""MITSAKE depth compare helper tests."""

from scripts.ex_macondo_depth_compare import classify_depth_compare


def test_classify_depth_compare_continue():
    paired = {"mean_delta_spread": 8.0, "delta_ci95": [3.0, 13.0]}
    assert classify_depth_compare(paired) == "CONTINUE"


def test_classify_depth_compare_breakout_mean():
    paired = {"mean_delta_spread": -2.0, "delta_ci95": [-10.0, 6.0]}
    assert classify_depth_compare(paired) == "BREAKOUT"


def test_classify_depth_compare_breakout_ci_upper():
    paired = {"mean_delta_spread": 1.0, "delta_ci95": [-5.0, -0.5]}
    assert classify_depth_compare(paired) == "BREAKOUT"


def test_classify_depth_compare_ambiguous():
    paired = {"mean_delta_spread": 2.0, "delta_ci95": [-4.0, 8.0]}
    assert classify_depth_compare(paired) == "ambiguous"
