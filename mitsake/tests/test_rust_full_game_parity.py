"""R1-8: Smoke parity — same seeds, Python vs SCRABBLE_ENGINE=rust move history."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

from pathlib import Path

import pytest

from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

pytest.importorskip("scrabble_native")

ROOT = Path(__file__).resolve().parents[1]
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def _move_fingerprint(move) -> str:
    if move.kind == "play":
        return f"play:{move.placement_key()}:{move.score}"
    if move.kind == "exchange":
        return f"exchange:{''.join(sorted(move.exchange))}"
    return f"{move.kind}"


def _run_series(seed: int, turns: int = 12) -> list[str]:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = Game.new(lexicon, seed=seed)
    agent = SearchAgent(seed=seed + 1, candidates=6, trials=4, exact_endgame=False)

    notes: list[str] = []
    for _ in range(turns):
        if game.over:
            break
        move = agent.choose(game.public_view())
        game.apply(move)
        notes.append(_move_fingerprint(move))
    return notes


def _run_crowded_series(agent_seed: int, turns: int = 12) -> list[str]:
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    game = build_after_one_greedy_opening(OPENING, lexicon)
    agent = SearchAgent(seed=agent_seed, candidates=6, trials=4, exact_endgame=False)

    notes: list[str] = []
    for _ in range(turns):
        if game.over:
            break
        move = agent.choose(game.public_view())
        game.apply(move)
        notes.append(_move_fingerprint(move))
    return notes


def _assert_backend_parity(monkeypatch, runner, *runner_args: int):
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py_notes = runner(*runner_args)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_notes = runner(*runner_args)
    assert py_notes == rust_notes


def test_smoke_history_matches_20261601(monkeypatch):
    _assert_backend_parity(monkeypatch, _run_series, 20261601)


def test_smoke_history_matches_20261602(monkeypatch):
    _assert_backend_parity(monkeypatch, _run_series, 20261602, 16)


def test_crowded_opening_replay_parity(monkeypatch):
    _assert_backend_parity(monkeypatch, _run_crowded_series, 20261608, 10)
