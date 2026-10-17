"""EX-036 runner: paired delta math and CLI wiring."""

from scripts.ex036_reply_model import PREFIX_GATE_DELTA, paired_delta_summary, game_seeds


def test_game_seeds_prefix_block():
    assert game_seeds(20261641, 10) == list(range(20261641, 20261651))


def test_paired_delta_summary_matches_by_seed():
    control = {
        "games_detail": [
            {"seed": 1, "spread_a": -10},
            {"seed": 2, "spread_a": 5},
        ]
    }
    treatment = {
        "games_detail": [
            {"seed": 1, "spread_a": -5},
            {"seed": 2, "spread_a": 3},
        ]
    }
    out = paired_delta_summary(control, treatment)
    assert out["paired_games"] == 2
    assert out["mean_delta_spread"] == 1.5
    assert out["per_game"][0]["delta_spread"] == 5.0
    assert out["per_game"][1]["delta_spread"] == -2.0


def test_prefix_gate_constant_matches_prereg():
    assert PREFIX_GATE_DELTA == 5.0
