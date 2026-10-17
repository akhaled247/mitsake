"""EX-044 seed guards and paired delta helper."""

from scrabble_engine.benchmark_seeds import validate_panel_seeds

from scripts.ex044_simulation_budget import (
    BASE_SEED,
    MAIN_GAMES,
    PREFIX_GAMES,
    PROBE_GAMES,
    game_seeds,
    paired_delta_summary,
)


def test_ex044_seed_block_is_allowed():
    assert validate_panel_seeds(BASE_SEED, PROBE_GAMES) is None
    assert validate_panel_seeds(BASE_SEED, PREFIX_GAMES) is None
    assert validate_panel_seeds(BASE_SEED, MAIN_GAMES) is None
    assert game_seeds(BASE_SEED, PREFIX_GAMES) == list(range(20261721, 20261731))


def test_paired_delta_requires_matching_seeds():
    control = {
        "games_detail": [
            {"seed": 1, "spread_a": 10},
            {"seed": 2, "spread_a": 0},
        ]
    }
    treatment = {
        "games_detail": [
            {"seed": 1, "spread_a": 12},
            {"seed": 2, "spread_a": -1},
        ]
    }
    summary = paired_delta_summary(control, treatment)
    assert summary["paired_games"] == 2
    assert summary["mean_delta_spread"] == 0.5
