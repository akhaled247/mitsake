"""R1-6: Rust heuristic_choose matches Python HeuristicAgent."""

from __future__ import annotations

import pytest

from scrabble_engine.agents import HeuristicAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.tiles import Tile

pytest.importorskip("scrabble_native")

WORDS = Lexicon(["AT", "TA", "ATE", "EAT", "TEA", "ETA", "CAT", "HAT", "ACT", "AA", "HI", "THE", "HER"])


def _opening_game() -> Game:
    game = Game.new(WORDS, seed=0)
    original = game.racks[0] + game.racks[1] + game.bag
    wanted = []
    for letter in "ATE":
        for index, tile in enumerate(original):
            if not tile.is_blank and tile.letter == letter:
                wanted.append(original.pop(index))
                break
    game.racks[0] = wanted
    game.racks[1] = original[:7]
    game.bag = original[7:]
    game.assert_tile_invariant()
    return game


def test_heuristic_matches_python(monkeypatch):
    monkeypatch.setenv("SCRABBLE_ENGINE", "python")
    view = _opening_game().public_view()
    py_move = HeuristicAgent().choose(view)
    monkeypatch.setenv("SCRABBLE_ENGINE", "rust")
    rust_move = HeuristicAgent().choose(view)
    assert py_move.placement_key() == rust_move.placement_key()
