"""EX-018: best-play generation matches Python ``(score, tie_key)``."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

import os
import random
from pathlib import Path

import pytest

from scrabble_engine.board import Board
from scrabble_engine.evaluate import tie_key
from scrabble_engine.game import ENDGAME_DOUBLE, Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, get_cached_lexicon, load_wordlist
from scrabble_engine.moves import Move, generate_plays, generate_plays_best
from scrabble_engine.rules import Placement
from scrabble_engine.search_benchmark import build_after_one_greedy_opening
from scrabble_engine.tiles import Tile, make_bag

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEX = default_lexicon_path()
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def _python_best(board, rack, lexicon) -> Move | None:
    plays = generate_plays(board, rack, lexicon)
    if not plays:
        return None
    return max(plays, key=lambda move: (move.score, tie_key(move)))


def _assert_parity(board, rack, lexicon) -> None:
    expected = _python_best(board, rack, lexicon)
    result = generate_plays_best(board, rack, lexicon)
    plays = generate_plays(board, rack, lexicon)
    assert result.count == len(plays)
    if expected is None:
        assert result.best is None
        return
    assert result.best is not None
    assert result.best.score == expected.score
    assert tie_key(result.best) == tie_key(expected)


def test_opening_fixture():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = Game.load(str(OPENING), lexicon)
    view = game.public_view()
    _assert_parity(view.board, view.rack, lexicon)


def test_after_one_greedy_fixture():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view()
    _assert_parity(view.board, view.rack, lexicon)


def test_empty_bag_eight_rack_tiles_fixture():
    lexicon = get_cached_lexicon(str(DEFAULT_LEX))
    pool = make_bag()

    def take(letter: str) -> Tile:
        for index, tile in enumerate(pool):
            if not tile.is_blank and tile.letter == letter:
                return pool.pop(index)
        raise AssertionError(letter)

    reserved = {(7, 6), (7, 8), (7, 9), (6, 8), (8, 8)}
    game = Game(lexicon, seed=0, endgame_mode=ENDGAME_DOUBLE)
    game.board = Board()
    game.board.place(7, 7, take("A"))
    game.racks[0] = [take("T")]
    game.racks[1] = [take("Q")]
    row = col = 0
    while pool:
        if (row, col) not in reserved and game.board.grid[row][col] is None:
            tile = pool.pop()
            if tile.is_blank:
                tile = Tile("E", True)
            game.board.place(row, col, tile)
        else:
            col += 1
            if col == 15:
                col = 0
                row += 1
    game.bag = []
    moved = 0
    for row_cells in game.board.grid:
        for index, cell in enumerate(row_cells):
            if moved == 6:
                break
            if cell is None or cell.is_blank:
                continue
            if cell.letter == "A" and not cell.is_blank:
                continue
            row_cells[index] = None
            game.racks[0].append(cell)
            moved += 1
        if moved == 6:
            break
    game.board.sync_placed_count()
    view = game.public_view(0)
    _assert_parity(view.board, view.rack, lexicon)


def test_no_legal_play_returns_none():
    # Tiny list: NWL23 full lexicon would allow hooks like ZA off AB.
    lexicon = Lexicon(["AB", "BA"], name="fixture")
    board = Board()
    board.place(7, 7, Tile("A", False))
    board.place(7, 8, Tile("B", False))
    rack = [Tile("Z", False)]
    result = generate_plays_best(board, rack, lexicon)
    assert result.best is None
    assert result.count == 0


def test_tie_break_lexicographic_on_main_word():
    low = Move(kind="play", score=10, main_word="CAT", direction="H", row=7, col=7)
    high = Move(kind="play", score=10, main_word="DOG", direction="H", row=7, col=7)
    assert tie_key(high) > tie_key(low)
    chosen = max([low, high], key=lambda move: (move.score, tie_key(move)))
    assert chosen.main_word == "DOG"


def test_blank_rack_parity_sample():
    lexicon = load_wordlist(DEFAULT_LEX)
    board = Board()
    rack = tuple(
        Tile("?", True) if ch == "?" else Tile(ch, False) for ch in "AEIN?"
    )
    _assert_parity(board, rack, lexicon)


@pytest.fixture(autouse=True)
def _clear_native_env(monkeypatch):
    monkeypatch.delenv("SCRABBLE_NATIVE", raising=False)


class TestNativeBestPlay:
    @pytest.fixture(autouse=True)
    def enable_native(self, monkeypatch):
        pytest.importorskip("scrabble_native")
        monkeypatch.setenv("SCRABBLE_NATIVE", "1")

    def test_native_three_fixtures(self):
        lexicon = load_wordlist(DEFAULT_LEX)
        game = Game.load(str(OPENING), lexicon)
        view = game.public_view()
        _assert_parity(view.board, view.rack, lexicon)
        crowded = build_after_one_greedy_opening(OPENING, lexicon)
        view2 = crowded.public_view()
        _assert_parity(view2.board, view2.rack, lexicon)

    def test_native_random_racks(self):
        lexicon = load_wordlist(DEFAULT_LEX)
        boards = [
            Game.load(str(OPENING), lexicon).public_view().board,
            build_after_one_greedy_opening(OPENING, lexicon).public_view().board,
            Board(),
        ]
        rng = random.Random(818)
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        for _ in range(50):
            board = rng.choice(boards)
            rack_len = rng.randint(1, 7)
            tiles = []
            for _ in range(rack_len):
                if rng.random() < 0.08:
                    tiles.append(Tile("?", is_blank=True))
                else:
                    tiles.append(Tile(rng.choice(letters)))
            _assert_parity(board, tuple(tiles), lexicon)
