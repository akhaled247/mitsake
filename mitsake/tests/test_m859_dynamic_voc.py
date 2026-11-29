from fractions import Fraction as F

from scripts.m859_dynamic_voc import NULL, PRIOR, QUERIES, UTILITIES, exhaustive_oracle
from scrabble_engine.m859_dynamic_voc import (
    best_static_pair, evaluate_policy, immediate_value, myopic_then_best,
    plan_two_queries, validate,
)


def test_exact_dynamic_policy_beats_myopic_and_static_controls():
    dynamic, policy = plan_two_queries(PRIOR, UTILITIES, QUERIES)
    oracle, oracle_policy, rows = exhaustive_oracle()
    myopic, _ = myopic_then_best(PRIOR, UTILITIES, QUERIES)
    static, _ = best_static_pair(PRIOR, UTILITIES, QUERIES)
    assert len(rows) == 12
    assert dynamic == oracle == F(1)
    assert policy == oracle_policy == ("X", (("0", "Y0"), ("1", "Y1")))
    assert myopic == static == F(3, 4)
    assert dynamic - myopic == dynamic - static == F(1, 4)
    for value, first, branches in rows:
        assert evaluate_policy(PRIOR, UTILITIES, QUERIES, first, branches) == value


def test_null_queries_have_no_value_and_ties_are_deterministic():
    assert all(immediate_value(PRIOR, UTILITIES, row) == F(1, 2) for row in NULL.values())
    assert plan_two_queries(PRIOR, UTILITIES, NULL) == (F(1, 2), ("X", (("0", "Y0"), ("1", "Y0"))))


def test_common_utility_shift_preserves_policy_and_shifts_value():
    value, policy = plan_two_queries(PRIOR, UTILITIES, QUERIES)
    shifted = {a: tuple(x + 7 for x in row) for a, row in UTILITIES.items()}
    shifted_value, shifted_policy = plan_two_queries(PRIOR, shifted, QUERIES)
    assert shifted_value == value + 7
    assert shifted_policy == policy


def test_query_likelihoods_must_normalize_per_state():
    malformed = dict(QUERIES)
    malformed["X"] = {
        "0": (F(1),) * 4,
        "1": (F(1), F(0), F(0), F(0)),
    }
    try:
        validate(PRIOR, UTILITIES, malformed)
    except ValueError as exc:
        assert "sum to one" in str(exc)
    else:
        raise AssertionError("malformed query likelihoods accepted")
