from __future__ import annotations

import pytest

from scrabble_engine.m742_subgame import (
    Chance,
    Decision,
    Terminal,
    _actions_by_infoset,
    compile_game,
    solve,
)
from scrabble_engine.m745_double_oracle import (
    _restrict_tree,
    _terminal_path_count,
    solve_restricted_double_oracle,
)
from scrabble_engine.m745_fixtures import make_case


@pytest.mark.parametrize("index", [0, 59, 60, 119])
def test_m745_matches_full_sequence_form_and_has_legal_equilibrium(index):
    tree = make_case(index)
    baseline = solve(tree)
    treatment = solve_restricted_double_oracle(tree)
    assert treatment["value"] == pytest.approx(baseline["value"], abs=1e-8)
    assert treatment["exploitability_gap"] <= 1e-8
    assert treatment["restricted_matrix_entries"] <= treatment["full_matrix_entries"]
    assert treatment["iterations"] <= 256


def test_m745_rejects_invalid_information_partition():
    invalid = Chance((
        (0.5, Decision(0, "shared", (("A", Terminal(1.0)),))),
        (0.5, Decision(0, "shared", (("B", Terminal(-1.0)),))),
    ))
    with pytest.raises(ValueError, match="legal action support differs"):
        solve_restricted_double_oracle(invalid)


def test_m745_restricted_terminal_paths_undercount_full_tree_in_traversal_accounting():
    tree = Decision(
        0,
        "p0",
        (
            ("A", Decision(1, "p1a", (("X", Terminal(2.0)), ("Y", Terminal(0.0))))),
            ("B", Decision(1, "p1b", (("X", Terminal(-3.0)), ("Y", Terminal(-4.0))))),
        ),
    )
    full_paths = compile_game(tree).terminal_paths
    actions, _parents = _actions_by_infoset(tree)
    initial_support = {info: {sorted(ids, key=repr)[0]} for info, ids in actions.items()}
    initial_restricted_paths = _terminal_path_count(_restrict_tree(tree, initial_support))
    assert initial_restricted_paths < full_paths

    baseline = solve(tree)
    treatment = solve_restricted_double_oracle(tree)
    assert treatment["value"] == pytest.approx(baseline["value"], abs=1e-8)
    assert treatment["exploitability_gap"] <= 1e-8
    assert treatment["full_terminal_paths"] == full_paths
    assert treatment["iterations"] == 2
    assert treatment["terminal_path_traversals"] == full_paths + 1 + 2
    assert treatment["terminal_path_traversals"] < full_paths * (1 + treatment["iterations"])
    assert (
        treatment["terminal_path_traversals"]
        >= full_paths + initial_restricted_paths * treatment["iterations"]
    )
