from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT
import os
import random
from pathlib import Path

import pytest

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, load_wordlist
from scrabble_engine.moves import generate_plays, generate_plays_max_score
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scrabble_engine.tiles import Tile

pytest.importorskip("scrabble_native")

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEX = default_lexicon_path()
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


@pytest.fixture(autouse=True)
def enable_native(monkeypatch):
    monkeypatch.setenv("SCRABBLE_NATIVE", "1")


def _assert_parity(board, rack, lexicon):
    plays = generate_plays(board, rack, lexicon)
    summary = generate_plays_max_score(board, rack, lexicon)
    assert summary.count == len(plays)
    assert summary.max_score == (max(move.score for move in plays) if plays else 0)


def test_native_opening_fixture():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = Game.load(str(OPENING), lexicon)
    view = game.public_view()
    _assert_parity(view.board, view.rack, lexicon)


def test_native_after_one_greedy():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view()
    _assert_parity(view.board, view.rack, lexicon)


def test_native_empty_board():
    lexicon = load_wordlist(DEFAULT_LEX)
    board = Board()
    rack = tuple(Tile(ch) for ch in "AEINRST")
    _assert_parity(board, rack, lexicon)


def test_native_random_racks_property():
    lexicon = load_wordlist(DEFAULT_LEX)
    boards = [
        Game.load(str(OPENING), lexicon).public_view().board,
        build_after_one_greedy_opening(OPENING, lexicon).public_view().board,
        Board(),
    ]
    rng = random.Random(808)
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for _ in range(100):
        board = rng.choice(boards)
        rack_len = rng.randint(1, 7)
        tiles = []
        for _ in range(rack_len):
            if rng.random() < 0.05:
                tiles.append(Tile("?", is_blank=True))
            else:
                tiles.append(Tile(rng.choice(letters)))
        _assert_parity(board, tuple(tiles), lexicon)
