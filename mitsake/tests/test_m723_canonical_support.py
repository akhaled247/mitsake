import pytest

from scrabble_engine.m723_canonical_support import validate_canonical_support


def test_python_native_legal_sets_can_match_while_tie_order_differs():
    result = validate_canonical_support(
        ["a", "b", "c"], ["c", "b", "a"], ["c", "b", "a"], ["c", "b"],
        shortlist_width=2)
    assert result["python_rust_legal_sets_equal"]
    assert result["rust_full_ranked_covers_legal"]
    assert result["rust_shortlist_is_full_order_prefix"]
    assert result["passed"]


def test_python_native_legal_set_mismatch_fails_with_subcondition_report():
    with pytest.raises(ValueError, match="python_rust_legal_sets_equal.*False"):
        validate_canonical_support(["a", "b"], ["a", "c"], ["a", "c"], ["a"])


def test_native_full_ranked_must_cover_legal_set_once():
    with pytest.raises(ValueError, match="rust_full_ranked_covers_legal.*False"):
        validate_canonical_support(["a", "b"], ["a", "b"], ["a", "a"], ["a"])


def test_native_shortlist_must_equal_canonical_full_order_prefix():
    with pytest.raises(ValueError, match="rust_shortlist_is_full_order_prefix.*False"):
        validate_canonical_support(list(range(12)), list(range(12)), list(range(12)), list(reversed(range(12))))
