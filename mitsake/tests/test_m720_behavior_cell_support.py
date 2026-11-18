import pytest

from scrabble_engine.m720_behavior_cell_support import (
    behavior_cell,
    equity_top_support,
    select_behavior_cell_support,
)
from scrabble_engine.moves import Move
from scrabble_engine.rules import Placement


def _moves_and_features():
    moves = [Move("play", (Placement(i, 0, chr(65 + i)),), score=100 - i)
             for i in range(20)]
    features = []
    for i in range(20):
        row = [0.0] * 33
        row[0] = float(100 - i)
        row[10] = -1.0 if i < 4 else 5.0
        row[32] = 0.0 if i < 4 else i - 3
        features.append(row)
    for i, (exposure_bin, leave_bin) in enumerate(
        ((0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)), start=4
    ):
        features[i][32] = exposure_bin
        features[i][10] = (-1.0 if leave_bin == 0 else 2.0 if leave_bin == 1 else 6.0)
    return moves, features


@pytest.mark.parametrize(
    "exposed,leave,expected",
    [(0, -0.01, (0, 0)), (1, 0, (1, 1)), (2, 4.99, (2, 1)),
     (9, 5, (2, 2))],
)
def test_m720_descriptor_bins_have_frozen_boundaries(exposed, leave, expected):
    row = [0.0] * 33
    row[10], row[32] = leave, exposed
    assert behavior_cell(row) == expected


def test_treatment_keeps_four_anchors_then_adds_distinct_cell_elites():
    moves, features = _moves_and_features()
    support = select_behavior_cell_support(moves, features)
    assert support[:4] == tuple(moves[:4])
    assert len(support) == 12
    assert len({move.placement_key() for move in support}) == 12
    cells = [behavior_cell(features[moves.index(move)]) for move in support[4:]]
    assert len(set(cells)) == 8


def test_sparse_behavior_map_fills_remaining_slots_in_frozen_order():
    moves, features = _moves_and_features()
    for row in features:
        row[10], row[32] = 1.0, 0.0
    support = select_behavior_cell_support(moves, features)
    assert support == tuple(moves[:12])
    assert equity_top_support(moves) == tuple(moves[:12])


def test_support_rejects_duplicate_moves_and_noninteger_exposure():
    moves, features = _moves_and_features()
    with pytest.raises(ValueError, match="duplicate"):
        select_behavior_cell_support([*moves[:11], moves[0]], features[:12])
    features[0][32] = 0.5
    with pytest.raises(ValueError, match="integer"):
        select_behavior_cell_support(moves, features)
