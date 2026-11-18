from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
import pytest

from scripts import m664_outcome_data
from scripts.m664_outcome_data import (
    _actor_id,
    _expected_uid,
    _split_spec,
    baseline_features,
    outcome_class,
)
from scrabble_engine.board import Board
from scrabble_engine.lexicon import get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line


def test_actor_relative_outcome_classes_cover_win_loss_draw():
    assert outcome_class(0, (101, 100)) == 0
    assert outcome_class(1, (101, 100)) == 1
    assert outcome_class(0, (100, 101)) == 1
    assert outcome_class(1, (100, 101)) == 0
    assert outcome_class(0, (100, 100)) == 2
    assert outcome_class(1, (100, 100)) == 2


@pytest.mark.parametrize("actor,scores", [(-1, (1, 0)), (2, (1, 0)), (0, (0,)), (0, (0, 0, 0))])
def test_invalid_actor_or_score_shape_fails_closed(actor, scores):
    with pytest.raises(ValueError):
        outcome_class(actor, scores)


def test_training_uid_uses_original_m658_domain_and_eval_splits_are_fresh():
    start, count, domain = _split_spec("training")
    assert (start, count) == (20283228, 10_000)
    assert domain == "mitsake:M658:game-seed"
    assert _expected_uid(start, domain) != _expected_uid(start, "M664:game-seed")
    vstart, vcount, vdomain = _split_spec("validation")
    tstart, tcount, tdomain = _split_spec("test")
    assert (vstart, vcount, tstart, tcount) == (20294728, 300, 20294428, 300)
    assert vdomain == tdomain == "M664:game-seed"
    assert _expected_uid(vstart, vdomain) != _expected_uid(tstart, tdomain)


def test_baseline_uses_only_registered_scaled_fields():
    scalars = np.arange(72, dtype=np.float32)
    np.testing.assert_array_equal(baseline_features(scalars), np.array([56, 58, 62, 63], dtype=np.float32))
    with pytest.raises(ValueError):
        baseline_features(np.full(72, np.nan, dtype=np.float32))


@pytest.mark.parametrize("nickname,expected", [("p1", 0), ("Player1", 0), ("p2", 1), ("Player2", 1)])
def test_actor_nickname_mapping(nickname, expected):
    assert _actor_id(nickname) == expected


def test_unknown_actor_nickname_is_rejected():
    with pytest.raises(ValueError):
        _actor_id("HastyBot")


@pytest.mark.parametrize("notation,expected", [("(exch IIOOOU)", tuple("IIOOOU")), ("(exch ?AB)", tuple("?AB")), ("(Pass)", ())])
def test_macondo_parenthesized_nonplacement_actions_parse(notation, expected):
    move = parse_macondo_play_line(Board(), notation, get_cached_lexicon(str(m664_outcome_data.LEXICON_PATH)))
    if expected:
        assert move.kind == "exchange"
        assert move.exchange == expected
    else:
        assert move.kind == "pass"


@pytest.mark.parametrize(
    "fixture,summary_scores,expected",
    [("p1_win", (4, 0), 0), ("p2_win", (0, 4), 0), ("p1_loss", (0, 4), 1)],
)
def test_one_game_replay_builds_legal_actor_relative_label(tmp_path: Path, monkeypatch, fixture, summary_scores, expected):
    seed = 20294128
    game_id = _expected_uid(seed, "M664:game-seed")
    turn_path = tmp_path / "turns.csv"
    game_path = tmp_path / "games.csv"
    with turn_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["playerID", "gameID", "turn", "rack", "play", "score", "totalscore", "tilesremaining", "oppscore"])
        if fixture == "p1_loss":
            writer.writerow(["p1", game_id, 1, "ABCDEFG", "PASS", 0, 0, 86, 0])
            writer.writerow(["p2", game_id, 2, "ATBCDEF", "8H AT 4", 4, 4, 86, 0])
        else:
            actor = "p1" if fixture == "p1_win" else "p2"
            opponent = "p2" if actor == "p1" else "p1"
            writer.writerow([actor, game_id, 1, "ATBCDEF", "8H AT 4", 4, 4, 86, 0])
            writer.writerow([opponent, game_id, 2, "ABCDEFG", "PASS", 0, 0, 84, 4])
    with game_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["gameID", "HastyBot_score", "HastyBot1_score", "HastyBot_bingos", "HastyBot1_bingos", "HastyBot_turns", "HastyBot1_turns", "first"])
        writer.writerow([game_id, *summary_scores, 0, 0, 1, 1, "HastyBot"])
    monkeypatch.setattr(m664_outcome_data, "_split_spec", lambda split: (seed, 1, "M664:game-seed"))
    source_freeze = tmp_path / "source_freeze.json"
    source_freeze.write_text(json.dumps({"status": "FROZEN_BEFORE_COLLECTION_AND_LABEL_ACCESS", "source_files": []}))
    input_freeze = tmp_path / "input_freeze.json"
    input_freeze.write_text(json.dumps({
        "status": "FROZEN_BEFORE_TRAINING_LABEL_ACCESS",
        "data_files": [
            {"path": str(turn_path), "sha256": m664_outcome_data.sha256(turn_path)},
            {"path": str(game_path), "sha256": m664_outcome_data.sha256(game_path)},
        ],
    }))
    output_path = tmp_path / "training.npz"
    result = m664_outcome_data.build_dataset(
        turn_path, game_path, "training", output_path, source_freeze, input_freeze,
    )
    assert result["status"] == "PASS"
    with np.load(output_path, allow_pickle=False) as data:
        assert data["outcome"].tolist() == [expected]
        assert data["board_planes"].shape == (1, 225, 85)
        assert data["square_indices"].shape == (1, 7)


def test_validation_builder_keeps_all_decisions_and_maps_each_actor(tmp_path: Path, monkeypatch):
    seed = 20294128
    game_id = _expected_uid(seed, "M664:game-seed")
    turn_path, game_path = tmp_path / "validation.csv", tmp_path / "games.csv"
    with turn_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["playerID", "gameID", "turn", "rack", "play", "score", "totalscore", "tilesremaining", "oppscore"])
        writer.writerow(["p1", game_id, 1, "ABCDEFG", "PASS", 0, 0, 86, 0])
        writer.writerow(["p2", game_id, 2, "ATBCDEF", "8H AT 4", 4, 4, 86, 0])
    with game_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["gameID", "HastyBot_score", "HastyBot1_score", "HastyBot_bingos", "HastyBot1_bingos", "HastyBot_turns", "HastyBot1_turns", "first"])
        writer.writerow([game_id, 0, 4, 0, 0, 1, 1, "HastyBot"])
    monkeypatch.setattr(m664_outcome_data, "_split_spec", lambda split: (seed, 1, "M664:game-seed"))
    source_freeze = tmp_path / "source_freeze.json"
    source_freeze.write_text(json.dumps({"status": "FROZEN_BEFORE_COLLECTION_AND_LABEL_ACCESS", "source_files": []}))
    input_freeze = tmp_path / "input_freeze.json"
    input_freeze.write_text(json.dumps({
        "status": "FROZEN_BEFORE_TRAINING_LABEL_ACCESS",
        "data_files": [
            {"path": str(turn_path), "sha256": m664_outcome_data.sha256(turn_path)},
            {"path": str(game_path), "sha256": m664_outcome_data.sha256(game_path)},
        ],
    }))
    output = tmp_path / "validation.npz"
    result = m664_outcome_data.build_dataset(
        turn_path, game_path, "validation", output, source_freeze, input_freeze,
    )
    assert result["examples"] == 2
    with np.load(output, allow_pickle=False) as data:
        assert data["outcome"].tolist() == [1, 0]
        assert data["game_id"].tolist() == [game_id.encode(), game_id.encode()]
