from scripts.m702_contextual import (
    MAX_DEPTH, MAX_NODES, bounded, context, evaluate, node_count,
    random_tree, tree_depth,
)
import random


def test_m702_context_boundaries_are_exhaustive_and_disjoint():
    assert [context(n) for n in range(2, 7)] == ["small", "small", "small", "large", "large"]
    for n in (1, 7):
        try:
            context(n)
        except ValueError:
            pass
        else:
            raise AssertionError(f"unexpected context for rack total {n}")


def test_m702_protected_arithmetic_and_clamps():
    assert evaluate(["div", "move_score", 0.0], {"move_score": 3.5}) == 3.5
    assert evaluate(["mul", 1e9, 1e9], {}) == 1e6
    assert evaluate(["neg", "equity"], {"equity": 2}) == -2


def test_m702_program_generation_is_deterministic_and_bounded():
    a = random_tree(random.Random(7025))
    b = random_tree(random.Random(7025))
    assert a == b
    assert bounded(a)
    assert node_count(a) <= MAX_NODES
    assert tree_depth(a) <= MAX_DEPTH
