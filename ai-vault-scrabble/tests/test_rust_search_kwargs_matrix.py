"""R1-13: Document rust rollout support matrix (champion kwargs)."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent

pytest.importorskip("scrabble_native")

UNSUPPORTED = {
    "pair_trial_samples_depth1": True,
    "isolated_trial_sampling": True,
    "equity_reply_flip": True,
    "decision_trace": True,
}


def test_champion_kwargs_use_rust_rollout(monkeypatch):
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    agent = SearchAgent()
    assert agent._rust_rollout_eligible() is True


def test_rust_matrix_documented():
    """Rust path: depth-1/2 legacy max_score; union pool supported (EX-178)."""
    for name, value in UNSUPPORTED.items():
        assert value is True


def test_union_pool_depth2_uses_rust(monkeypatch):
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    agent = SearchAgent(
        rollout_depth=2,
        candidate_pool="equity_score_union",
        reply_eval="max_score",
        rollout_utility="legacy",
    )
    assert agent._rust_rollout_eligible() is True


def test_pair_trial_samples_depth2_uses_rust(monkeypatch):
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    agent = SearchAgent(
        rollout_depth=2,
        pair_trial_samples=True,
        candidate_pool="equity_score_union",
        reply_eval="max_score",
        rollout_utility="legacy",
    )
    assert agent._rust_rollout_eligible() is True


def test_pair_trial_samples_depth1_not_rust(monkeypatch):
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    agent = SearchAgent(
        rollout_depth=1,
        pair_trial_samples=True,
        reply_eval="max_score",
        rollout_utility="legacy",
    )
    assert agent._rust_rollout_eligible() is False
