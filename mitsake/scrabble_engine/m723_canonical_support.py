"""Independent parity contract for the M723 canonical Rust all-legal support."""
from __future__ import annotations

from collections.abc import Sequence


def validate_canonical_support(python_legal_keys: Sequence,
                               rust_legal_keys: Sequence,
                               rust_full_ranked_keys: Sequence,
                               rust_shortlist_keys: Sequence,
                               *, shortlist_width: int = 12) -> dict:
    """Check legal sets separately from Rust's ranked order and control prefix."""
    py, legal, ranked, shortlist = (list(python_legal_keys), list(rust_legal_keys),
                                    list(rust_full_ranked_keys), list(rust_shortlist_keys))
    py_unique = len(set(py)) == len(py)
    legal_unique = len(set(legal)) == len(legal)
    ranked_unique = len(set(ranked)) == len(ranked)
    shortlist_unique = len(set(shortlist)) == len(shortlist)
    legal_set_equal = py_unique and legal_unique and set(py) == set(legal)
    full_ranked_covers_legal = (ranked_unique and len(ranked) == len(legal)
                                and set(ranked) == set(legal))
    shortlist_valid = (len(shortlist) == shortlist_width and shortlist_unique
                       and shortlist == ranked[:shortlist_width])
    report = {
        "python_legal_unique": py_unique,
        "rust_legal_unique": legal_unique,
        "rust_full_ranked_unique": ranked_unique,
        "rust_shortlist_unique": shortlist_unique,
        "python_rust_legal_sets_equal": legal_set_equal,
        "rust_full_ranked_covers_legal": full_ranked_covers_legal,
        "rust_shortlist_is_full_order_prefix": shortlist_valid,
    }
    report["passed"] = all(report.values())
    if not report["passed"]:
        raise ValueError(f"M723 canonical support parity failure: {report}")
    return report
