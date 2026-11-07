"""EX-266 Gumbel root-policy activation and diagnostics."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import SearchAgent


def test_gumbel_policy_requires_registered_court():
    with pytest.raises(ValueError, match="registered EX-266 court"):
        SearchAgent(
            rollout_depth=2,
            candidates=12,
            trials=64,
            rollout_depth_ms_cap=1200.0,
            candidate_pool="equity_score_union",
            search_gumbel_root_policy_improvement=True,
        )


def test_gumbel_policy_selects_distinct_roots_and_emits_ranks(monkeypatch):
    pytest.importorskip("scrabble_native")
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.repo_layout import AI_VAULT_ROOT
    from scrabble_engine.search_diagnostics import search_agent_game_diagnostics

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.load(str(AI_VAULT_ROOT / "experiments" / "sample_opening.json"), lexicon)
    agent = SearchAgent(
        seed=20265566,
        exact_endgame=False,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_gumbel_root_policy_improvement=True,
    )

    move = agent.choose(game.public_view(0))

    assert move is not None
    stats = agent.last_stats
    assert stats is not None
    assert stats.gumbel_pool_ranks == list(range(1, 17))
    assert len(stats.gumbel_selected_roots) == 12
    assert len(set(stats.gumbel_selected_roots)) == 12
    assert len(stats.gumbel_q_ranks) == 12
    assert len(stats.depth2_candidate_visits) == 12
    assert all(0.0 <= rank <= 1.0 for rank in stats.gumbel_q_ranks)
    summary = search_agent_game_diagnostics(agent)
    assert summary["gumbel_policy_decisions"] == 1
    assert sum(summary["gumbel_selected_root_rank_counts"]) == 12


def test_disabled_gumbel_flag_preserves_same_seed_rust_path(monkeypatch):
    pytest.importorskip("scrabble_native")
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
    from scrabble_engine.repo_layout import AI_VAULT_ROOT

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.load(str(AI_VAULT_ROOT / "experiments" / "sample_opening.json"), lexicon)
    view = game.public_view(0)
    kwargs = dict(
        seed=13,
        exact_endgame=False,
        candidates=8,
        trials=1,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
    )
    default_agent = SearchAgent(**kwargs)
    explicit_off_agent = SearchAgent(**kwargs, search_gumbel_root_policy_improvement=False)

    default_move = default_agent.choose(view)
    explicit_off_move = explicit_off_agent.choose(view)

    assert default_move.placement_key() == explicit_off_move.placement_key()
    assert default_agent.rng.getstate() == explicit_off_agent.rng.getstate()
