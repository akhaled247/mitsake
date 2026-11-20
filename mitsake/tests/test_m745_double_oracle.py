from __future__ import annotations

import pytest

from scrabble_engine.m742_subgame import Chance, Decision, Terminal, solve
from scrabble_engine.m745_double_oracle import solve_restricted_double_oracle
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
