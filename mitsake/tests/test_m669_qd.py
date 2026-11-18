from __future__ import annotations

import random
import sys
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import m669_qd


def test_expression_grammar_arithmetic_and_protected_division() -> None:
    features = {"move_score": 2.0, "leave_value": 0.5}
    assert m669_qd.evaluate(["add", "move_score", "leave_value"], features) == 2.5
    assert m669_qd.evaluate(["mul", "move_score", ["neg", "leave_value"]], features) == -1.0
    assert m669_qd.evaluate(["div", "move_score", 0.0], features) == 2.0


def test_expression_saturates_finite_output() -> None:
    assert m669_qd.evaluate(["mul", 1e9, 1e9], {}) == 1e6
    assert m669_qd.evaluate(["div", 1.0, 1e-12], {}) == 1.0


def test_mutation_and_crossover_obey_program_limits() -> None:
    rng = random.Random(669)
    left = m669_qd.random_tree(rng)
    right = m669_qd.random_tree(rng)
    for candidate in (
        m669_qd.mutate(left, rng),
        m669_qd.crossover(left, right, rng),
        m669_qd.structural_mutation(left, rng),
    ):
        assert m669_qd.bounded(candidate)
        assert m669_qd.node_count(candidate) <= 31
        assert m669_qd.tree_depth(candidate) <= 6


def test_map_elites_descriptor_has_registered_nine_cells() -> None:
    positions = [
        {
            "actions": [
                {"features": {"move_score": -1.0, "leave_value": 1.0}},
                {"features": {"move_score": 1.0, "leave_value": -1.0}},
            ]
        }
    ]
    assert m669_qd.descriptor("move_score", positions) == (2, 0)
    assert m669_qd.descriptor(["neg", "move_score"], positions) == (0, 2)


def test_offspring_records_registered_operator_and_parent_lineage() -> None:
    rng = random.Random(669)
    left = {"id": "left", "program": "move_score"}
    right = {"id": "right", "program": "leave_value"}
    for _ in range(100):
        program, operator, parents = m669_qd.offspring(left, right, rng)
        assert m669_qd.bounded(program)
        if operator == "subtree_crossover":
            assert parents == ["left", "right"]
        else:
            assert operator in {"subtree_mutation", "structural_mutation"}
            assert parents == ["left"]
