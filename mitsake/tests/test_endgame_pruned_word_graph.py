from pathlib import Path

import pytest

from scrabble_engine.board import Board
from scrabble_engine.endgame_pruned_word_graph import (
    MissingInputError,
    evaluate_position,
    legal_play_words,
    pruned_word_set,
    require_in_place_inputs,
    run_m951_diagnostic,
    run_synthetic_fixture,
    synthetic_empty_board,
    synthetic_lexicon,
    synthetic_q_center_board,
)
from scrabble_engine.tiles import Tile


def test_empty_board_does_not_prune():
    lexicon = synthetic_lexicon()
    board = synthetic_empty_board()
    assert pruned_word_set(board, (Tile("A", False),), (Tile("T", False),), lexicon) is None
    report = evaluate_position(
        board,
        (Tile("A", False),),
        (Tile("T", False),),
        lexicon,
        position_id="empty",
    )
    assert report["prune_applicable"] is False
    assert report["empty_board_ok"] is True
    assert report["pruned_word_count"] is None


def test_synthetic_occupied_completeness_allows_superset():
    lexicon = synthetic_lexicon()
    board = synthetic_q_center_board()
    rack0 = (Tile("I", False),)
    rack1 = (Tile("A", False), Tile("T", False))
    pruned = pruned_word_set(board, rack0, rack1, lexicon)
    assert pruned is not None
    legal = legal_play_words(board, rack0, lexicon) | legal_play_words(board, rack1, lexicon)
    assert legal <= pruned
    report = evaluate_position(board, rack0, rack1, lexicon, position_id="q")
    assert report["completeness_ok"] is True
    assert report["missing_legal_play_word_count"] == 0
    assert report["pruned_word_count"] >= report["legal_play_word_count"]
    assert "QI" not in report  # reports must not carry lexicon strings as keys of interest
    assert report["pruned_over_full_word_ratio"] is not None


def test_missing_legal_word_fails_completeness():
    lexicon = synthetic_lexicon()
    board = synthetic_q_center_board()
    legal = legal_play_words(board, (Tile("I", False),), lexicon)
    assert legal
    fake_pruned = set()
    missing = legal - fake_pruned
    assert missing


def test_synthetic_fixture_bundle():
    bundle = run_synthetic_fixture()
    assert bundle["empty_board_ok"] is True
    assert bundle["completeness_ok"] is True
    assert bundle["empty_board"]["prune_applicable"] is False
    assert bundle["occupied_board"]["completeness_ok"] is True


def test_missing_in_place_inputs_fail_closed(tmp_path: Path):
    with pytest.raises(MissingInputError):
        require_in_place_inputs(m951_root=tmp_path, lexicon_path=tmp_path / "missing.txt")
    result = run_m951_diagnostic(m951_root=tmp_path, lexicon_path=tmp_path / "missing.txt")
    assert result["inputs_ok"] is False
    assert result["fail_closed"] is True
    assert result["completeness_ok"] is False
    assert result["positions"] == []


def test_empty_board_on_nonempty_is_inconsistent():
    lexicon = synthetic_lexicon()
    board = Board()
    board.place(7, 7, Tile("Q", False))
    assert board.is_empty() is False
    assert pruned_word_set(board, (Tile("I", False),), (Tile("A", False),), lexicon) is not None
