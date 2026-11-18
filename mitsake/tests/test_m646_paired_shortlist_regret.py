from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.board import Board
from scrabble_engine.evaluate import equity, tie_key
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

from scripts.m646_paired_shortlist_regret import (
    _action_id,
    control_selector,
    treatment_selector,
)


def _fixture():
    lex = Lexicon(["AT", "ATE", "EAT", "TEA", "RATE", "TAR", "ART", "RAT", "EAR", "ERA", "ARE"])
    rack = tuple(Tile(letter) for letter in "ATER") + (Tile("?", True), Tile("S"), Tile("N"))
    view = PublicView(Board(), rack, {}, 7, 40, (0, 0), 0, lex, "wespa_double", 0)
    return view, generate_plays(view.board, view.rack, lex)


def test_m646_control_selector_matches_existing_e4_s8():
    view, plays = _fixture()
    expected = _rank_search_candidates(plays, view, candidates=12, candidate_pool="equity4_score8")
    actual = control_selector(plays, view)
    assert [_action_id(m) for m in actual] == [_action_id(m) for m in expected]


def test_m646_treatment_protects_top_eight_and_shortlist_union_is_bounded():
    view, plays = _fixture()
    control = control_selector(plays, view)
    treatment = treatment_selector(plays, view, control)
    core = sorted(control, key=lambda m: (
        equity(view.board, view.rack, m, lexicon_name=view.lexicon.name), m.score, tie_key(m)
    ), reverse=True)[:8]
    assert {_action_id(m) for m in core} <= {_action_id(m) for m in treatment}
    assert _action_id(max(plays, key=lambda m: (
        equity(view.board, view.rack, m, lexicon_name=view.lexicon.name), m.score, tie_key(m)
    ))) in {_action_id(m) for m in treatment}
    assert len({_action_id(m) for m in treatment}) <= 12
    assert len({_action_id(m) for m in control} | {_action_id(m) for m in treatment}) <= 16


def test_m646_full_reference_cancels_exactly_from_paired_regret():
    for full_best, control_best, treatment_best in ((42.5, 18.0, 21.0), (3.0, -4.0, -9.0), (100.0, 7.2, 7.2)):
        difference_of_regrets = (full_best - treatment_best) - (full_best - control_best)
        direct_paired_difference = control_best - treatment_best
        assert difference_of_regrets == direct_paired_difference
