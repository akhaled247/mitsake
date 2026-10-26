"""EX-047 seed guards, kwargs parity, and profile ratio helper."""

from scrabble_engine.benchmark_seeds import validate_panel_seeds

from scripts.ex047_depth2_cap_rust import (
    BASE_SEED,
    CHAMPION_KWARGS,
    MAIN_GAMES,
    PREFIX_GAMES,
    PROBE_GAMES,
    TREATMENT_DEPTH2_MS_CAP,
    TREATMENT_KWARGS,
    game_seeds,
    paired_delta_summary,
    profile_wall_ratio,
)


def test_ex047_seed_block_is_allowed():
    assert validate_panel_seeds(BASE_SEED, PROBE_GAMES) is None
    assert validate_panel_seeds(BASE_SEED, PREFIX_GAMES) is None
    assert validate_panel_seeds(BASE_SEED, MAIN_GAMES) is None
    assert game_seeds(BASE_SEED, PREFIX_GAMES) == list(range(20261801, 20261811))


def test_treatment_is_depth2_with_lower_cap_only():
    assert TREATMENT_KWARGS["search_rollout_depth"] == 2
    assert CHAMPION_KWARGS["search_rollout_depth"] == 1
    assert TREATMENT_KWARGS["search_rollout_depth_ms_cap"] == TREATMENT_DEPTH2_MS_CAP
    assert CHAMPION_KWARGS["search_rollout_depth_ms_cap"] == 2500.0
    for key in CHAMPION_KWARGS:
        if key in ("search_rollout_depth", "search_rollout_depth_ms_cap"):
            continue
        assert TREATMENT_KWARGS[key] == CHAMPION_KWARGS[key]


def test_profile_wall_ratio_gate():
    control = [{"wall_seconds": 1.0}, {"wall_seconds": 2.0}]
    treatment_pass = [{"wall_seconds": 2.0}, {"wall_seconds": 2.05}]
    summary = profile_wall_ratio(control, treatment_pass)
    assert summary["wall_ratio"] == 4.05 / 3.0
    assert summary["profile_gate_pass"] is True

    treatment_fail = [{"wall_seconds": 5.0}, {"wall_seconds": 5.0}]
    fail = profile_wall_ratio(control, treatment_fail)
    assert fail["profile_gate_pass"] is False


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
