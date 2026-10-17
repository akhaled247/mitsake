"""R1-11: match_eval records search_backend and rust/python runs agree on 2 games."""

from __future__ import annotations

import pytest

from scrabble_engine.match_eval import play_series_recorded

pytest.importorskip("scrabble_native")


def test_search_backend_field_and_parity(monkeypatch):
    kwargs = {
        "lexicon_path": "lexicons/enable1.txt",
        "agent_a": "search",
        "agent_b": "heuristic",
        "games": 2,
        "seed": 20261650,
        "search_exact_endgame": False,
    }
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    py = play_series_recorded(**kwargs)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust = play_series_recorded(**kwargs)
    assert py["search_backend"] == "python"
    assert rust["search_backend"] == "rust"
    assert rust["movegen_backend"] == "native"
    assert rust["movegen_backend"] == "native"
    assert [g["spread_a"] for g in py["games_detail"]] == [
        g["spread_a"] for g in rust["games_detail"]
    ]
