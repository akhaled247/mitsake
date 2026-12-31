"""M0 exact-endgame edge cases (whitepaper Sec. 4.3 / M0 gate).

Named coverage added for the M0 audit: six-zero settlement with a blank
on a rack, five-zero non-trigger, and playout rack-penalty settlement
with a blank in the opponent rack (wespa_double vs transfer modes).
Pass-only positions, interrupted-vs-exact propagation, and exact-ordering
tie-breaks are covered by the existing Python suites
tests/test_endgame.py, tests/test_fast_endgame_anytime.py, and
tests/test_search_boundaries.py (see M0 report Sec. 1); the corresponding
Rust unit tests (bag_empty_id_exact.rs / endgame.rs; fast_endgame.rs has
none) could not be executed on this host via cargo test -- see the M0
report for the exact blockers.
"""
from __future__ import annotations

import pytest

from scrabble_engine.game import ENDGAME_TRANSFER, Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import Move, placements_from_word
from scrabble_engine.tiles import Tile
from tests.physical_fixtures import ending_position

WORDS = Lexicon(["AT", "TA", "CAT", "HAT", "ACT", "AA", "HI"])


def _take(game, letter, blank=False):
    original = game.racks[0] + game.racks[1] + game.bag
    for index, tile in enumerate(original):
        if tile.is_blank == blank and tile.letter == letter:
            return original.pop(index), original
    raise AssertionError(f"tile {letter} blank={blank} not found")


def test_six_zero_settlement_with_blank_on_rack():
    game = Game.new(WORDS, seed=1)
    z_tile, rest = _take(game, "Z")
    blank_tile, rest = _take(game, "?", blank=True)
    # _take rebuilt `rest` from the mutated game racks; rebuild pool properly:
    pool = game.racks[0] + game.racks[1] + game.bag
    for t in (z_tile, blank_tile):
        if t in pool:
            pool.remove(t)
    a_tile = next(t for t in pool if not t.is_blank and t.letter == "A")
    pool.remove(a_tile)
    q_tile = next(t for t in pool if not t.is_blank and t.letter == "Q")
    pool.remove(q_tile)
    game.racks = [[z_tile, blank_tile], [a_tile, q_tile]]
    game.bag = pool
    game.scores = [10, 20]
    game.consecutive_zeros = 5
    game.assert_tile_invariant()
    assert blank_tile.value == 0
    game.apply(Move(kind="pass"))
    assert game.over
    assert game.end_reason == "six_zeros"
    assert game.scores == [10 - (z_tile.value + blank_tile.value),
                           20 - (a_tile.value + q_tile.value)]


def test_five_zero_turns_do_not_end_game():
    game = Game.new(WORDS, seed=1)
    for _ in range(5):
        game.apply(Move(kind="pass"))
    assert not game.over
    assert game.consecutive_zeros == 5


def _ending_with_blank_rack(mode):
    # ending_position construction, but opponent rack preselected as
    # [blank, Z] from the pool so the 100-tile invariant holds exactly.
    from scrabble_engine.tiles import make_bag
    from tests.physical_fixtures import reduce_bag

    game = Game(WORDS, seed=0, endgame_mode=mode)
    pool = make_bag()
    for tile in (Tile("A"), Tile("T")):
        pool.remove(tile)
    blank = next(t for t in pool if t.is_blank)
    pool.remove(blank)
    # mirror ending_position: the board C below is a second blank tile,
    # so discard the remaining pool blank to keep the 2-blank invariant
    pool.remove(next(t for t in pool if t.is_blank))
    zed = next(t for t in pool if not t.is_blank and t.letter == "Z")
    pool.remove(zed)
    game.board.place(7, 6, Tile("C", True))
    game.racks = [[Tile("A"), Tile("T")], [blank, zed]]
    game.bag = pool
    reduce_bag(game, 0)
    return game


def test_playout_rack_penalty_with_blank_in_opponent_rack():
    for mode, expect_transfer in (("wespa_double", False), (ENDGAME_TRANSFER, True)):
        game = _ending_with_blank_rack(mode)
        game.assert_tile_invariant()
        opponent_value = 10  # Z only; blank is worth 0
        _direction, placements = placements_from_word(game.board, "8H", "AT")
        game.apply(Move(kind="play", placements=tuple(placements), direction=_direction))
        assert game.over
        assert game.end_reason == "playout"
        if expect_transfer:
            assert game.scores[0] == 4 + opponent_value
            assert game.scores[1] == -opponent_value
        else:
            assert game.scores[0] == 4 + 2 * opponent_value
            assert game.scores[1] == 0
