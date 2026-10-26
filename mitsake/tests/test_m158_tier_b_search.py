"""M-158/M-159: match-margin bias + trial rebalance (Tier B search)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import pytest

from scrabble_engine.agents import SearchAgent, _depth2_trial_allocation
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from pathlib import Path

OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def test_depth2_trial_allocation_uniform_when_disabled():
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.agents import _rank_search_candidates

    agent = SearchAgent(candidates=4, trials=3, rollout_depth=2)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=agent.candidates, candidate_pool=agent.candidate_pool
    )
    alloc = _depth2_trial_allocation(view, ranked[:4], 3, 0)
    assert alloc == [3, 3, 3, 3]
    assert sum(alloc) == 3 * 4


def test_depth2_trial_allocation_sums_to_budget():
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    from scrabble_engine.moves import generate_plays
    from scrabble_engine.agents import _rank_search_candidates

    agent = SearchAgent(candidates=6, trials=4, rollout_depth=2)
    plays = generate_plays(view.board, view.rack, view.lexicon)
    ranked = _rank_search_candidates(
        plays, view, candidates=agent.candidates, candidate_pool=agent.candidate_pool
    )[:6]
    alloc = _depth2_trial_allocation(view, ranked, 4, 4)
    assert len(alloc) == 6
    assert all(c >= 1 for c in alloc)
    assert sum(alloc) == 4 * 6


def test_match_margin_weight_rust_eligible(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    agent = SearchAgent(
        rollout_depth=2,
        candidate_pool="equity_score_union",
        match_margin_weight=0.05,
    )
    assert agent._rust_rollout_eligible() is True


def test_trial_rebalance_incompatible_with_pair_trials():
    with pytest.raises(ValueError):
        SearchAgent(
            rollout_depth=2,
            pair_trial_samples=True,
            depth2_trial_rebalance_top_k=4,
        )


def test_rust_depth2_unchanged_when_knobs_default(monkeypatch):
    pytest.importorskip("scrabble_native")
    monkeypatch.delenv("SCRABBLE_ENGINE", raising=False)
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    agent = SearchAgent(
        seed=42,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        candidate_pool="equity_score_union",
    )
    move = agent.choose(view)
    assert move is not None
    assert agent.last_stats is not None
    assert agent.last_stats.depth2_trials_full > 0
