"""EX-071 seed guards and paired delta helper."""

from scrabble_engine.benchmark_seeds import validate_panel_seeds

from scripts.ex071_trials8 import BASE_SEED, paired_delta_summary


def test_ex071_seed_block_is_allowed():
    err = validate_panel_seeds(BASE_SEED, 40)
    assert err is None


def test_paired_delta_summary_matches_seeds():
    control = {
        "games_detail": [
            {"seed": 20262131, "spread_a": 10.0},
            {"seed": 20262132, "spread_a": -5.0},
        ]
    }
    treatment = {
        "games_detail": [
            {"seed": 20262131, "spread_a": 12.0},
            {"seed": 20262132, "spread_a": -3.0},
        ]
    }
    summary = paired_delta_summary(control, treatment)
    assert summary["paired_games"] == 2
    assert summary["mean_delta_spread"] == 2.0
