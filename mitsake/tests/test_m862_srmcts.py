import math
from fractions import Fraction as F

from scripts.m862_srmcts import EXACT_LOADINGS, EXACT_MEANS, exact_oracle, exact_reward_support
from scrabble_engine.m862_srmcts import (
    IDIO_SCALE, SHOCK_LOADINGS, WORLD_SCALE, LeafTape, MEANS,
    exact_action_values, srmcts, uniform_search,
)


class _FixedTape:
    def __init__(self, means, budget):
        self.means = means
        self.budget = budget

    def value(self, i, j, sample_index):
        return float(self.means[i][j])


def _independent_reference(means, budget):
    k_count = len(means)
    l_count = len(means[0])
    total = k_count * l_count
    harmonic = sum(1 / r for r in range(1, total + 1))
    active = {(i, j) for i in range(k_count) for j in range(l_count)}
    sums = {leaf: F(0) for leaf in active}
    counts = {leaf: 0 for leaf in active}
    removed_history = []
    phase = 1
    while phase <= total - 1:
        n_target = math.ceil((budget - total) / (harmonic * (total + 1 - phase)))
        for i, j in sorted(active):
            while counts[i, j] < n_target:
                sums[i, j] += F(str(means[i][j]))
                counts[i, j] += 1
        estimates = {leaf: sums[leaf] / counts[leaf] for leaf in active}
        trees = sorted({i for i, _ in active})
        minima = {i: min(estimates[leaf] for leaf in active if leaf[0] == i) for i in trees}
        best = max(trees, key=lambda i: (minima[i], -i))
        gap = {}
        for i, j in active:
            if i == best:
                gap[i, j] = estimates[i, j] - max(minima[q] for q in trees if q != best)
            else:
                gap[i, j] = max(minima[best] - minima[i], estimates[i, j] - minima[i])
        largest = max(gap.values())
        full = next((i for i in trees if i != best and all(
            gap[leaf] == largest for leaf in active if leaf[0] == i
        )), None)
        removed = (tuple(sorted(leaf for leaf in active if leaf[0] == full))
                   if full is not None else (min(leaf for leaf in active if gap[leaf] == largest),))
        removed_history.append(removed)
        active.difference_update(removed)
        phase += len(removed)
        if len({i for i, _ in active}) == 1:
            break
    action_values = tuple(
        min(sums[i, j] / counts[i, j] for j in range(l_count))
        for i in range(k_count)
    )
    action = max(range(k_count), key=lambda i: (action_values[i], -i))
    return action, tuple(tuple(counts[i, j] for j in range(l_count)) for i in range(k_count)), tuple(removed_history)


def test_independent_exact_rational_maxmin_oracle():
    oracle = exact_oracle()
    assert tuple(min(row) for row in EXACT_MEANS) == (F(1, 5), F(17, 100), F(3, 50), F(-1, 25))
    assert oracle["best_action"] == 0
    assert oracle["epsilon_good_actions"] == (0,)
    assert exact_action_values(MEANS) == (0.20, 0.17, 0.06, -0.04)
    assert all(MEANS[i][j] == float(EXACT_MEANS[i][j])
               for i in range(4) for j in range(4))


def test_paired_world_component_is_shared_and_independent_component_is_not():
    paired = LeafTape(8629001, "aligned", True, 32)
    independent = LeafTape(8629001, "aligned", False, 32)
    assert len({paired.world_component(i, j, 7) for i in range(4) for j in range(4)}) == 1
    assert {independent.world_component(i, j, 7) for i in range(4) for j in range(4)} <= {-0.3, 0.3}
    assert paired.bank.idio_by_leaf == independent.bank.idio_by_leaf
    for i in range(4):
        for j in range(4):
            assert all(-1.0 <= tape.value(i, j, t) <= 1.0
                       for tape in (paired, independent) for t in range(32))


def test_complete_leaf_marginal_supports_match_independent_rational_spec():
    for scenario in ("aligned", "null", "heterogeneous"):
        for i in range(4):
            for j in range(4):
                expected = exact_reward_support(i, j, scenario)
                actual = tuple(sorted(
                    F(str(MEANS[i][j])) + F(str(WORLD_SCALE))
                    * F(str(SHOCK_LOADINGS[scenario][i])) * z
                    + F(str(IDIO_SCALE)) * e
                    for z in (-1, 1) for e in (-1, 1)
                ))
                oracle = tuple(sorted(
                    EXACT_MEANS[i][j] + F(3, 10) * EXACT_LOADINGS[scenario][i] * z
                    + F(3, 25) * e for z in (-1, 1) for e in (-1, 1)
                ))
                assert expected == actual == oracle
                assert all(-1 <= outcome <= 1 for outcome in expected)


def test_srmcts_matches_independent_pseudocode_reference_on_fixed_tree():
    means = ((0.4, 0.2, 0.6), (0.3, 0.1, 0.7), (0.0, 0.25, 0.5))
    budget = 192
    expected = _independent_reference(means, budget)
    actual = srmcts(_FixedTape(means, budget), budget)
    assert (actual.action, actual.sample_counts, actual.eliminated) == expected
    assert actual.action_values == (0.2, 0.1, 0.0)
    assert actual.calls <= budget


def test_srmcts_action_values_follow_observed_samples_not_population_oracle():
    tape = LeafTape(8629001, "aligned", True, 256)
    result = srmcts(tape, 256)
    observed = []
    for i, row in enumerate(result.sample_counts):
        leaf_means = []
        for j, n in enumerate(row):
            total = sum((F(str(tape.value(i, j, t))) for t in range(n)), start=F(0))
            leaf_means.append(total / n)
        observed.append(float(min(leaf_means)))
    assert result.action_values == tuple(observed)
    assert result.action_values != exact_action_values(tape.means)


def test_uniform_search_uses_the_full_leaf_budget_and_returns_a_supported_action():
    tape = LeafTape(8629002, "heterogeneous", True, 256)
    result = uniform_search(tape, 256)
    assert result.calls == 256
    assert result.action in range(4)
    assert all(count == 16 for row in result.sample_counts for count in row)
