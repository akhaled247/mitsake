"""EX-041 score-sacrifice guard on rollout overrides."""

from scrabble_engine.agents import (
    _apply_score_sacrifice_guard,
    _constrained_rollout_choice_index,
)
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


def test_constrained_selector_uses_best_feasible_runner_up_and_keeps_first_tie():
    assert _constrained_rollout_choice_index(
        [30, 20, 30, 10], [0.0, 100.0, 4.0, 3.0]
    ) == 2
    assert _constrained_rollout_choice_index(
        [30, 30, 20], [0.0, 5.0, 5.0]
    ) == 1


def test_constrained_selector_preserves_static_fallback_and_lead_floor():
    assert _constrained_rollout_choice_index([30, 20, 10], [0.0, 9.0, 8.0]) == 0
    assert _constrained_rollout_choice_index(
        [30, 40, 30], [0.0, 2.0, 1.5], lead_floor=2.01
    ) == 0


def test_constrained_selector_rejects_malformed_or_nonfinite_support():
    assert _constrained_rollout_choice_index([], []) is None
    assert _constrained_rollout_choice_index([30], [float("nan")]) is None
    assert _constrained_rollout_choice_index([30, 20], [0.0]) is None
