"""M745 restricted-sequence double-oracle prototype for finite EFGs.

Opt-in research code. It is not connected to a production agent.
"""
from __future__ import annotations

from dataclasses import replace
from time import perf_counter
from typing import Hashable

import numpy as np
from scipy.optimize import linprog

from .m742_subgame import (
    Chance, CompiledGame, Decision, Node, Terminal, _maximin, _actions_by_infoset,
    compile_game,
)


def _restrict_tree(node: Node, support: dict[tuple[int, Hashable], set[Hashable]]) -> Node:
    if isinstance(node, Terminal):
        return node
    if isinstance(node, Chance):
        return Chance(tuple((p, _restrict_tree(child, support)) for p, child in node.outcomes))
    allowed = support[(node.player, node.information_key)]
    return Decision(node.player, node.information_key, tuple(
        (action, _restrict_tree(child, support))
        for action, child in node.actions if action in allowed
    ))


def _edge_count(node: Node) -> int:
    if isinstance(node, Terminal):
        return 0
    children = (child for _, child in node.outcomes) if isinstance(node, Chance) else (
        child for _, child in node.actions
    )
    return sum(1 + _edge_count(child) for child in children)


def _embed_plan(restricted_sequences, restricted_plan, full_sequences):
    values = dict(zip(restricted_sequences, restricted_plan))
    return np.asarray([values.get(seq, 0.0) for seq in full_sequences], dtype=float)


def _best_response(compiled: CompiledGame, opponent_plan: np.ndarray, player: int):
    """Exact realization-plan best response against one full-game plan."""
    if player == 0:
        c = -(compiled.payoff @ opponent_plan)
        aeq, beq = compiled.row_constraints, compiled.row_rhs
    else:
        c = compiled.payoff.T @ opponent_plan
        aeq, beq = compiled.col_constraints, compiled.col_rhs
    result = linprog(c, A_eq=aeq, b_eq=beq, bounds=(0.0, None), method="highs")
    if not result.success:
        raise RuntimeError(f"M745 best-response LP failed: {result.message}")
    return result.x, float(-result.fun if player == 0 else result.fun)


def solve_restricted_double_oracle(root: Node, *, tolerance: float = 1e-8,
                                   max_iterations: int = 256) -> dict:
    """Solve an EFG by adding exact best-response sequences to a restricted game."""
    actions, _ = _actions_by_infoset(root)
    support = {info: {sorted(ids, key=repr)[0]} for info, ids in actions.items()}
    full = compile_game(root)
    full_row_index = {seq: i for i, seq in enumerate(full.row_sequences)}
    full_col_index = {seq: i for i, seq in enumerate(full.col_sequences)}
    traversals = full.terminal_paths
    edge_expansions = 2 * _edge_count(root)  # information-set walk + payoff collection
    matrix_entries = []
    started = perf_counter()

    for iteration in range(1, max_iterations + 1):
        restricted_root = _restrict_tree(root, support)
        restricted = compile_game(restricted_root)
        traversals += restricted.terminal_paths
        edge_expansions += 3 * _edge_count(restricted_root)
        value, row_plan, _ = _maximin(restricted)
        swapped = replace(
            restricted,
            payoff=-restricted.payoff.T,
            row_sequences=restricted.col_sequences,
            col_sequences=restricted.row_sequences,
            row_constraints=restricted.col_constraints,
            row_rhs=restricted.col_rhs,
            col_constraints=restricted.row_constraints,
            col_rhs=restricted.row_rhs,
        )
        opponent_value, col_plan, _ = _maximin(swapped)
        gap = abs(value + opponent_value)
        if gap > tolerance:
            raise ArithmeticError(f"restricted-game duality gap {gap}")
        matrix_entries.append(int(restricted.payoff.size))

        x = _embed_plan(restricted.row_sequences, row_plan, full.row_sequences)
        y = _embed_plan(restricted.col_sequences, col_plan, full.col_sequences)
        br_x, row_br_value = _best_response(full, y, 0)
        br_y, col_br_value = _best_response(full, x, 1)
        row_gap = max(0.0, row_br_value - value)
        col_gap = max(0.0, value - col_br_value)
        if max(row_gap, col_gap) <= tolerance:
            return {
                "value": value,
                "exploitability_gap": max(row_gap, col_gap),
                "iterations": iteration,
                "full_matrix_shape": list(full.payoff.shape),
                "restricted_matrix_shape": list(restricted.payoff.shape),
                "full_matrix_entries": int(full.payoff.size),
                "restricted_matrix_entries": int(restricted.payoff.size),
                "peak_restricted_matrix_entries": max(matrix_entries),
                "terminal_path_traversals": traversals,
                "edge_expansions": edge_expansions,
                "full_terminal_paths": full.terminal_paths,
                "elapsed_seconds": perf_counter() - started,
            }

        added = 0
        for player, plan, sequences in (
            (0, br_x, full.row_sequences), (1, br_y, full.col_sequences),
        ):
            for sequence, mass in zip(sequences, plan):
                if mass <= tolerance or sequence[0] == "empty":
                    continue
                info, action = sequence
                if action not in support[info]:
                    support[info].add(action)
                    added += 1
        if added == 0:
            raise RuntimeError(
                f"M745 oracle made no support progress with exploitability "
                f"{max(row_gap, col_gap):.12g}"
            )
    raise TimeoutError(f"M745 exceeded {max_iterations} iterations")
