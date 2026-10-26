"""M-151: pair_trial_samples on EX-182-class kwargs — rust eligibility only."""

import pytest

from scrabble_engine.agents import SearchAgent

pytest.importorskip("scrabble_native")


def test_ex182_pair_trial_samples_rust_eligible(monkeypatch):
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    agent = SearchAgent(
        seed=7,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        candidate_pool="equity_score_union",
        reply_eval="max_score",
        rollout_utility="legacy",
        pair_trial_samples=True,
    )
    assert agent._rust_rollout_eligible() is True
