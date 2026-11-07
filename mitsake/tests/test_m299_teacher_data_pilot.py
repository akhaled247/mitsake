from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from scrabble_engine.board import Board
from scrabble_engine.game import Game
from scrabble_engine.lexicon import Lexicon
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile
from scripts.m299_teacher_data_pilot import (
    build_decision_record,
    validate_decision_record,
)
from scripts.materialize_m299_labels import materialize_labels


def _view():
    game = Game.new(Lexicon(["AT", "TA"], name="enable1"), seed=1)
    view = game.public_view(0)
    view.board = Board()
    view.rack = (Tile("A"), Tile("T"))
    view.unseen = {"A": 8, "T": 6, "?": 2}
    view.opponent_rack_size = 2
    view.bag_count = 14
    return view


def test_decision_record_uses_only_public_state_and_selected_legal_candidate():
    view = _view()
    plays = generate_plays(view.board, view.rack, view.lexicon)
    chosen = plays[0]
    row = build_decision_record(
        view,
        chosen,
        seed=20265916,
        game_index=0,
        turn_index=0,
        decision_elapsed_ms=5910.0,
        search_stats=SimpleNamespace(
            depth2_cap_hit=True,
            depth2_trials_full=24,
            depth2_trials_fallback_depth1=0,
            decision_deadline_overrun_ms=0.0,
        ),
    )

    assert row["teacher_action_in_pool"] is True
    assert any(c["candidate_id"] == row["teacher_action_id"] for c in row["candidates"])
    assert row["public_state"]["own_rack"] == ["A", "T"]
    assert row["public_state"]["unseen_counts"] == {"?": 2, "A": 8, "T": 6}
    assert row["search_diagnostics"]["depth2_cap_hit"] is True


def test_decision_validator_rejects_hidden_rack_or_future_bag_fields():
    row = {
        "schema_version": 1,
        "teacher_action_id": "pass:",
        "teacher_action_in_pool": False,
        "candidates": [],
        "public_state": {"own_rack": [], "debug": {"future_bag": ["A", "E"]}},
    }
    with pytest.raises(ValueError, match="forbidden hidden-information"):
        validate_decision_record(row)


def test_decision_validator_rejects_duplicate_or_misaligned_candidates():
    row = {
        "schema_version": 1,
        "teacher_action_id": "play:A1",
        "teacher_action_in_pool": True,
        "candidates": [{"candidate_id": "play:A1"}, {"candidate_id": "play:A1"}],
        "public_state": {"own_rack": ["A"]},
    }
    with pytest.raises(ValueError, match="unique"):
        validate_decision_record(row)

    row["candidates"] = [{"candidate_id": "play:A1"}, {"candidate_id": "play:B2"}]
    row["teacher_action_in_pool"] = False
    with pytest.raises(ValueError, match="pool flag"):
        validate_decision_record(row)


def test_materializer_writes_pairwise_labels_and_excludes_pilot_from_splits(tmp_path):
    source = tmp_path / "raw.jsonl"
    output = tmp_path / "labeled.jsonl"
    manifest = tmp_path / "manifest.json"
    source.write_text(
        '{"schema_version":1,"teacher_action_id":"a","teacher_action_in_pool":true,'
        '"candidates":[{"candidate_id":"a"},{"candidate_id":"b"}],'
        '"public_state":{"own_rack":[]}}\n',
        encoding="utf-8",
    )

    result = materialize_labels(source, output, manifest)
    row = json.loads(output.read_text(encoding="utf-8"))
    assert [candidate["teacher_chosen"] for candidate in row["candidates"]] == [True, False]
    assert result["candidate_rows"] == 2
    assert result["positive_action_labels"] == 1
    assert result["training_split_eligible_after_combining_with_fresh_groups"] is True
    assert result["validation_or_test_eligible"] is False
