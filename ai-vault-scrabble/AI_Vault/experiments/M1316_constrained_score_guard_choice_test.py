from types import SimpleNamespace

import pytest

from scrabble_engine.agents import SearchAgent, _constrained_score_guard_choice


def moves(*scores):
    return [SimpleNamespace(score=score, label=index) for index, score in enumerate(scores)]


def test_selects_best_rollout_root_with_at_least_static_score():
    ranked = moves(30, 27, 31, 29)
    chosen = _constrained_score_guard_choice(ranked, [10.0, 14.0, 11.0, 12.0])
    assert chosen is ranked[2]


def test_keeps_static_when_it_is_the_only_score_feasible_root():
    ranked = moves(30, 27, 28)
    chosen = _constrained_score_guard_choice(ranked, [2.0, 20.0, 10.0])
    assert chosen is ranked[0]


def test_equal_means_keep_earlier_equity_rank():
    ranked = moves(30, 32, 31, 33)
    chosen = _constrained_score_guard_choice(ranked, [8.0, 11.0, 11.0, 10.0])
    assert chosen is ranked[1]


@pytest.mark.parametrize(
    ("ranked", "means"),
    [([], []), ([SimpleNamespace(score=30)], []), ([SimpleNamespace(score=30)], [1.0, 2.0])],
)
def test_rejects_malformed_inputs(ranked, means):
    with pytest.raises(ValueError):
        _constrained_score_guard_choice(ranked, means)


def test_nonfinite_values_are_skipped_and_static_remains_fallback():
    ranked = moves(30, 32, 31)
    chosen = _constrained_score_guard_choice(ranked, [float("nan"), 15.0, 10.0])
    assert chosen is ranked[1]
    chosen = _constrained_score_guard_choice(ranked, [float("nan"), float("inf"), float("-inf")])
    assert chosen is ranked[0]


def test_preserves_a_separate_rollout_lead_floor():
    ranked = moves(30, 31, 32)
    means = [10.0, 11.0, 15.0]
    assert _constrained_score_guard_choice(ranked, means, minimum_mean=13.0) is ranked[2]
    assert _constrained_score_guard_choice(ranked, means, minimum_mean=20.0) is ranked[0]
    assert _constrained_score_guard_choice(ranked, means, minimum_mean=float("nan")) is ranked[0]


def test_policy_is_opt_in_and_rejects_unsupported_search_modes():
    assert SearchAgent().constrained_score_guard_choice is False
    assert SearchAgent(constrained_score_guard_choice=True).constrained_score_guard_choice
    with pytest.raises(ValueError, match="constrained_score_guard_choice"):
        SearchAgent(constrained_score_guard_choice=True, rollout_depth=2)
    assert SearchAgent(
        constrained_score_guard_choice=True, equity_lead_floor=0.0
    ).constrained_score_guard_choice
    with pytest.raises(ValueError, match="constrained_score_guard_choice"):
        SearchAgent(constrained_score_guard_choice=True, reject_score_sacrifice_override=False)
