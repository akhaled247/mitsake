"""Integrity contract for M724's frozen Rust top-12 root support."""
from __future__ import annotations


def validate_top12_support(python_legal_keys, rust_legal_keys, rust_top12_keys) -> dict:
    py, legal, top = list(python_legal_keys), list(rust_legal_keys), list(rust_top12_keys)
    report = {
        "python_legal_unique": len(set(py)) == len(py),
        "rust_legal_unique": len(set(legal)) == len(legal),
        "rust_top12_unique": len(set(top)) == len(top),
        "python_rust_legal_sets_equal": set(py) == set(legal),
        "top12_size_is_12": len(top) == 12,
        "top12_is_legal": set(top).issubset(set(legal)),
    }
    report["passed"] = all(report.values())
    if not report["passed"]:
        raise ValueError(f"M724 legal-set/top-12 support integrity failure: {report}")
    return report
