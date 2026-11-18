import math

import pytest

from scrabble_engine.m717_box_thirding import _R0, select_box_thirding


def test_b3_uses_exact_budget_and_returns_a_sampled_terminal_arm():
    result = select_box_thirding(
        64,
        32,
        lambda arm, pull: float(arm + pull / 1000),
        seed=7170001,
    )

    assert result.evaluations == 32
    assert sum(result.levels) == 32
    assert result.levels[result.choice] > 0
    assert result.choice in dict(((level, defer), arms)
                                 for level, defer, arms in result.boxes)[
                                     (max(level for level, defer, _ in result.boxes
                                          if defer == 0), 0)
                                 ]
    assert len(result.introductions) == len(set(result.introductions))
    assert len(result.introductions) <= 32


def test_b3_promotes_best_triple_member_and_preserves_deferred_median():
    rewards = {0: (0.0, 0.0), 1: (5.0, 5.0), 2: (3.0, 3.0)}
    result = select_box_thirding(3, 4, lambda arm, pull: rewards[arm][pull], seed=9)

    assert result.choice == 1
    assert result.levels == (1, 2, 1)
    assert result.discarded == (0,)
    assert (0, 1, (2,)) in result.boxes
    assert (1, 0, (1,)) in result.boxes


def test_b3_ties_are_reproducible_and_lowest_index_wins_terminal_tie():
    one = select_box_thirding(3, 4, lambda _arm, _pull: 1.0, seed=3)
    two = select_box_thirding(3, 4, lambda _arm, _pull: 1.0, seed=3)

    assert one == two
    assert one.choice == 0


def test_b3_rejects_invalid_inputs_and_nonfinite_rewards():
    with pytest.raises(ValueError):
        select_box_thirding(0, 1, lambda _arm, _pull: 0.0, seed=1)
    with pytest.raises(ValueError):
        select_box_thirding(1, 0, lambda _arm, _pull: 0.0, seed=1)
    with pytest.raises(ValueError, match="finite"):
        select_box_thirding(1, 1, lambda _arm, _pull: math.nan, seed=1)


def test_b3_uses_published_base_growth_constant():
    assert 1.72 < _R0 < 1.74
    assert _R0 + _R0**1.5 == pytest.approx(4.0, abs=1e-12)
