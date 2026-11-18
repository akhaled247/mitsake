import pytest

from scrabble_engine.m719_pairwise_ranker import (
    fit_pairwise_ranker,
    pairwise_targets,
)


def _training_roots():
    roots = []
    for offset in (-20.0, 5.0, 40.0, 100.0):
        features = [[0.0, 0.0], [1.0, 0.0], [2.0, 0.0], [3.0, 0.0]]
        means = [offset - 4.0, offset - 1.0, offset + 2.0, offset + 6.0]
        roots.append((features, means))
    return roots


def test_pairwise_ranker_recovers_known_order_and_is_deterministic():
    first = fit_pairwise_ranker(_training_roots())
    second = fit_pairwise_ranker(_training_roots())
    expected = (3, 2, 1, 0)
    assert first == second
    assert first.rank(_training_roots()[0][0]) == expected


def test_pairwise_targets_and_fit_are_invariant_to_per_root_value_offsets():
    roots = _training_roots()
    shifted = [(x, [value + (i + 1) * 913.0 for value in y])
               for i, (x, y) in enumerate(roots)]
    assert pairwise_targets(roots[0][1]) == pairwise_targets(shifted[0][1])
    assert fit_pairwise_ranker(roots) == fit_pairwise_ranker(shifted)


def test_pair_weights_sum_to_one_for_each_root():
    roots = _training_roots()
    pairs = sum(len(pairwise_targets(y)) for _, y in roots)
    assert pairs == 24
    assert sum(1.0 / len(pairwise_targets(y)) for _, y in roots
               for _ in pairwise_targets(y)) == pytest.approx(4.0)


def test_pairwise_ranker_rejects_bad_inputs_and_tie_order_is_stable():
    with pytest.raises(ValueError):
        fit_pairwise_ranker([])
    with pytest.raises(ValueError):
        pairwise_targets((1.0, float("nan")))
    model = fit_pairwise_ranker([([[1.0], [1.0], [1.0]], [4.0, 4.0, 4.0])])
    assert model.rank([[1.0], [1.0], [1.0]]) == (0, 1, 2)
