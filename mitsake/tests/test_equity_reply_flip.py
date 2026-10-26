"""EX-023 equity-reply flip. Default search leaves the flag off."""

from scrabble_engine.agents import SearchAgent, flip_index


def test_flip_keeps_equity_on_tie():
    assert flip_index([5.0, 5.0]) == 0


def test_flip_takes_strict_winner():
    assert flip_index([1.0, 4.0]) == 1


def test_flip_keeps_equity_when_it_leads():
    assert flip_index([6.0, 2.0]) == 0


def test_default_agent_flip_off():
    agent = SearchAgent()
    assert agent.equity_reply_flip is False
    assert agent.equity_reply_scope == "all"
    assert agent.reply_eval == "max_score"


def test_depth2_rejects_flip():
    try:
        SearchAgent(rollout_depth=2, equity_reply_flip=True)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_bad_scope_rejected():
    try:
        SearchAgent(equity_reply_flip=True, equity_reply_scope="wide")
    except ValueError:
        return
    raise AssertionError("expected ValueError")
