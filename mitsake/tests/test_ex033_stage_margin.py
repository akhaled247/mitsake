"""EX-033 seeds, 10-game gate, and stage-count forecast. No ENABLE match."""

from scripts.ex031_stage_margin import champion_defaults_ok
from scripts.ex033_stage_margin import (
    MAIN_INDICES,
    PILOT_INDICES,
    gate_allows_main,
    game_seed,
    projected_main_seconds,
    seed_span,
    stage_forecast,
)


def _count_row(game: int, stage: str) -> dict:
    return {
        "game_index": game,
        "stage": stage,
        "status": "ok",
        "exact_used": False,
        "margin": 0.0,
    }


def test_seed_span_and_main_count_stay_at_ten():
    assert seed_span() == (20261610, 20261621)
    assert [game_seed(index) for index in PILOT_INDICES] == [20261610, 20261611]
    assert [game_seed(index) for index in MAIN_INDICES] == list(range(20261612, 20261622))
    assert len(MAIN_INDICES) == 10


def test_gate_uses_ten_games():
    assert projected_main_seconds(100.0) == (100.0 / 2) * 10 * 1.5
    assert gate_allows_main(100.0) is True
    assert projected_main_seconds(200.0) + 200.0 == 1700.0
    assert gate_allows_main(200.0) is False


def test_forecast_uses_counts_and_keeps_a_short_stage_underpowered():
    rows = []
    for game in (0, 1):
        rows.extend(_count_row(game, "opening") for _ in range(2))
        rows.extend(_count_row(game, "early") for _ in range(6))
    forecast = stage_forecast(rows, main_games=10)
    opening = forecast["stages"]["opening"]
    early = forecast["stages"]["early"]
    assert opening["expected_positions"] == 20
    assert opening["attainable"] is True
    assert early["expected_positions"] == 60
    assert early["attainable"] is True
    assert forecast["stages"]["late"]["attainable"] is False
    assert forecast["stages"]["late"]["shortfall"] == "UNDERPOWERED"
    assert "margin" not in opening


def test_champion_defaults_unchanged():
    assert champion_defaults_ok()
