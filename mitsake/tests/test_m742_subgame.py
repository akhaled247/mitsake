from __future__ import annotations

import itertools

import numpy as np
import pytest

from scrabble_engine.m742_subgame import (
    Chance,
    Decision,
    Terminal,
    compile_game,
    enumerate_pure_policies,
    normal_form_payoff,
    solve,
)


def strategy_fusion_tree(*, perfect_information: bool = False):
    worlds = []
    payoff_rows = (
        {"X": 1.0, "Y": -1.0},
        {"X": -1.0, "Y": 1.0},
    )
    for world, payoff in enumerate(payoff_rows):
        opponent = Decision(
            1,
            ("opp", world) if perfect_information else ("opp",),
            (("X", Terminal(payoff["X"])), ("Y", Terminal(payoff["Y"]))),
        )
        root = Decision(
            0,
            ("root", world) if perfect_information else ("root",),
            (("SAFE", Terminal(-0.6)), ("PLAY", opponent)),
        )
        worlds.append((0.5, root))
    return Chance(tuple(worlds))


def private_observation_tree():
    return Chance((
        (0.5, Decision(0, ("p0", "red"), (("take", Terminal(2.0)),))),
        (0.5, Decision(0, ("p0", "blue"), (("take", Terminal(4.0)),))),
    ))


def action_support_tree():
    # Distinct private observations make the different legal supports valid.
    return Chance((
        (0.5, Decision(0, ("rack", "A"), (("A", Terminal(1.0)),))),
        (0.5, Decision(0, ("rack", "B"), (("B", Terminal(3.0)),))),
    ))


def random_tree(rng: np.random.Generator):
    world_payoffs = []
    for world in range(2):
        def expand(depth: int, history: tuple[int, ...]):
            if depth == 4:
                return Terminal(float(rng.integers(-20, 21)))
            player = depth % 2
            info = (player, history)
            return Decision(
                player, info,
                ((0, expand(depth + 1, history + (0,))),
                 (1, expand(depth + 1, history + (1,)))),
            )
        world_payoffs.append((0.5, expand(0, ())))
    return Chance(tuple(world_payoffs))


def normal_form_value(root):
    row, col = enumerate_pure_policies(root, max_policies=2000)
    matrix = [[normal_form_payoff(root, rp, cp) for cp in col] for rp in row]
    # Independent LP formulation for the policy normal form.
    from scripts.m555_zero_sum_subgame_solver import solve_matrix

    return solve_matrix(matrix)["row_guarantee"]


def test_m742_delayed_resolution_reverses_strategy_fusion_fixture():
    result = solve(strategy_fusion_tree())
    perfect_info = solve(strategy_fusion_tree(perfect_information=True))
    assert result["value"] == pytest.approx(0.0, abs=1e-10)
    assert perfect_info["value"] == pytest.approx(-0.6, abs=1e-10)
    assert result["duality_gap"] <= 1e-10


def test_m742_splits_private_observation_and_keeps_action_support_legal():
    private = solve(private_observation_tree())
    support = solve(action_support_tree())
    assert private["value"] == pytest.approx(3.0, abs=1e-10)
    assert private["information_sets"] == 2
    assert support["value"] == pytest.approx(2.0, abs=1e-10)
    assert support["information_sets"] == 2


def test_m742_rejects_different_legal_support_inside_one_information_set():
    invalid = Chance((
        (0.5, Decision(0, "same", (("A", Terminal(0.0)),))),
        (0.5, Decision(0, "same", (("B", Terminal(1.0)),))),
    ))
    with pytest.raises(ValueError, match="legal action support differs"):
        compile_game(invalid)


def test_m742_rejects_imperfect_recall_information_set():
    invalid = Decision(0, "root", (
        ("a", Decision(0, "merged", (("x", Terminal(0.0)),))),
        ("b", Decision(0, "merged", (("x", Terminal(1.0)),))),
    ))
    with pytest.raises(ValueError, match="perfect recall"):
        compile_game(invalid)


def test_m742_seeded_extensive_forms_match_independent_normal_form_lp():
    rng = np.random.Generator(np.random.PCG64(74201))
    errors = []
    for _ in range(100):
        tree = random_tree(rng)
        sequence_value = solve(tree)["value"]
        normal_value = normal_form_value(tree)
        errors.append(abs(sequence_value - normal_value))
    assert max(errors) <= 1e-8
