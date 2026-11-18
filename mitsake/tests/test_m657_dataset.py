from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from scripts.m657_analyze import analyze
from scripts.m657_dataset import (
    _build_split,
    _refuse_reuse_after_collection_attempt,
    _validate_autoplay_outputs,
    game_uid,
    seed_bytes,
)


def test_m657_seed_derivation_is_stable_and_domain_separated():
    assert seed_bytes(20271228) == hashlib.sha256(
        b"mitsake:M657:game-seed:20271228"
    ).digest()
    assert len(seed_bytes(20271228)) == 32
    assert seed_bytes(20271228) != seed_bytes(20271229)


def test_m657_collection_output_validation_rejects_false_success(tmp_path: Path):
    stdout = tmp_path / "macondo.stdout.log"
    stdout.write_text("got quit signal\n", encoding="utf-8")
    turn = tmp_path / "turns.csv"
    games = tmp_path / "games.csv"
    uid = game_uid(20271228)
    result = _validate_autoplay_outputs(turn, games, [uid], 1, stdout)
    assert result == {"status": "FAIL", "reason": "autoplay_not_acknowledged"}


def test_m657_retired_collection_workspace_cannot_be_reused(tmp_path: Path):
    (tmp_path / "collection_result.json").write_text(
        '{"status":"incomplete","seed_block_retired":true}\n', encoding="utf-8"
    )
    try:
        _refuse_reuse_after_collection_attempt(tmp_path)
    except ValueError as exc:
        assert "full seed block is retired" in str(exc)
    else:
        raise AssertionError("retired M657 collection workspace was reusable")


def test_m657_collection_output_validation_requires_exact_seeded_game_set(tmp_path: Path):
    stdout = tmp_path / "macondo.stdout.log"
    stdout.write_text("Starting 1 games, 1 threads\n", encoding="utf-8")
    turn = tmp_path / "turns.csv"
    games = tmp_path / "games.csv"
    uid = game_uid(20271228)
    turn.write_text("playerID,gameID,turn,rack,play\np1," + uid + ",1,ATBCDEF,H8 AT\n", encoding="utf-8")
    games.write_text("gameID\nwrong-seed\n", encoding="utf-8")
    result = _validate_autoplay_outputs(turn, games, [uid], 1, stdout)
    assert result == {"status": "FAIL", "reason": "seed_id_set_mismatch"}


def test_m657_replays_logged_opening_and_builds_actor_relative_targets(tmp_path: Path):
    split_dir = tmp_path / "training"
    split_dir.mkdir()
    (split_dir / "games-M657-training.txt").write_text(
        "gameID,HastyBot_score,HastyBot1_score,HastyBot_bingos,HastyBot1_bingos,"
        "HastyBot_turns,HastyBot1_turns,first\n"
        f"{game_uid(20271228)},4,0,0,0,1,0,p1\n",
        encoding="utf-8",
    )
    header = (
        "playerID,gameID,turn,rack,play,score,totalscore,tilesplayed,leave,"
        "equity,tilesremaining,oppscore\n"
    )
    row = f"p1,{game_uid(20271228)},1,ATBCDEF,H8 AT,4,4,2,BCDEF,4,86,0\n"
    (split_dir / "M657-training.txt").write_text(header + row, encoding="utf-8")

    result = _build_split("training", tmp_path)
    assert result["replay_score_and_legal_target_check"] == "PASS"
    assert result["games"] == 1
    assert result["decision_positions"] == 1
    data = np.load(tmp_path / "training.npz", allow_pickle=False)
    assert data["board_planes"].shape == (1, 225, 85)
    assert data["tile_tokens"].shape == (1, 27, 2)
    assert data["scalars"].shape == (1, 72)
    assert int(data["outcome"][0]) == 0  # actor won
    assert int(data["placement"][0, 0].sum()) == 2
    assert int(data["placement"][0, 1].sum()) == 0  # no following reply in fixture
    assert int(data["placement_mask"][0, 2]) == 1
    assert int(data["placement_mask"][0, 3]) == 0
    assert int(data["board_planes"][0, :, :27].sum()) == 0  # pre-move board
    assert int(data["seed_id"][0]) == 20271228


def test_m657_analysis_resamples_games_and_applies_both_frozen_gates(tmp_path: Path):
    games = [f"g{i:03}" for i in range(250)]
    arms = {"value_only": {}, "spatial": {}}
    for seed in ("65701", "65702", "65703"):
        arms["value_only"][seed] = {g: {"brier": 0.5, "log_loss": 1.0} for g in games}
        arms["spatial"][seed] = {g: {"brier": 0.497, "log_loss": 0.99} for g in games}
    evaluation = tmp_path / "eval.json"
    evaluation.write_text(json.dumps({
        "status": "TEST_SCORED_ONCE",
        "test_positions": 250,
        "per_arm_seed_game_metrics": arms,
    }), encoding="utf-8")
    result = analyze(evaluation, tmp_path / "analysis.json")
    assert np.isclose(result["primary"]["spatial_minus_control"], -0.003)
    np.testing.assert_allclose(result["primary"]["game_cluster_bootstrap_95_ci"], [-0.003, -0.003])
    assert result["primary"]["advancement_pass"] is True
