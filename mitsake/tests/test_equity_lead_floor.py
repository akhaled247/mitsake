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


def test_native_depth1_floor_keeps_static_root_without_leaving_rust(monkeypatch):
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.native_bridge import native_rank_search_candidates

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    view = Game.new(lexicon, seed=13110001).public_view()
    expected = native_rank_search_candidates(view, candidates=6, candidate_pool="equity")[0]
    agent = SearchAgent(candidates=6, trials=4, rollout_depth=1,
                        equity_lead_floor=1_000_000.0, consider_exchanges=False)

    assert agent._rust_rollout_eligible() is True
    chosen = agent.choose(view)

    assert chosen.placement_key() == expected.placement_key()
    assert agent.last_stats is not None
    assert agent.last_stats.simulations == 24
