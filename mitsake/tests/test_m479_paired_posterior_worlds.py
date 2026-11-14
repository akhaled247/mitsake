from __future__ import annotations

from collections import Counter

import pytest


def test_paired_posterior_worlds_complete_legal_depth2_decisions(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    from test_observed_play_posterior import _transition_views
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.search_sampling import stable_candidate_id

    previous, own_move, current = _transition_views()
    previous.unseen.update({"A": 1, "T": 1})
    previous.bag_count = 6
    current.rack = (previous.rack[0], previous.rack[1])
    current.unseen = Counter({"E": 1, "R": 1, "Q": 2, "O": 1})
    current.bag_count = 3
    common = dict(
        seed=47901,
        candidates=3,
        trials=4,
        exact_endgame_tile_threshold=6,
        opponent_rack_model="observed_play_softmax_posterior",
        reply_eval="max_score",
        rollout_utility="legacy",
        rollout_depth=2,
        rollout_depth_ms_cap=5000.0,
        candidate_pool="equity_score_union",
        depth2_objective="spread",
        depth2_transition="legacy",
        depth2_rack_sampling="uniform",
        search_clock_policy="flat",
        search_depth2_allocator="uniform",
        reject_score_sacrifice_override=True,
    )

    outcomes = []
    for paired in (False, True):
        agent = SearchAgent(**common, pair_trial_samples=paired)
        agent._belief_previous_view = previous
        agent._belief_previous_move = own_move
        move = agent.choose(current)
        stats = agent.last_stats
        assert stats is not None
        assert move.kind == "play"
        assert stats.posterior_updates == 1
        assert stats.posterior_fallbacks == 0
        assert stats.posterior_particles == 64
        assert stats.depth2_trials_full > 0
        outcomes.append((stable_candidate_id(move), stats.depth2_trials_full))

    assert all(move_id > 0 and trials > 0 for move_id, trials in outcomes)
