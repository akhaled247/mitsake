from __future__ import annotations

import itertools
import math
from collections import Counter

import pytest

from scrabble_engine.game import Game
from scrabble_engine.board import Board
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.m709_one_reply import (
    analyze_public_view_one_reply,
    rack_world_probabilities,
    rank_one_reply_actions,
)
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile


def _physical_index_oracle(unseen, rack_size):
    tiles = [tile for tile, count in sorted(unseen.items()) for _ in range(count)]
    counts = {}
    for indices in itertools.combinations(range(len(tiles)), rack_size):
        rack = tuple(sorted(tiles[index] for index in indices))
        counts[rack] = counts.get(rack, 0) + 1
    denominator = math.comb(len(tiles), rack_size)
    return {rack: count / denominator for rack, count in counts.items()}


def test_m709_multiset_rack_probability_matches_physical_index_oracle():
    unseen = {"A": 3, "B": 2, "?": 1, "Z": 1}
    actual = dict(rack_world_probabilities(unseen, 3))
    expected = _physical_index_oracle(unseen, 3)
    assert actual == pytest.approx(expected, abs=1e-15)
    assert math.fsum(actual.values()) == pytest.approx(1.0, abs=1e-12)


def test_m709_selects_one_common_action_by_expected_best_reply():
    worlds = ((('A',), 0.5), (('B',), 0.5))
    scores = {"open": 30.0, "closed": 20.0}
    replies = {
        ("open", "A"): (60.0, 10.0),
        ("open", "B"): (0.0,),
        ("closed", "A"): (15.0,),
        ("closed", "B"): (15.0,),
    }
    values = rank_one_reply_actions(
        ("open", "closed"), worlds,
        current_spread=5.0,
        root_score=scores.__getitem__,
        reply_scores=lambda action, rack: replies[(action, rack[0])],
    )
    assert values[0].action == "closed"
    assert values[0].expected_reply_score == pytest.approx(15.0)
    assert values[0].expected_spread == pytest.approx(10.0)
    assert values[1].expected_spread == pytest.approx(5.0)


def test_m709_no_reply_is_zero_and_ties_are_deterministic():
    worlds = (((), 1.0),)
    values = rank_one_reply_actions(
        ("z", "a"), worlds,
        current_spread=0.0,
        root_score=lambda _: 12.0,
        reply_scores=lambda _action, _rack: (),
        tie_key=lambda action: action,
    )
    assert [value.action for value in values] == ["a", "z"]
    assert all(value.expected_spread == 12.0 for value in values)


def test_m709_rejects_invalid_distribution_and_nonfinite_reply():
    with pytest.raises(ValueError, match="sum to one"):
        rank_one_reply_actions(
            ("x",), ((('A',), 0.4),), current_spread=0.0,
            root_score=lambda _: 1.0, reply_scores=lambda *_: (),
        )
    with pytest.raises(ValueError, match="finite"):
        rank_one_reply_actions(
            ("x",), ((('A',), 1.0),), current_spread=0.0,
            root_score=lambda _: 1.0, reply_scores=lambda *_: (math.inf,),
        )


def test_m709_public_view_adapter_matches_physical_index_reply_oracle():
    from scrabble_engine.native_bridge import native_list_plays

    lexicon = Lexicon(["AT", "TA", "AS", "SA", "ATE", "EAT", "TEA"])
    game = Game.new(lexicon, seed=709001)
    view = game.public_view(0)
    view.board = Board()
    view.rack = (Tile("A"), Tile("T"), Tile("S"))
    view.unseen = Counter({"A": 1, "E": 1, "S": 1})
    view.opponent_rack_size = 1
    view.bag_count = 2
    actual = analyze_public_view_one_reply(view)
    assert actual.hidden_world_count == 3
    assert actual.legal_root_count >= 2

    def placement_keys(moves):
        return {
            tuple(sorted((p.row, p.col, p.letter, p.is_blank) for p in move.placements))
            for move in moves
        }

    native_roots = native_list_plays(view.board, list(view.rack), view.lexicon)
    python_roots = generate_plays(view.board, list(view.rack), view.lexicon)
    assert placement_keys(native_roots) == placement_keys(python_roots)

    physical_worlds = _physical_index_oracle(view.unseen, 1)
    expected = {}
    for action_value in actual.ranking:
        action = action_value.action
        weighted_reply = 0.0
        for rack, probability in physical_worlds.items():
            board = view.board.copy()
            for placement in action.placements:
                board.place(
                    placement.row,
                    placement.col,
                    Tile(placement.letter, placement.is_blank),
                )
            reply_moves = native_list_plays(
                board,
                [Tile("?", True) if token == "?" else Tile(token) for token in rack],
                view.lexicon,
            )
            if action is actual.ranking[0].action:
                python_replies = generate_plays(
                    board,
                    [Tile("?", True) if token == "?" else Tile(token) for token in rack],
                    view.lexicon,
                )
                assert placement_keys(reply_moves) == placement_keys(python_replies)
            weighted_reply += probability * max(
                (move.score for move in reply_moves), default=0
            )
        expected[action] = (
            view.scores[view.player] - view.scores[1 - view.player]
            + action.score - weighted_reply
        )
        assert action_value.expected_spread == pytest.approx(expected[action], abs=1e-12)
    assert actual.ranking[0].expected_spread == pytest.approx(
        max(expected.values()), abs=1e-12
    )
