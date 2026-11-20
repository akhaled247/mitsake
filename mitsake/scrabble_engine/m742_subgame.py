"""M742 sampled-history subgame compilation and sequence-form solution.

This module is opt-in research code. It compiles an already sampled finite
extensive-form tree; it neither samples hidden Scrabble states nor changes the
production search path.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Hashable, TypeAlias

import numpy as np
from scipy.optimize import linprog


@dataclass(frozen=True, slots=True)
class Terminal:
    payoff: float  # player 0 utility; player 1 receives its negation


@dataclass(frozen=True, slots=True)
class Chance:
    outcomes: tuple[tuple[float, "Node"], ...]


@dataclass(frozen=True, slots=True)
class Decision:
    player: int
    information_key: Hashable
    actions: tuple[tuple[Hashable, "Node"], ...]


Node: TypeAlias = Terminal | Chance | Decision


@dataclass(frozen=True, slots=True)
class CompiledGame:
    payoff: np.ndarray
    row_sequences: tuple[Hashable, ...]
    col_sequences: tuple[Hashable, ...]
    row_constraints: np.ndarray
    row_rhs: np.ndarray
    col_constraints: np.ndarray
    col_rhs: np.ndarray
    information_sets: int
    terminal_paths: int


def _actions_by_infoset(root: Node) -> tuple[dict[tuple[int, Hashable], tuple[Hashable, ...]], dict]:
    action_sets: dict[tuple[int, Hashable], tuple[Hashable, ...]] = {}
    parents: dict[tuple[int, Hashable], Hashable] = {}

    def walk(node: Node, seqs: tuple[Hashable, Hashable]) -> None:
        if isinstance(node, Terminal):
            if not np.isfinite(float(node.payoff)):
                raise ValueError("terminal payoff must be finite")
            return
        if isinstance(node, Chance):
            if not node.outcomes:
                raise ValueError("chance node needs outcomes")
            probabilities = [float(p) for p, _ in node.outcomes]
            if any(not np.isfinite(p) or p < 0 for p in probabilities):
                raise ValueError("chance probabilities must be finite and nonnegative")
            if abs(sum(probabilities) - 1.0) > 1e-12:
                raise ValueError("chance probabilities must sum to one")
            for _, child in node.outcomes:
                walk(child, seqs)
            return
        if node.player not in (0, 1):
            raise ValueError("decision player must be 0 or 1")
        if not node.actions:
            raise ValueError("decision node needs at least one legal action")
        ids = tuple(action for action, _ in node.actions)
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate legal action in a decision node")
        info = (node.player, node.information_key)
        old = action_sets.setdefault(info, ids)
        if old != ids:
            raise ValueError("legal action support differs inside one information set")
        parent = seqs[node.player]
        prior = parents.setdefault(info, parent)
        if prior != parent:
            raise ValueError("information set violates perfect recall")
        for action, child in node.actions:
            next_seqs = list(seqs)
            next_seqs[node.player] = (info, action)
            walk(child, (next_seqs[0], next_seqs[1]))

    walk(root, (("empty", 0), ("empty", 1)))
    return action_sets, parents


def compile_game(root: Node) -> CompiledGame:
    """Compile a perfect-recall two-player tree into sequence form.

    Chance probabilities are folded into terminal coefficients. Information
    sets must have identical action support and one own-player predecessor
    sequence, which prevents hidden-state leakage and policy inconsistency.
    """
    action_sets, parents = _actions_by_infoset(root)
    empty = (("empty", 0), ("empty", 1))
    sequences: list[set[Hashable]] = [{empty[0]}, {empty[1]}]
    children: dict[tuple[int, Hashable], tuple[Hashable, ...]] = {}
    for info, actions in action_sets.items():
        player, _ = info
        child_seqs = tuple((info, action) for action in actions)
        children[info] = child_seqs
        sequences[player].update(child_seqs)
    ordered = [tuple(sorted(s, key=repr)) for s in sequences]
    index = [{seq: i for i, seq in enumerate(group)} for group in ordered]

    constraints: list[np.ndarray] = []
    rhs: list[np.ndarray] = []
    for player in (0, 1):
        rows = [np.eye(len(ordered[player]))[index[player][empty[player]]]]
        values = [1.0]
        for info in sorted((k for k in action_sets if k[0] == player), key=repr):
            row = np.zeros(len(ordered[player]))
            row[index[player][parents[info]]] = 1.0
            for seq in children[info]:
                row[index[player][seq]] -= 1.0
            rows.append(row)
            values.append(0.0)
        constraints.append(np.vstack(rows))
        rhs.append(np.asarray(values))

    payoff = np.zeros((len(ordered[0]), len(ordered[1])), dtype=float)
    terminals = 0

    def collect(node: Node, seqs: tuple[Hashable, Hashable], prob: float) -> None:
        nonlocal terminals
        if isinstance(node, Terminal):
            terminals += 1
            payoff[index[0][seqs[0]], index[1][seqs[1]]] += prob * float(node.payoff)
        elif isinstance(node, Chance):
            for chance, child in node.outcomes:
                collect(child, seqs, prob * float(chance))
        else:
            info = (node.player, node.information_key)
            for action, child in node.actions:
                next_seqs = list(seqs)
                next_seqs[node.player] = (info, action)
                collect(child, (next_seqs[0], next_seqs[1]), prob)

    collect(root, empty, 1.0)
    return CompiledGame(
        payoff=payoff,
        row_sequences=ordered[0], col_sequences=ordered[1],
        row_constraints=constraints[0], row_rhs=rhs[0],
        col_constraints=constraints[1], col_rhs=rhs[1],
        information_sets=len(action_sets), terminal_paths=terminals,
    )


def _maximin(compiled: CompiledGame) -> tuple[float, np.ndarray, np.ndarray]:
    """Solve max_x min_y x'Ay using the sequence-form realization LP."""
    a = compiled.payoff
    e, e_rhs = compiled.row_constraints, compiled.row_rhs
    f, f_rhs = compiled.col_constraints, compiled.col_rhs
    m = a.shape[0]
    qn = f.shape[0]
    # Variables are row realization plan x >= 0 and free dual q.
    objective = np.r_[np.zeros(m), -f_rhs]
    aub = np.column_stack((-a.T, f.T))
    bub = np.zeros(a.shape[1])
    aeq = np.column_stack((e, np.zeros((e.shape[0], qn))))
    beq = e_rhs
    result = linprog(
        objective, A_ub=aub, b_ub=bub, A_eq=aeq, b_eq=beq,
        bounds=[(0.0, None)] * m + [(None, None)] * qn, method="highs",
    )
    if not result.success:
        raise RuntimeError(f"sequence-form maximin LP failed: {result.message}")
    return float(-result.fun), result.x[:m], result.x[m:]


def solve(root: Node) -> dict:
    compiled = compile_game(root)
    value, row_plan, _ = _maximin(compiled)
    swapped = CompiledGame(
        payoff=-compiled.payoff.T,
        row_sequences=compiled.col_sequences,
        col_sequences=compiled.row_sequences,
        row_constraints=compiled.col_constraints,
        row_rhs=compiled.col_rhs,
        col_constraints=compiled.row_constraints,
        col_rhs=compiled.row_rhs,
        information_sets=compiled.information_sets,
        terminal_paths=compiled.terminal_paths,
    )
    opponent_value, col_plan, _ = _maximin(swapped)
    gap = abs(value + opponent_value)
    if gap > 1e-8:
        raise ArithmeticError(f"sequence-form primal/dual gap {gap}")
    return {
        "value": value,
        "opponent_value": -opponent_value,
        "duality_gap": gap,
        "row_realization_plan": row_plan.tolist(),
        "col_realization_plan": col_plan.tolist(),
        "row_sequences": compiled.row_sequences,
        "col_sequences": compiled.col_sequences,
        "information_sets": compiled.information_sets,
        "terminal_paths": compiled.terminal_paths,
        "matrix_shape": compiled.payoff.shape,
    }


def enumerate_pure_policies(root: Node, *, max_policies: int = 2000) -> tuple[list[tuple], list[tuple]]:
    """Enumerate deterministic policies for a tiny independent normal-form oracle."""
    action_sets, _ = _actions_by_infoset(root)
    policies = []
    for player in (0, 1):
        infos = sorted((i for i in action_sets if i[0] == player), key=repr)
        counts = 1
        for info in infos:
            counts *= len(action_sets[info])
        if counts > max_policies:
            raise ValueError("pure policy enumeration exceeds fixture cap")
        policies.append([
            tuple(zip(infos, selected))
            for selected in product(*(action_sets[i] for i in infos))
        ] if infos else [tuple()])
    return policies[0], policies[1]


def normal_form_payoff(root: Node, row_policy: tuple, col_policy: tuple) -> float:
    """Expected player-0 payoff for a deterministic policy pair."""
    policy = [dict(row_policy), dict(col_policy)]

    def value(node: Node) -> float:
        if isinstance(node, Terminal):
            return float(node.payoff)
        if isinstance(node, Chance):
            return sum(float(p) * value(child) for p, child in node.outcomes)
        info = (node.player, node.information_key)
        selected = policy[node.player][info]
        child = dict(node.actions).get(selected)
        if child is None:
            raise ValueError("policy selected an unavailable action")
        return value(child)

    return value(root)
