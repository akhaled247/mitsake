from __future__ import annotations

import pytest

from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.native_bridge import native_list_plays, native_max_play_score_batch
from scrabble_engine.tiles import Tile

pytest.importorskip("scrabble_native")


def _rack(tokens):
    return [Tile("?", True) if token == "?" else Tile(token) for token in tokens]


def test_m710_max_reply_batch_matches_full_legal_list_with_duplicates_and_blank():
    lexicon = Lexicon(["AT", "TA", "AS", "SA", "ATE", "EAT", "TEA", "SAT"])
    board = Board()
    racks = [_rack(tokens) for tokens in ("AATSS??", "TAEERST", "ZZZZZZZ")]
    batch = native_max_play_score_batch(board, racks, lexicon)
    for rack, result in zip(racks, batch):
        plays = native_list_plays(board, rack, lexicon)
        assert result.count == len(plays)
        assert result.max_score == max((move.score for move in plays), default=0)


def test_m710_batch_is_order_independent_and_preserves_rack_identity():
    lexicon = Lexicon(["AT", "TA", "CAT", "ACT", "CATS", "SCAT"])
    board = Board()
    board.place(7, 7, Tile("A"))
    racks = [_rack(tokens) for tokens in ("CT", "ST?", "AERST?Q")]
    forward = native_max_play_score_batch(board, racks, lexicon)
    reverse = native_max_play_score_batch(board, list(reversed(racks)), lexicon)
    assert forward == list(reversed(reverse))
    for rack, result in zip(racks, forward):
        plays = native_list_plays(board, rack, lexicon)
        assert result.count == len(plays)
        assert result.max_score == max((move.score for move in plays), default=0)
