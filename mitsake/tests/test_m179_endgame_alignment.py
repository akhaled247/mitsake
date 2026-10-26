"""M-179: endgame eligibility + oracle parity slice."""

from __future__ import annotations

import pytest

from scrabble_engine.endgame import public_view_exact_eligible
from scrabble_engine.macondo_opponents import effective_cgp_bot_code
from tests.test_endgame_oracle import finished_game, oracle_choice
from scrabble_engine.endgame import solve_exact
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.native_bridge import native_solve_exact
from scrabble_engine.tiles import Tile

pytest.importorskip("scrabble_native")


def test_exact_eligible_implies_cgp_not_one_ply_eg():
    words = Lexicon(["AT", "TA", "CAT", "CATS", "SAT", "ACT", "AA"])
    game = finished_game(
        words,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("A"), Tile("Q")], [Tile("S")]],
        (10, 5),
        5,
    )
    view = game.public_view(0)
    if public_view_exact_eligible(view):
        code = effective_cgp_bot_code(
            "SIMMING_BOT",
            tiles_in_bag=view.bag_count,
            on_turn_rack_size=len(view.rack),
            opponent_rack_size=view.opponent_rack_size,
        )
        assert code != "SIMMING_BOT_NO_EG"


def test_hook_oracle_rust_python_agree():
    from tests.test_endgame_oracle import HOOK_WORDS

    game = finished_game(
        HOOK_WORDS,
        [(7, 6, "C"), (7, 7, "A"), (7, 8, "T")],
        [[Tile("S")], [Tile("E"), Tile("E"), Tile("E"), Tile("E"), Tile("E")]],
        (10, 5),
        0,
    )
    py = solve_exact(game)
    rust = native_solve_exact(game)
    value, word = oracle_choice(game)
    assert py.score_diff == rust.score_diff == value
    assert word == "CATS"
