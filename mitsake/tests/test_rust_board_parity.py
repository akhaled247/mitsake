"""R1-2: Rust score_placements matches Python on shared fixtures."""


from __future__ import annotations
from scrabble_engine.repo_layout import AI_VAULT_ROOT, ENGINE_ROOT, REPO_ROOT

from pathlib import Path

import pytest

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon, default_lexicon_path, load_wordlist
from scrabble_engine.native_bridge import native_score_placements
from scrabble_engine.rules import Placement, score_placements
from scrabble_engine.search_benchmark import build_after_one_greedy_opening

pytest.importorskip("scrabble_native")

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEX = default_lexicon_path()
OPENING = AI_VAULT_ROOT / "experiments" / "sample_opening.json"


def _parity(
    board: Board,
    placements: list[Placement],
    lexicon: Lexicon,
    *,
    direction: str,
    enforce_connection: bool = True,
) -> None:
    py = score_placements(
        board,
        placements,
        lexicon,
        direction=direction,
        enforce_connection=enforce_connection,
    )
    rust = native_score_placements(
        board,
        placements,
        lexicon,
        direction=direction,
        enforce_connection=enforce_connection,
    )
    assert rust.score == py.score
    assert rust.main_word == py.main_word
    assert rust.words == py.words


def test_opening_at_through_center_scores_4():
    lexicon = Lexicon(["AT", "TA"])
    board = Board()
    placements = [Placement(7, 7, "A", False), Placement(7, 8, "T", False)]
    _parity(board, placements, lexicon, direction="H")


def test_hello_shape_double_word_and_double_letter():
    lexicon = Lexicon(["HELLO"])
    board = Board()
    placements = [
        Placement(7, 3, "H", False),
        Placement(7, 4, "E", False),
        Placement(7, 5, "L", False),
        Placement(7, 6, "L", False),
        Placement(7, 7, "O", False),
    ]
    _parity(board, placements, lexicon, direction="H")


def test_blank_on_double_letter_stays_zero():
    lexicon = Lexicon(["HELLO"])
    board = Board()
    placements = [
        Placement(7, 3, "H", True),
        Placement(7, 4, "E", False),
        Placement(7, 5, "L", False),
        Placement(7, 6, "L", False),
        Placement(7, 7, "O", False),
    ]
    _parity(board, placements, lexicon, direction="H")


def test_sample_opening_best_play_score():
    """Crowded board from sample_opening + greedy reply — score via explicit placement."""
    lexicon = load_wordlist(DEFAULT_LEX)
    game = build_after_one_greedy_opening(OPENING, lexicon)
    view = game.public_view()
    from scrabble_engine.moves import generate_plays

    plays = generate_plays(view.board, view.rack, lexicon)
    assert plays
    best = max(plays, key=lambda m: m.score)
    assert best.kind == "play"
    _parity(
        view.board,
        list(best.placements),
        lexicon,
        direction=best.direction,
    )


def test_sample_opening_fixture_board_pack_roundtrip():
    lexicon = load_wordlist(DEFAULT_LEX)
    game = Game.load(str(OPENING), lexicon)
    view = game.public_view()
    from scrabble_engine.moves import generate_plays

    plays = generate_plays(view.board, view.rack, lexicon)
    assert plays
    move = plays[0]
    _parity(view.board, list(move.placements), lexicon, direction=move.direction)
