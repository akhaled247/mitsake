"""R1-22: Rust solve_exact matches Python on oracle witness positions."""

from __future__ import annotations

import pytest

from scrabble_engine.endgame import solve_exact
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.native_bridge import native_solve_exact
from tests.test_endgame_oracle import (
    HOOK_WORDS,
    WIDE_WORDS,
    finished_game,
    finished_game,
    oracle_choice,
)
from scrabble_engine.tiles import Tile

pytest.importorskip("scrabble_native")


def _label(move) -> str:
    if move is None or move.kind != "play":
        return move.kind if move is not None else ""
    return move.main_word


def test_hook_and_pass_match_python():
    hook = finished_game(
        HOOK_WORDS,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("S")], [Tile("E"), Tile("E"), Tile("E"), Tile("E"), Tile("E")]],
        (10, 5),
        0,
    )
    py = solve_exact(hook)
    rust = native_solve_exact(hook)
    value, word = oracle_choice(hook)
    assert py.score_diff == rust.score_diff == value
    assert _label(py.move) == _label(rust.move) == word == "CATS"

    passing = finished_game(
        Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT", "AA"]),
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("A"), Tile("Q")], [Tile("S")]],
        (10, 5),
        5,
    )
    py = solve_exact(passing)
    rust = native_solve_exact(passing)
    value, word = oracle_choice(passing)
    assert py.score_diff == rust.score_diff == value == -5
    assert py.move.kind == rust.move.kind == "pass"
    assert word == "pass"


def test_loose_cutoff_line_matches_python():
    game = finished_game(
        WIDE_WORDS,
        [(7, 7, "A")],
        [[Tile("I"), Tile("B")], [Tile("O"), Tile("C")]],
        (20, 5),
        0,
    )
    py = solve_exact(game)
    rust = native_solve_exact(game)
    value, word = oracle_choice(game)
    assert word == "BI"
    assert py.score_diff == rust.score_diff == value
    assert _label(py.move) == _label(rust.move) == "BI"


def test_root_player_override_matches_python():
    words = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT", "AA"])
    game = finished_game(
        words,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("A"), Tile("Q")], [Tile("S")]],
        (10, 5),
        5,
    )
    py = solve_exact(game, root_player=1)
    rust = native_solve_exact(game, root_player=1)
    value, word = oracle_choice(game, root_player=1)
    assert py.score_diff == rust.score_diff == value
    assert _label(py.move) == _label(rust.move) == word


def test_expanded_rack_threshold_matches_python():
    from scrabble_engine.endgame import bag_empty_exact_eligible

    game = finished_game(
        Lexicon([]), [], [[Tile("E")] * 4, [Tile("R")] * 4], (12, 9), 0
    )

    assert not bag_empty_exact_eligible(game)
    assert bag_empty_exact_eligible(game, 10)
    py = solve_exact(game, tile_threshold=10)
    rust = native_solve_exact(game, max_rack_tiles=10)
    assert py.score_diff == rust.score_diff
    assert _label(py.move) == _label(rust.move)
