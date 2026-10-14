"""EX-022 equity lead floor. Default search does not use it."""

from scrabble_engine.agents import SearchAgent, _keep_rollout_override


def test_floor_keeps_equity_when_lead_is_small():
    assert _keep_rollout_override(3.0, 8.0, False) is False


def test_floor_keeps_override_when_lead_clears():
    assert _keep_rollout_override(8.0, 8.0, False) is True


def test_floor_off_keeps_override():
    assert _keep_rollout_override(0.0, None, False) is True


def test_equity_pick_is_unchanged():
    assert _keep_rollout_override(0.0, 8.0, True) is True


def test_default_agent_has_no_floor():
    agent = SearchAgent()
    assert agent.equity_lead_floor is None
    assert agent.rollout_depth == 1


def test_depth2_rejects_floor():
    try:
        SearchAgent(rollout_depth=2, equity_lead_floor=5.0)
    except ValueError:
        return
    raise AssertionError("expected ValueError")
