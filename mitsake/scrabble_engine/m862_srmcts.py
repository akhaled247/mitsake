"""Paired-world SR-MCTS prototype for the isolated M862 experiment."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
import random

MEANS = (
    (0.20, 0.35, 0.43, 0.48),
    (0.17, 0.30, 0.42, 0.47),
    (0.06, 0.24, 0.35, 0.46),
    (-0.04, 0.16, 0.32, 0.44),
)
SHOCK_LOADINGS = {
    "aligned": (1.0, 1.0, 1.0, 1.0),
    "null": (0.0, 0.0, 0.0, 0.0),
    "heterogeneous": (1.0, 1.0, -1.0, -1.0),
}
WORLD_SCALE = 0.30
IDIO_SCALE = 0.12


@dataclass(frozen=True)
class SearchResult:
    action: int
    action_values: tuple[float, ...]
    sample_counts: tuple[tuple[int, ...], ...]
    calls: int
    eliminated: tuple[tuple[tuple[int, int], ...], ...]
    phases: tuple[int, ...]


class LeafTape:
    """Predefined per-leaf idiosyncratic tape and paired/independent world shocks."""

    def __init__(self, seed: int, scenario: str, paired: bool, budget: int,
                 means=MEANS, bank: "LeafRandomBank | None" = None):
        if scenario not in SHOCK_LOADINGS:
            raise ValueError(f"unknown shock scenario: {scenario}")
        self.seed = int(seed)
        self.paired = bool(paired)
        self.budget = int(budget)
        self.means = means
        self.loadings = SHOCK_LOADINGS[scenario]
        self.bank = bank or LeafRandomBank(seed, budget, means)
        if self.bank.seed != seed or self.bank.budget != budget:
            raise ValueError("random bank seed/budget does not match this leaf tape")

    def value(self, i: int, j: int, sample_index: int) -> float:
        if not 0 <= sample_index < self.budget:
            raise ValueError("leaf sample index exceeds the registered budget")
        value = (self.means[i][j] + self.world_component(i, j, sample_index)
                 + self.idiosyncratic_component(i, j, sample_index))
        if not -1.0 <= value <= 1.0:
            raise AssertionError("registered reward escaped [-1, 1]")
        return value

    def world_component(self, i: int, j: int, sample_index: int) -> float:
        z = (self.bank.common_world[sample_index] if self.paired
             else self.bank.world_by_leaf[i, j][sample_index])
        return WORLD_SCALE * self.loadings[i] * z

    def idiosyncratic_component(self, i: int, j: int, sample_index: int) -> float:
        return IDIO_SCALE * self.bank.idio_by_leaf[i, j][sample_index]


class LeafRandomBank:
    """Seed-bound outcome tapes shared by paired arms; instantiated once per stream."""

    def __init__(self, seed: int, budget: int, means=MEANS):
        self.seed = int(seed)
        self.budget = int(budget)
        self.common_world = _rademacher_tape(seed + 0x8621, budget)
        self.world_by_leaf = {
            (i, j): _rademacher_tape(seed + 0x8700 + i * 17 + j, budget)
            for i in range(len(means)) for j in range(len(means[i]))
        }
        self.idio_by_leaf = {
            (i, j): _rademacher_tape(seed + 0x8800 + i * 19 + j, budget)
            for i in range(len(means)) for j in range(len(means[i]))
        }


def _rademacher_tape(seed: int, length: int) -> tuple[int, ...]:
    rng = random.Random(seed)
    return tuple(1 if rng.getrandbits(1) else -1 for _ in range(length))


def _as_rational(value) -> Fraction:
    """Map a recorded leaf mean to a decimal rational (0.2 -> 1/5), not a binary float."""
    if isinstance(value, Fraction):
        return value
    return Fraction(str(value))


def exact_action_values(means=MEANS) -> tuple[float, ...]:
    """Exact finite max-min oracle; no sampler or search code is consulted."""
    if not means or any(not row for row in means):
        raise ValueError("max-min tree requires nonempty subtrees")
    return tuple(float(min(_as_rational(value) for value in row)) for row in means)


def srmcts(tape: LeafTape, budget: int) -> SearchResult:
    """Reimplement Algorithm 2 SR-MCTS with deterministic index tie-breaking."""
    means = tape.means
    k_count = len(means)
    leaf_counts = tuple(len(row) for row in means)
    if len(set(leaf_counts)) != 1:
        raise ValueError("registered implementation requires equal subtree arity")
    leaves_per_tree = leaf_counts[0]
    total_leaves = k_count * leaves_per_tree
    if budget <= total_leaves:
        raise ValueError("SR-MCTS requires a budget greater than K*L")
    active = {(i, j) for i in range(k_count) for j in range(leaves_per_tree)}
    sums = {(i, j): Fraction(0) for i, j in active}
    counts = {(i, j): 0 for i, j in active}
    eliminated: list[tuple[tuple[int, int], ...]] = []
    phase_targets: list[int] = []
    harmonic = sum(1.0 / r for r in range(1, total_leaves + 1))
    phase = 1

    while phase <= total_leaves - 1:
        target_n = math.ceil((budget - total_leaves) /
                             (harmonic * (total_leaves + 1 - phase)))
        phase_targets.append(target_n)
        for i, j in sorted(active):
            while counts[i, j] < target_n:
                index = counts[i, j]
                sums[i, j] += _as_rational(tape.value(i, j, index))
                counts[i, j] += 1

        empirical = {leaf: sums[leaf] / counts[leaf] for leaf in active}
        active_trees = sorted({i for i, _ in active})
        minima = {
            i: min(empirical[leaf] for leaf in active if leaf[0] == i)
            for i in active_trees
        }
        best_tree = max(active_trees, key=lambda i: (minima[i], -i))
        best_value = minima[best_tree]
        gaps: dict[tuple[int, int], Fraction] = {}
        for i, j in active:
            if i == best_tree:
                other_best = max(minima[q] for q in active_trees if q != best_tree)
                gaps[i, j] = empirical[i, j] - other_best
            else:
                gaps[i, j] = max(best_value - minima[i], empirical[i, j] - minima[i])
        max_gap = max(gaps.values())
        whole_tree = next((i for i in active_trees if i != best_tree and all(
            gaps[leaf] == max_gap for leaf in active if leaf[0] == i
        )), None)
        if whole_tree is not None:
            removed = tuple(sorted(leaf for leaf in active if leaf[0] == whole_tree))
        else:
            removed = (min(leaf for leaf in active if gaps[leaf] == max_gap),)
        if not removed or len(removed) >= len(active):
            raise AssertionError("SR-MCTS elimination removed every active leaf")
        active.difference_update(removed)
        eliminated.append(removed)
        phase += len(removed)
        if len({i for i, _ in active}) == 1:
            break

    calls = sum(counts.values())
    if calls > budget:
        raise AssertionError(f"SR-MCTS exceeded budget: {calls}>{budget}")
    final_trees = sorted({i for i, _ in active})
    empirical_values = tuple(
        min(sums[i, j] / counts[i, j] for j in range(leaves_per_tree))
        for i in range(k_count)
    )
    if len(final_trees) == 1:
        action = final_trees[0]
    else:
        action = max(final_trees, key=lambda i: (empirical_values[i], -i))
    count_matrix = tuple(tuple(counts[i, j] for j in range(leaves_per_tree))
                         for i in range(k_count))
    return SearchResult(
        action, tuple(float(value) for value in empirical_values), count_matrix, calls,
        tuple(eliminated), tuple(phase_targets),
    )


def uniform_search(tape: LeafTape, budget: int) -> SearchResult:
    means = tape.means
    k_count = len(means)
    leaves_per_tree = len(means[0])
    total_leaves = k_count * leaves_per_tree
    base, remainder = divmod(budget, total_leaves)
    sums = [[0.0 for _ in range(leaves_per_tree)] for _ in range(k_count)]
    counts = [[0 for _ in range(leaves_per_tree)] for _ in range(k_count)]
    for rank, (i, j) in enumerate((i, j) for i in range(k_count) for j in range(leaves_per_tree)):
        count = base + int(rank < remainder)
        for sample_index in range(count):
            sums[i][j] += tape.value(i, j, sample_index)
        counts[i][j] = count
    values = tuple(min(sums[i][j] / counts[i][j] for j in range(leaves_per_tree))
                   for i in range(k_count))
    action = max(range(k_count), key=lambda i: (values[i], -i))
    return SearchResult(action, values, tuple(tuple(row) for row in counts), budget, (), ())
