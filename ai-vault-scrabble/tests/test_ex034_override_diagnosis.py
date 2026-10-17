"""EX-034 offline rules. Does not read the EX-033 JSON."""

from scripts.ex031_stage_margin import champion_defaults_ok
from scripts.ex034_override_diagnosis import (
    analyze,
    component_deltas,
    exploratory_rule_margin,
    game_concentration,
    position_concentration,
)


def _row(game: int, margin: float, *, override: bool, search_score: int = 10, heuristic_score: int = 8) -> dict:
    return {
        "game_index": game,
        "stage": "early",
        "status": "ok",
        "exact_used": False,
        "override": override,
        "margin": margin,
        "search_score": search_score,
        "heuristic_score": heuristic_score,
        "search_leave": 1.0,
        "heuristic_leave": 1.0,
        "search_exposure": 0.0,
        "heuristic_exposure": 0.0,
        "search_predicted_mean_reply": 4.0,
    }


def test_champion_defaults_unchanged():
    assert champion_defaults_ok()


def test_predicted_reply_pair_is_unavailable():
    delta = component_deltas(_row(0, -2.0, override=True))
    assert delta["predicted_reply_paired"] is None
    assert delta["favoring_term"] == "score"


def test_stored_terms_oppose_when_nothing_favors_search():
    row = _row(0, -5.0, override=True, search_score=4, heuristic_score=9)
    row["search_leave"] = 0.0
    row["heuristic_leave"] = 2.0
    row["search_exposure"] = 3.0
    row["heuristic_exposure"] = 0.0
    assert component_deltas(row)["favoring_term"] == "STORED_TERMS_OPPOSE"


def test_concentration_detects_one_costly_override():
    spread = [_row(game, -1.0, override=True) for game in range(10)]
    assert position_concentration(spread)["label"] == "SPREAD"
    concentrated = [_row(0, -100.0, override=True)] + [_row(game, -1.0, override=True) for game in range(1, 10)]
    assert position_concentration(concentrated)["label"] == "CONCENTRATED"
    assert game_concentration(concentrated)["label"] == "CONCENTRATED"
    assert game_concentration(concentrated)["game_index"] == 0


def test_rule_turns_a_score_sacrifice_into_zero_margin():
    rows = [_row(0, -6.0, override=True, search_score=3, heuristic_score=8)]
    scored = exploratory_rule_margin(rows)
    assert scored[0]["policy_margin"] == 0.0
    kept = exploratory_rule_margin([_row(0, 4.0, override=True, search_score=9, heuristic_score=4)])
    assert kept[0]["policy_margin"] == 4.0


def test_analyze_clusters_games_and_withholds_a_rule_without_the_gate():
    rows = []
    for game in range(8):
        rows.append(_row(game, 0.0, override=False))
        rows.append(_row(game, -2.0, override=True, search_score=12, heuristic_score=8))
    summary = analyze(rows)
    assert summary["agreement"]["mean"] == 0.5
    assert summary["agreement"]["games"] == 8
    assert summary["disagreements"] == 8
    assert summary["exploratory_rule"]["status"] == "NO_RULE"
    assert summary["champion_change_authorized"] is False
    assert summary["held_out_ran"] is False


def test_score_sacrifice_gate_allows_only_the_locked_rule():
    rows = []
    for game in range(8):
        rows.append(_row(game, 0.0, override=False))
        rows.append(_row(game, -4.0, override=True, search_score=2, heuristic_score=9))
    summary = analyze(rows)
    assert summary["components"]["harmful_score_down"]["passed"] is True
    assert summary["exploratory_rule"]["status"] == "EXPLORATORY"
    assert summary["exploratory_rule"]["confirmed"] is False
    assert summary["exploratory_rule"]["mean"] == 0.0
