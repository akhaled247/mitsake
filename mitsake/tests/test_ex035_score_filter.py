"""EX-035 frozen rule. Does not play an ENABLE match."""

from scripts.ex031_stage_margin import champion_defaults_ok
from scripts.ex035_score_filter import (
    apply_frozen_rule,
    game_seed,
    reject_score_sacrifice,
    seed_span,
    summarize,
)


def _row(game: int, margin: float, *, override: bool, search_score: int, heuristic_score: int, stage: str = "early") -> dict:
    return {
        "game_index": game,
        "game_seed": 20261640 + game,
        "stage": stage,
        "status": "ok",
        "exact_used": False,
        "override": override,
        "margin": margin,
        "search_score": search_score,
        "heuristic_score": heuristic_score,
        "other_trajectory_score": 99,
    }


def test_seed_span_is_the_held_out_block():
    assert seed_span() == (20261640, 20261649)
    assert game_seed(0) == 20261640
    assert game_seed(9) == 20261649


def test_filter_uses_the_two_scores_on_the_same_row():
    sacrifice = _row(0, -5.0, override=True, search_score=4, heuristic_score=9)
    assert reject_score_sacrifice(sacrifice) is True
    assert sacrifice["other_trajectory_score"] == 99
    higher = _row(0, 3.0, override=True, search_score=11, heuristic_score=6)
    assert reject_score_sacrifice(higher) is False
    same = _row(0, 0.0, override=False, search_score=8, heuristic_score=8)
    scored = apply_frozen_rule([sacrifice, higher, same])
    assert [row["policy_margin"] for row in scored] == [0.0, 3.0, 0.0]
    assert scored[0]["unfiltered_margin"] == -5.0


def test_exact_rows_stay_out_of_the_primary_set():
    row = _row(0, 4.0, override=True, search_score=1, heuristic_score=8)
    row["exact_used"] = True
    assert apply_frozen_rule([row]) == []


def test_summary_marks_stages_exploratory_and_does_not_authorize_a_change():
    rows = []
    for game in range(8):
        rows.append(_row(game, 0.0, override=False, search_score=5, heuristic_score=5))
        rows.append(_row(game, 0.0, override=False, search_score=5, heuristic_score=5))
        rows.append(_row(game, 2.0, override=True, search_score=9, heuristic_score=4))
        rows.append(_row(game, 2.0, override=True, search_score=9, heuristic_score=4))
    summary = summarize(rows, invalid=1)
    assert summary["primary"]["label"] == "BENEFIT"
    assert summary["invalid"] == 1
    assert summary["by_stage"]["early"]["role"] == "exploratory"
    assert summary["by_stage"]["opening"]["label"] == "UNDERPOWERED"
    assert summary["champion_change_authorized"] is False
    assert summary["strength_match_authorized"] is False
    assert champion_defaults_ok()
