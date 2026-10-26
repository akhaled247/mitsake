"""M-206: search-isolated dual-run report semantics."""

from __future__ import annotations

from scripts.determinism_replay_smoke import build_dual_run_report


def _run(spread: int, moves: list[str]) -> dict:
    return {
        "spread_search": spread,
        "scores": [0, 0],
        "search_moves": moves,
        "turns": 10,
        "end_reason": "normal",
    }


def test_search_isolated_passes_when_moves_match_despite_spread():
    a = _run(-125, ["A", "B"])
    b = _run(6, ["A", "B"])
    report = build_dual_run_report(
        seed=1,
        game_index=0,
        run_a=a,
        run_b=b,
        opponent="macondo-simming",
        git_revision="abc",
        env_pins={},
        macondo_build_hints={},
        search_isolated=True,
    )
    assert report["mode"] == "search_isolated"
    assert report["harness_version"] == 3
    assert report["search_moves_stable"] is True
    assert report["full_game_pass"] is False
    assert report["pass"] is True
    assert report["opponent_variance_quarantined"] is True


def test_full_game_mode_requires_spread_and_moves():
    a = _run(10, ["A", "B"])
    b = _run(10, ["A", "C"])
    report = build_dual_run_report(
        seed=1,
        game_index=0,
        run_a=a,
        run_b=b,
        opponent="macondo-simming",
        git_revision="abc",
        env_pins={},
        macondo_build_hints={},
        search_isolated=False,
    )
    assert report["harness_version"] == 2
    assert report["pass"] is False
