"""M-95: selective depth-2 when top-2 equity gap is tight."""

from __future__ import annotations

from pathlib import Path

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

OPENING = Path(__file__).resolve().parents[1] / "AI_Vault/experiments/sample_opening.json"


def test_depth2_equity_gap_gate_skips_depth2_on_opening():
    lex = load_wordlist(default_lexicon_path())
    game = build_after_one_greedy_opening(OPENING, lex)
    view = game.public_view(0)
    baseline = SearchAgent(
        seed=11,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
    )
    gated = SearchAgent(
        seed=11,
        candidates=4,
        trials=2,
        rollout_depth=2,
        rollout_depth_ms_cap=1200.0,
        exact_endgame=False,
        depth2_equity_gap_max=0.0,
    )
    baseline.choose(view)
    gated.choose(view)
    assert baseline.last_stats is not None
    assert gated.last_stats is not None
    assert gated.last_stats.depth2_equity_gated
    assert gated.last_stats.depth2_trials_full == 0
    assert baseline.last_stats.depth2_trials_full > 0


def test_depth2_equity_gap_max_requires_depth2():
    with pytest.raises(ValueError):
        SearchAgent(rollout_depth=1, depth2_equity_gap_max=5.0)
