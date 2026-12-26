from collections import Counter

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import Board
from scrabble_engine.game import Game, PublicView
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile

WORDS = Lexicon(
    [
        "AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA",
        "HI", "THE", "HER", "HEAT", "HATE", "RATE", "TEAR", "HEART", "EARTH",
        "THERE", "THREE", "CHAT", "EACH", "CATCH", "CHEAT", "TEACH", "REACH",
        "HEAR", "TART", "START", "CART", "CARTS", "HEARTS", "EARTHS", "HATES",
        "RATES", "TEARS", "STAR", "STARE", "TARES", "HEARTH",
    ]
)


def _bag_empty_view() -> PublicView:
    board = Board()
    for row, col, letter in (
        (7, 3, "H"), (7, 4, "E"), (7, 5, "A"), (7, 6, "R"), (7, 7, "T"),
        (9, 5, "C"), (9, 6, "A"), (9, 7, "T"),
        (11, 3, "S"), (11, 4, "T"), (11, 5, "A"), (11, 6, "R"), (11, 7, "E"),
    ):
        board.place(row, col, Tile(letter))
    board.sync_placed_count()
    rack = tuple(Tile(letter) for letter in "ITQBE")
    opponent = Counter("WORMPID")
    return PublicView(
        board=board,
        rack=rack,
        unseen=opponent,
        opponent_rack_size=sum(opponent.values()),
        bag_count=0,
        scores=(300, 280),
        player=0,
        lexicon=WORDS,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )


def _bag_one_view() -> PublicView:
    board = Board()
    for row, col, letter in (
        (7, 3, "H"), (7, 4, "E"), (7, 5, "A"), (7, 6, "R"), (7, 7, "T"),
        (9, 5, "C"), (9, 6, "A"), (9, 7, "T"),
        (11, 3, "S"), (11, 4, "T"), (11, 5, "A"), (11, 6, "R"), (11, 7, "E"),
    ):
        board.place(row, col, Tile(letter))
    board.sync_placed_count()
    rack = tuple(Tile(letter) for letter in "KAOEN")
    unseen = Counter("BJIRDCM") + Counter("E")
    return PublicView(
        board=board,
        rack=rack,
        unseen=unseen,
        opponent_rack_size=7,
        bag_count=1,
        scores=(300, 280),
        player=0,
        lexicon=WORDS,
        endgame_mode="wespa_double",
        consecutive_zeros=0,
    )


def _agent(*, endgame_aware_eval: bool, pre_endgame_aware_eval: bool = False) -> SearchAgent:
    return SearchAgent(
        seed=1417,
        candidates=6,
        trials=4,
        rollout_depth=1,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        total_decision_deadline_ms=2000.0,
        search_decision_deadline_reserve_ms=20.0,
        candidate_pool="equity",
        reject_score_sacrifice_override=True,
        endgame_aware_eval=endgame_aware_eval,
        pre_endgame_aware_eval=pre_endgame_aware_eval,
    )


def test_endgame_aware_eval_changes_bag_empty_endgame_choice():
    pytest.importorskip("scrabble_native")
    view = _bag_empty_view()
    control = _agent(endgame_aware_eval=False).choose(view)
    treatment = _agent(endgame_aware_eval=True).choose(view)

    assert control.placement_key() != treatment.placement_key()
    assert treatment.score == 6
    assert {placement.letter for placement in treatment.placements} == {"T", "E"}


def test_endgame_aware_eval_is_inactive_when_bag_has_tiles():
    pytest.importorskip("scrabble_native")
    view = Game.new(WORDS, seed=11).public_view()
    assert view.bag_count > 0
    control = _agent(endgame_aware_eval=False).choose(view)
    treatment = _agent(endgame_aware_eval=True).choose(view)
    assert control.placement_key() == treatment.placement_key()


def test_pre_endgame_aware_eval_changes_bag_one_choice():
    pytest.importorskip("scrabble_native")
    view = _bag_one_view()
    control = _agent(endgame_aware_eval=False).choose(view)
    treatment = _agent(endgame_aware_eval=False, pre_endgame_aware_eval=True).choose(view)

    assert control.placement_key() != treatment.placement_key()
    assert control.score == 6
    assert treatment.score == 4
    assert len(treatment.placements) == 1


def test_pre_endgame_aware_eval_is_inactive_when_bag_empty():
    pytest.importorskip("scrabble_native")
    view = _bag_empty_view()
    control = _agent(endgame_aware_eval=False).choose(view)
    treatment = _agent(
        endgame_aware_eval=False, pre_endgame_aware_eval=True
    ).choose(view)
    assert control.placement_key() == treatment.placement_key()


def test_endgame_aware_eval_validation_rejects_conflicting_support():
    with pytest.raises(ValueError, match="default Rust depth-1"):
        SearchAgent(endgame_aware_eval=True, candidate_pool="equity_score_union")
    with pytest.raises(ValueError, match="default Rust depth-1"):
        SearchAgent(endgame_aware_eval=True, rollout_depth=2, rollout_depth_ms_cap=6000.0)
    with pytest.raises(ValueError, match="default Rust depth-1"):
        SearchAgent(endgame_aware_eval=True, pair_trial_samples=True)
    with pytest.raises(ValueError, match="default Rust depth-1"):
        SearchAgent(pre_endgame_aware_eval=True, candidate_pool="equity_score_union")
    with pytest.raises(ValueError, match="default Rust depth-1"):
        SearchAgent(pre_endgame_aware_eval=True, pair_trial_samples=True)
