import pytest

from scripts.m369_protected_broad_screen import (
    BASE_SEED,
    PANEL_GAMES,
    _validate_panel_provenance,
    _validate_trace_provenance,
)


def _panel():
    return {
        "games": PANEL_GAMES,
        "scheduled_games": PANEL_GAMES,
        "truncated_games": 0,
        "opponent_bot": "macondo-simming",
        "seed": BASE_SEED,
        "experiment_id": "M-369-observation",
        "agent_a": "search",
        "games_detail": [
            {
                "index": i,
                "seed": BASE_SEED + i,
                "agent_a_starts": i % 2 == 0,
            }
            for i in range(PANEL_GAMES)
        ],
    }


def test_m369_panel_provenance_accepts_registered_seeds_and_balanced_seats():
    seat_by_seed = _validate_panel_provenance(_panel())

    assert len(seat_by_seed) == PANEL_GAMES
    assert sum(seat == 0 for seat in seat_by_seed.values()) == PANEL_GAMES // 2
    assert seat_by_seed[BASE_SEED] == 0
    assert seat_by_seed[BASE_SEED + 1] == 1


@pytest.mark.parametrize(
    "mutate",
    [
        lambda panel: panel.__setitem__("seed", BASE_SEED + 1),
        lambda panel: panel["games_detail"][0].__setitem__("seed", BASE_SEED + 40),
        lambda panel: panel["games_detail"][0].__setitem__("index", 1),
        lambda panel: [game.__setitem__("agent_a_starts", True)
                       for game in panel["games_detail"]],
    ],
)
def test_m369_panel_provenance_rejects_wrong_seed_order_or_unbalanced_seats(mutate):
    panel = _panel()
    mutate(panel)

    with pytest.raises(ValueError):
        _validate_panel_provenance(panel)


def test_m369_trace_provenance_requires_all_seed_index_pairs_and_matching_seats():
    panel = _panel()
    expected = _validate_panel_provenance(panel)
    trace_seats = {
        (BASE_SEED + i, i): expected[BASE_SEED + i] for i in range(PANEL_GAMES)
    }

    assert _validate_trace_provenance(trace_seats, expected) is None


@pytest.mark.parametrize("mutation", ["missing_game", "wrong_index", "wrong_seat"])
def test_m369_trace_provenance_rejects_incomplete_or_mismatched_trace(mutation):
    expected = _validate_panel_provenance(_panel())
    trace_seats = {
        (BASE_SEED + i, i): expected[BASE_SEED + i] for i in range(PANEL_GAMES)
    }
    if mutation == "missing_game":
        del trace_seats[(BASE_SEED + 39, 39)]
    elif mutation == "wrong_index":
        seat = trace_seats.pop((BASE_SEED + 39, 39))
        trace_seats[(BASE_SEED + 39, 38)] = seat
    else:
        trace_seats[(BASE_SEED, 0)] = 1

    with pytest.raises(ValueError):
        _validate_trace_provenance(trace_seats, expected)
