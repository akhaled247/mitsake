"""M1241: verify capped common-rack partial-draw search activation."""

from __future__ import annotations

import copy


def test_m1241_clocked_partial_draw_returns_legal_action_under_live_cap(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    from scrabble_engine.agents import GreedyAgent, SearchAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon

    lexicon = get_cached_lexicon(default_lexicon_path())
    game = Game.new(lexicon, seed=124039999)
    greedy = GreedyAgent()
    for _ in range(4):
        game.apply(greedy.choose(game.public_view()))
    view = game.public_view(game.turn)
    agent = SearchAgent(
        seed=124039999,
        candidates=6,
        trials=4,
        rollout_depth=2,
        rollout_depth_ms_cap=2000.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity_score_union",
        depth2_inner_eval="score",
        depth2_objective="spread",
        depth2_transition="legacy",
        search_depth2_allocator="uniform",
        pair_trial_samples=True,
        search_native_partial_opponent_rack=True,
    )
    move = agent.choose(view)
    assert move is not None
    copy.deepcopy(game).apply(move)
    assert agent.last_stats is not None
    root_count = len(agent.last_stats.depth2_candidate_root_ids)
    assert root_count >= 8
    assert len(set(agent.last_stats.depth2_candidate_root_ids)) == root_count
    assert agent.last_stats.depth2_candidate_visits == [4] * root_count
    assert agent.last_stats.depth2_trials_full == 4 * root_count
    # `simulations` is the configured 6 x 4 product. Faster reply evaluation
    # can admit more roots within the clock; completed work is reported by the
    # native trial counters.
    assert agent.last_stats.simulations == 24
    assert agent.last_stats.simulations != agent.last_stats.depth2_trials_full
    assert agent.last_stats.completed_trials == 4 * root_count
    assert agent.last_stats.to_dict()["completed_trials"] == 4 * root_count
    assert agent.last_stats.depth2_trials_fallback_depth1 >= 0
    assert agent.pair_trial_samples
    assert agent.last_stats.native_partial_opponent_rack_active


def test_m1241_partial_draw_rejects_other_work_shapes():
    import pytest
    from scrabble_engine.agents import SearchAgent

    with pytest.raises(ValueError, match="M-1005 serial 12x64"):
        SearchAgent(
            seed=1241,
            candidates=8,
            trials=4,
            rollout_depth=2,
            rollout_depth_ms_cap=2000.0,
            candidate_pool="equity_score_union",
            pair_trial_samples=True,
            search_native_partial_opponent_rack=True,
        )
