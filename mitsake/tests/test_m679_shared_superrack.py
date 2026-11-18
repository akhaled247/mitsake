from collections import Counter

import pytest

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import (
    native_list_plays,
    native_softmax_action_probabilities,
    native_softmax_action_probabilities_shared_superrack,
)
from scrabble_engine.tiles import Tile


def rack(tokens):
    return [Tile("?", True) if token == "?" else Tile(token) for token in tokens]


def assert_shared_matches_independent(board, racks, observed, lexicon):
    independent = native_softmax_action_probabilities(
        board, racks, observed, lexicon, 6.0
    )
    shared = native_softmax_action_probabilities_shared_superrack(
        board, racks, observed, lexicon, 6.0
    )
    assert len(shared) == len(independent) == len(racks)
    for (expected_p, expected_n), (actual_p, actual_n) in zip(independent, shared):
        assert actual_n == expected_n
        assert abs(actual_p - expected_p) <= 1e-12

    rack_counts = [Counter("?" if tile.is_blank else tile.letter for tile in candidate)
                   for candidate in racks]
    super_counts = Counter()
    for counts in rack_counts:
        for token, count in counts.items():
            super_counts[token] = max(super_counts[token], count)
    super_rack = [
        Tile("?", True) if token == "?" else Tile(token)
        for token, count in sorted(super_counts.items()) for _ in range(count)
    ]
    super_moves = native_list_plays(board, super_rack, lexicon)
    for candidate, counts in zip(racks, rack_counts):
        independent_keys = {
            tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))
            for move in native_list_plays(board, candidate, lexicon)
        }
        filtered_keys = set()
        for move in super_moves:
            if len(move.placements) > 7:
                continue
            used = Counter("?" if p.is_blank else p.letter for p in move.placements)
            if all(counts[token] >= amount for token, amount in used.items()):
                filtered_keys.add(
                    tuple(sorted((p.row, p.col, p.letter, p.is_blank)
                                 for p in move.placements))
                )
        assert filtered_keys == independent_keys


def test_shared_superrack_matches_full_support_with_blank_and_duplicates():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    racks = [
        rack("AERSTI?"),
        rack("AAERSTI"),
        rack("AERSTIN"),
        rack("AAERST?"),
    ]
    board = Board()
    blank_move = next(
        move for move in generate_plays(board, racks[0], lexicon)
        if any(placement.is_blank for placement in move.placements)
    )
    assert_shared_matches_independent(board, racks, blank_move, lexicon)
    with pytest.raises(ValueError, match="seven-tile"):
        native_softmax_action_probabilities_shared_superrack(
            board, [rack("AERSTI")], blank_move, lexicon, 6.0
        )


def test_shared_superrack_matches_after_board_hooks_and_crosswords():
    lexicon = get_cached_lexicon(str(default_lexicon_path()))
    racks = [
        rack("AERSTI?"),
        rack("AAERSTI"),
        rack("AERSTIN"),
        rack("AAERST?"),
    ]
    assert max(sum(Counter(r).values()) for r in racks) == 7
    rack_counts = [Counter("?" if tile.is_blank else tile.letter for tile in candidate)
                   for candidate in racks]
    coordinatewise_max = [max(counts[token] for counts in rack_counts)
                          for token in "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"]
    assert sum(coordinatewise_max) > 7
    board = Board()
    opening = generate_plays(board, racks[0], lexicon)[0]
    for placement in opening.placements:
        board.place(
            placement.row,
            placement.col,
            Tile(placement.letter, placement.is_blank),
        )
    candidates = generate_plays(board, racks[1], lexicon)
    observed = next(move for move in candidates if len(move.words) > 1)
    assert_shared_matches_independent(board, racks, observed, lexicon)
