"""Pytest defaults: champion tests assume Python search unless the module is rust-specific."""

from __future__ import annotations

import pytest

_RUST_ENGINE_MODULES = frozenset(
    {
        "test_search_backend_flag.py",
        "test_match_eval_rust_backend.py",
    }
)


@pytest.fixture(autouse=True)
def _scrabble_engine_default(monkeypatch, request):
    path = request.node.fspath.basename
    if path.startswith("test_rust_") or path in _RUST_ENGINE_MODULES:
        return
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
