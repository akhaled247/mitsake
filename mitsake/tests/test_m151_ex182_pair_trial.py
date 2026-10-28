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


def test_ex182_paired_complete_worlds_run_in_rust(monkeypatch):
    from scrabble_engine.agents import SearchAgent
    from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
    from scrabble_engine.repo_layout import AI_VAULT_ROOT
    from scrabble_engine.search_benchmark import build_after_one_greedy_opening

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(
        AI_VAULT_ROOT / "experiments" / "sample_opening.json", lex
    )
    agent = SearchAgent(
        seed=31,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=5000.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
        pair_trial_samples=True,
    )
    assert agent.choose(game.public_view()) is not None
    assert agent.last_stats is not None
    assert agent.last_stats.depth2_trials_full > 0
