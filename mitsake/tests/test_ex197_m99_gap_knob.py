"""M-142 / EX-197: preregistered M-99 gap knob stays rust-eligible."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent

EX197_GAP = 8.0


def test_ex197_gap_knob_rust_rollout_eligible(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    agent = SearchAgent(
        rollout_depth=2,
        candidates=12,
        trials=8,
        candidate_pool="equity_score_union",
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth_ms_cap=1200.0,
        depth2_equity_gap_max=EX197_GAP,
    )
    assert agent._rust_rollout_eligible() is True


def test_ex197_gap_knob_requires_depth2():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=1, depth2_equity_gap_max=EX197_GAP)
