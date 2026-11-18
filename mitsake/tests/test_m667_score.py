import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import m667_score
from scrabble_engine.bayesian_action_mixture import (
    softmax_action_log_likelihoods,
    uniform_log_weights,
)


def _fixture_game_rows():
    return [
        {
            "seed": 20296048,
            "turn_index": 2,
            "scores": (30.0, 10.0),
            "leaves": (0.0, 3.0),
            "chosen_index": 0,
            "bag_count_before": 42,
            "legal_count": 2,
        },
        {
            "seed": 20296048,
            "turn_index": 5,
            "scores": (10.0, 30.0),
            "leaves": (3.0, 0.0),
            "chosen_index": 1,
            "bag_count_before": 18,
            "legal_count": 2,
        },
    ]


def test_m667_score_game_uses_pre_action_weights_then_updates_and_resets():
    rows = _fixture_game_rows()
    result = m667_score.score_game(rows)

    first_models = softmax_action_log_likelihoods(
        rows[0]["scores"], rows[0]["leaves"], m667_score.GAMMAS, rows[0]["chosen_index"]
    )
    expected_first = math.log(sum(math.exp(value) for value in first_models) / len(first_models))
    assert result["action_rows"][0]["mixture_logp"] == pytest.approx(expected_first)
    assert result["action_rows"][0]["posterior_weights"] != pytest.approx(
        [math.exp(value) for value in uniform_log_weights(len(m667_score.GAMMAS))]
    )

    repeated = m667_score.score_game(rows)
    assert [row["mixture_logp"] for row in repeated["action_rows"]] == pytest.approx(
        [row["mixture_logp"] for row in result["action_rows"]]
    )
    second_models = softmax_action_log_likelihoods(
        rows[1]["scores"], rows[1]["leaves"], m667_score.GAMMAS, rows[1]["chosen_index"]
    )
    uniform_second = math.log(sum(math.exp(value) for value in second_models) / len(second_models))
    assert result["action_rows"][1]["mixture_logp"] != pytest.approx(uniform_second)
    assert all(row["posterior_entropy_nats"] >= 0 for row in result["action_rows"])


def test_m667_analysis_reports_frozen_secondary_diagnostics(tmp_path):
    games = {0: _fixture_game_rows()}
    integrity = {"games": 1}
    turns = tmp_path / "turns.jsonl"
    turns.write_text("fixture\n", encoding="utf-8")
    result = m667_score.analyze_stage("development", games, integrity, turns)

    assert result["eligible_action_bag_count_strata"]["40+"]["actions"] == 1
    assert result["eligible_action_bag_count_strata"]["10-19"]["actions"] == 1
    assert result["first_four_eligible_actions"]["actions"] == 2
