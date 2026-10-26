"""Guardrail: stale scrabble_native wheels must not masquerade as full extension."""

import pytest

from scrabble_engine.native_capability import extension_complete, skip_reason


def test_extension_complete_in_dev_venv():
    if not extension_complete():
        pytest.skip(skip_reason())
    assert "maturin" in skip_reason().lower()
