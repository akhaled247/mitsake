from __future__ import annotations

import numpy as np
import pytest

from scrabble_engine.m747_rank_coverage import (
    choose_best_from_support,
    conditional_rank_coverage,
    scalar_top_k,
    top_rank_pair_coverage,
)


def test_m747_conditional_support_is_deterministic_unique_and_anchored():
    pilot = np.asarray([
        [10.0, 0.0, 0.0, 10.0],
        [0.0, 10.0, 0.0, 0.0],
        [0.0, 0.0, 10.0, 0.0],
        [1.0, 1.0, 1.0, 1.0],
        [2.0, 2.0, 2.0, 2.0],
    ])
    equity = np.asarray([0.0, 0.0, 0.0, 1.0, 2.0])
    a = conditional_rank_coverage(pilot, equity, k=3, top_rank_count=1)
    b = conditional_rank_coverage(pilot, equity, k=3, top_rank_count=1)
    assert a == b
    assert len(a) == len(set(a)) == 3
    assert 4 in a
    assert top_rank_pair_coverage(pilot, a, top_rank_count=1) >= 0.75


def test_m747_scalar_support_and_validation_selection_have_stable_ties():
    pilot = np.asarray([[2.0, 0.0], [1.0, 1.0], [0.0, 2.0]])
    equity = np.asarray([0.0, 1.0, 0.0])
    assert scalar_top_k(pilot, equity, k=2) == (1, 0)
    deep = np.asarray([[1.0, 1.0], [2.0, 0.0], [0.0, 2.0]])
    assert choose_best_from_support(deep, (2, 1)) == 1


@pytest.mark.parametrize("bad", [np.empty((0, 3)), np.asarray([[np.nan]])])
def test_m747_rejects_invalid_pilot(bad):
    with pytest.raises(ValueError):
        conditional_rank_coverage(bad, np.zeros(bad.shape[0]), k=1)
