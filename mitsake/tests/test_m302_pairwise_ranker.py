from __future__ import annotations

import math

import pytest

from scripts.m302_pairwise_ranker import (
    _normalizer,
    _sigmoid_negative,
    _softplus,
    feature_map,
    load_rows,
)


def _row(*, score=0, teacher_action_in_pool=True):
    candidate = {
        "candidate_id": "a",
        "score": score,
        "static_equity": float(score),
        "leave_value": 0.0,
        "exposure_penalty": 0.0,
        "tiles_used": 1,
        "bingo": False,
        "main_word_length": 1,
        "row": 7,
        "column": 7,
        "direction": "H",
        "leave": ["A", "?"],
        "placements": [{"row": 7, "column": 7}],
        "teacher_chosen": teacher_action_in_pool,
    }
    return {
        "public_state": {
            "board": ["." * 15 for _ in range(15)],
            "own_rack": ["A", "E", "?"],
            "unseen_counts": {"A": 8, "E": 10, "S": 4},
            "scores": [0, 0],
            "player": 0,
            "bag_count": 50,
            "opponent_rack_size": 7,
        },
        "candidates": [candidate],
        "teacher_action_in_pool": teacher_action_in_pool,
    }


def test_feature_map_is_deterministic_and_uses_public_candidate_fields():
    row = _row(score=20)
    candidate = row["candidates"][0]
    first = feature_map(row, candidate)
    second = feature_map(row, candidate)
    assert first == second
    assert first["move_score"] == pytest.approx(0.2)
    assert first["move_leave_blanks"] == pytest.approx(0.5)
    assert first["ctx_bag_endgame"] == 0.0
    assert first["move_score*ctx_bag_fraction"] == pytest.approx(0.1)
    assert all(math.isfinite(value) for value in first.values())


def test_training_normalizer_excludes_out_of_pool_rows():
    eligible = _row(score=100)
    out_of_pool = _row(score=10000, teacher_action_in_pool=False)
    mean, scale = _normalizer([eligible, out_of_pool], ["move_score"])
    assert mean == pytest.approx([1.0])
    assert scale == pytest.approx([1.0])


def test_pairwise_logistic_helpers_are_stable_at_extreme_margins():
    assert _softplus(1000.0) == pytest.approx(1000.0)
    assert _softplus(-1000.0) == pytest.approx(0.0)
    assert _sigmoid_negative(1000.0) == pytest.approx(0.0)
    assert _sigmoid_negative(-1000.0) == pytest.approx(1.0)


def test_test_named_inputs_are_rejected_before_open(tmp_path):
    test_path = tmp_path / "replacement_test.jsonl"
    with pytest.raises(ValueError, match="test-named"):
        load_rows([test_path], "validation")
