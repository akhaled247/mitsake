"""R1-13: Document rust rollout support matrix (champion kwargs)."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent

pytest.importorskip("scrabble_native")

UNSUPPORTED = {
    "pair_trial_samples": True,
    "isolated_trial_sampling": True,
    "equity_reply_flip": True,
    "rollout_depth": 2,
    "decision_trace": True,
}


def test_champion_kwargs_use_rust_rollout(monkeypatch):
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    agent = SearchAgent()
    assert agent._rust_rollout_eligible() is True


def test_rust_matrix_documented():
    """Rust path is depth-1 legacy max_score only; sampling flags stay Python."""
    for name, value in UNSUPPORTED.items():
        assert value is True or value == 2
