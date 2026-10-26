"""EX-041 score-sacrifice guard on rollout overrides."""

from scrabble_engine.agents import _apply_score_sacrifice_guard
from scrabble_engine.moves import Move, Placement


def _move(score: int) -> Move:
    return Move(
        kind="play",
        placements=(Placement(7, 7, "A", False),),
        score=score,
        main_word="A",
        direction="H",
        row=7,
        col=7,
    )


def test_guard_disabled_keeps_lower_score_pick():
    low = _move(10)
    high = _move(20)
    assert _apply_score_sacrifice_guard(low, high, False) is low


def test_guard_reverts_to_equity_top_on_score_sacrifice():
    low = _move(10)
    high = _move(20)
    assert _apply_score_sacrifice_guard(low, high, True) is high


def test_guard_allows_override_when_score_not_sacrificed():
    tie = _move(15)
    top = _move(15)
    other = _move(18)
    assert _apply_score_sacrifice_guard(other, top, True) is other
