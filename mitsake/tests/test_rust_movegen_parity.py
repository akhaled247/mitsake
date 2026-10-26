"""R1-5: Rust list_plays matches Python generate_plays (sorted placement keys)."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

from pathlib import Path

import pytest

from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, load_wordlist
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_list_plays
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

pytest.importorskip("scrabble_native")

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEX = default_lexicon_path()
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def _keys(plays):
    return sorted(p.placement_key() for p in plays)


def _parity(board, rack, lexicon):
    py = generate_plays(board, rack, lexicon)
    rust = native_list_plays(board, rack, lexicon)
    assert _keys(py) == _keys(rust)
    assert {p.score for p in py} == {p.score for p in rust}


def test_opening_fixture():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = Game.load(str(OPENING), lexicon)
    view = game.public_view()
    _parity(view.board, view.rack, lexicon)


def test_after_greedy_opening():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view()
    _parity(view.board, view.rack, lexicon)


def test_tiny_lexicon_center():
    lexicon = Lexicon(["AT", "TA", "CAT"])
    game = Game.new(lexicon, seed=2)
    view = game.public_view()
    _parity(view.board, view.rack, lexicon)
