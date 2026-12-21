"""M-1003 preregistration and equity_select own-response split."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

pytest.importorskip("scrabble_native")

REPO = Path(__file__).resolve().parents[2]
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PREREG = EXP / "M-1003_depth2_equity_select_local_screen_preregistration.md"
PROFILE = EXP / "M-1003_profile.json"


def test_m1003_preregistration_present():
    assert PREREG.is_file()
    text = PREREG.read_text(encoding="utf-8")
    assert "100310007" in text
    assert "equity_select" in text
    assert "before" in text.lower()


def test_equity_select_completes_rust_depth2_trials(monkeypatch):
    from scrabble_engine.agents import GreedyAgent, SearchAgent
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import default_lexicon_path, load_wordlist

    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    lex = load_wordlist(default_lexicon_path())
    game = Game.new(lex, seed=100310037)
    greedy = GreedyAgent()
    for _ in range(4):
        game.apply(greedy.choose(game.public_view()))
    view = game.public_view()
    agent = SearchAgent(
        seed=100310037 ^ 0x1003A000,
        candidates=12,
        trials=64,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity_score_union",
        depth2_inner_eval="equity_select",
    )
    move = agent.choose(view)
    assert move is not None
    assert agent.last_stats is not None
    assert agent.last_stats.simulations == 768
    assert agent.last_stats.depth2_trials_full >= 768


@pytest.mark.skipif(not PROFILE.is_file(), reason="execute M-1003 screen to produce profile")
def test_m1003_profile_integrity():
    data = json.loads(PROFILE.read_text(encoding="utf-8"))
    assert data["experiment_id"] == "M-1003"
    assert data["court"]["fixture_seeds"] == [
        100310007 + 10 * i for i in range(12)
    ]
    assert PROFILE.with_suffix(".md").is_file()