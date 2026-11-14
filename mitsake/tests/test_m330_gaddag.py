"""M330 exactness tests for lexicon-derived GADDAG move generation."""

from __future__ import annotations

import pytest

from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_list_plays,
    native_list_plays_gaddag,
)
from scrabble_engine.tiles import Tile


def _action_map(moves):
    return {
        tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements)):
            (move.score, move.direction, move.words)
        for move in moves
    }


def test_generated_gaddag_matches_native_legal_moves_on_empty_and_hook_boards():
    native = pytest.importorskip("scrabble_native")
    lexicon = Lexicon(["AT", "ATE", "EAT", "TEA", "CAT", "CATS", "SAT", "TAS", "SEA"])
    _ensure_trie(lexicon)
    node_count = native.init_gaddag_from_words(sorted(lexicon.words))
    assert node_count > 2

    boards_and_racks = [
        (Board(), [Tile(c) for c in "CATSERA"]),
        (Board(), [Tile("A"), Tile("A"), Tile("E"), Tile("R"), Tile("T"), Tile("N"), Tile("?", True)]),
    ]
    hook = Board()
    hook.place(7, 7, Tile("A"))
    boards_and_racks.append((hook, [Tile(c) for c in "CTSEAR"] + [Tile("?", True)]))

    for board, rack in boards_and_racks:
        gaddag_moves = native_list_plays_gaddag(board, rack, lexicon)
        baseline = native_list_plays(board, rack, lexicon)
        assert _action_map(gaddag_moves) == _action_map(baseline)
