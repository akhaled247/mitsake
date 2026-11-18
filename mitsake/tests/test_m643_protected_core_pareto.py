from scrabble_engine.agents import _rank_search_candidates
from scrabble_engine.board import Board
from scrabble_engine.game import PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

from scripts.m643_protected_core_pareto import (
    _action_id,
    _baseline,
    _pareto_fringe,
)


def _view_and_plays():
    lex = Lexicon(["AT", "ATE", "EAT", "TEA", "RATE", "TAR", "ART", "RAT", "EAR", "ERA", "ARE"])
    rack = tuple(Tile(letter) for letter in "ATER") + (Tile("?", True), Tile("S"), Tile("N"))
    view = PublicView(Board(), rack, {}, 7, 40, (0, 0), 0, lex, "wespa_double", 0)
    return view, generate_plays(view.board, view.rack, lex)


def test_m643_control_is_existing_equity4_score8_selector():
    view, plays = _view_and_plays()
    expected = _rank_search_candidates(plays, view, candidates=12, candidate_pool="equity4_score8")
    assert [_action_id(m) for m in _baseline(plays, view)] == [_action_id(m) for m in expected]


def test_m643_pareto_fringe_keeps_eight_core_actions_and_is_deterministic():
    view, plays = _view_and_plays()
    control = _baseline(plays, view)
    treatment = _pareto_fringe(plays, view, control)
    treatment_again = _pareto_fringe(plays, view, control)
    ids = [_action_id(m) for m in treatment]
    # The selector's protected core is its own static-equity top eight from control.
    from scrabble_engine.evaluate import equity, tie_key
    core = sorted(control, key=lambda m: (
        equity(view.board, view.rack, m, lexicon_name=view.lexicon.name), m.score, tie_key(m)
    ), reverse=True)[:8]
    core_ids = {_action_id(m) for m in core}
    assert len(treatment) <= 12
    assert len(ids) == len(set(ids))
    assert core_ids <= set(ids)
    assert ids == [_action_id(m) for m in treatment_again]
    assert _action_id(max(plays, key=lambda m: (
        equity(view.board, view.rack, m, lexicon_name=view.lexicon.name), m.score, tie_key(m)
    ))) in ids
