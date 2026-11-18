import pytest

from scrabble_engine.m724_candidate_support import validate_top12_support


def test_top12_legal_support_checks_membership_without_full_list_order_assumption():
    py = list(range(20))
    rust = list(reversed(py))
    top = list(range(12))
    result = validate_top12_support(py, rust, top)
    assert result["passed"]
    assert result["python_rust_legal_sets_equal"]
    assert result["top12_is_legal"]


def test_top12_support_rejects_legal_set_or_candidate_integrity_failures():
    py = list(range(20))
    with pytest.raises(ValueError, match="integrity failure"):
        validate_top12_support(py, py[:-1] + [21], list(range(12)))
    with pytest.raises(ValueError, match="integrity failure"):
        validate_top12_support(py, py, list(range(11)) + [21])
    with pytest.raises(ValueError, match="integrity failure"):
        validate_top12_support(py, py, list(range(11)) + [0])
