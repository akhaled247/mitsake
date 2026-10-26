"""Detect whether the in-tree ``scrabble_native`` PyO3 extension is fully built."""

from __future__ import annotations

# Minimal surface used across parity tests and ``native_bridge``.
_REQUIRED_SYMBOLS = (
    "search_choose",
    "search_choose_depth2",
    "list_plays",
    "list_plays_kwg",
    "rank_search_candidates_py",
    "game_apply",
    "solve_exact_endgame",
    "init_kwg",
    "trie_contains",
    "nwl23_klv2_loaded",
    "nwl23_macondo_leave",
)


def extension_complete() -> bool:
    try:
        import scrabble_native as native
    except ImportError:
        return False
    return all(hasattr(native, name) for name in _REQUIRED_SYMBOLS)


def skip_reason() -> str:
    return (
        "scrabble_native is missing or is a stale partial wheel "
        "(need: cd mitsake && .venv\\Scripts\\maturin develop --release)"
    )
