from __future__ import annotations

import json

import pytest

from scrabble_engine.m743_calibration_data import prepare_dataset


def synthetic_inputs(tmp_path):
    seeds = list(range(20297080, 20297180))
    split = {"train_seeds": seeds[:60], "validation_seeds": seeds[60:80],
             "sealed_test_seeds": seeds[80:]}
    split_path = tmp_path / "split.json"
    split_path.write_text(json.dumps(split), encoding="utf-8")
    details = []
    turns = []
    for seed_index, seed in enumerate(seeds):
        for local_index in (0, 1):
            index = seed_index * 2 + local_index
            starts = local_index == 0
            search_score, opponent_score = ((100, 88) if local_index == 0 else (80, 83))
            details.append({"index": index, "seed": seed, "agent_a_starts": starts,
                            "spread_search": 12 if local_index == 0 else -3,
                            "score_a": search_score, "score_b": opponent_score,
                            "outcome_a": 1.0 if local_index == 0 else 0.0,
                            "end_reason": "passes",
                            "truncated": False})
            search_seat = local_index
            seat_scores_before = [22, 8] if search_seat == 0 else [8, 22]
            seat_scores_after = ([search_score, opponent_score] if search_seat == 0
                                 else [opponent_score, search_score])
            turns.append({
                "schema_version": 1, "experiment_id": "M743-WINPROB-CALIBRATION",
                "seed": seed, "game_index": index, "agent_id": "search",
                "search_seat": search_seat, "scores_before": seat_scores_before,
                "bag_count_before": 30, "rack_sizes_before": [7, 7],
                "turn_index": 0, "scores_after": seat_scores_before,
                "game_over": False, "end_reason": None,
            })
            turns.append({
                "schema_version": 1, "experiment_id": "M743-WINPROB-CALIBRATION",
                "seed": seed, "game_index": index, "agent_id": "macondo",
                "search_seat": search_seat, "scores_before": seat_scores_before,
                "bag_count_before": 30, "rack_sizes_before": [7, 7],
                "turn_index": 1, "scores_after": seat_scores_after,
                "game_over": True, "end_reason": "passes",
            })
    panel_path = tmp_path / "panel.json"
    panel_path.write_text(json.dumps({
        "experiment_id": "M743-WINPROB-CALIBRATION",
        "opponent_bot": "macondo-simming",
        "opponent_version": "v0.13.8+NWL23.kwg+cgp-bot",
        "lexicon": "nwl23", "candidates": 12, "trials": 8,
        "search_rollout_depth": 2, "search_rollout_depth_ms_cap": 1200.0,
        "search_candidate_pool": "equity_score_union", "search_depth2_objective": "spread",
        "search_depth2_transition": "legacy", "search_depth2_allocator": "uniform",
        "search_depth2_rack_sampling": "uniform", "search_opponent_rack_model": "uniform",
        "search_reply_eval": "max_score", "search_rollout_utility": "legacy",
        "search_exact_endgame_tile_threshold": 6,
        "search_reject_score_sacrifice_override": True,
        "games": 200, "scheduled_games": 200, "truncated_games": 0,
        "games_detail": details,
    }), encoding="utf-8")
    turns_path = tmp_path / "turns.jsonl"
    turns_path.write_text("".join(json.dumps(row) + "\n" for row in turns), encoding="utf-8")
    return panel_path, turns_path, split_path


def test_m743_dataset_extractor_creates_disjoint_public_feature_splits(tmp_path):
    panel, turns, split = synthetic_inputs(tmp_path)
    manifest = prepare_dataset(panel, turns, split, tmp_path / "dataset")
    assert manifest["seed_cluster_counts"] == {"train": 60, "validation": 20, "sealed_test": 20}
    assert manifest["game_cluster_counts_with_states"] == {"train": 120, "validation": 40,
                                                              "sealed_test": 40}
    train = [json.loads(line) for line in (tmp_path / "dataset" / "M743_train.jsonl")
             .read_text(encoding="utf-8").splitlines()]
    assert len(train) == 120
    assert train[0]["tiles_unseen"] == 37
    assert train[0]["margin"] == 14
    assert "rack" not in train[0]
    assert manifest["no_metrics_or_model_fit_computed"]


def test_m743_dataset_rejects_hidden_fields_and_refuses_overwrite(tmp_path):
    panel, turns, split = synthetic_inputs(tmp_path)
    rows = turns.read_text(encoding="utf-8").splitlines()
    first = json.loads(rows[0])
    first["acting_rack_before"] = "ABCDEF?"
    rows[0] = json.dumps(first)
    turns.write_text("\n".join(rows) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="hidden/private field"):
        prepare_dataset(panel, turns, split, tmp_path / "bad")

    clean_root = tmp_path / "clean"
    clean_root.mkdir()
    clean_panel, clean_turns, clean_split = synthetic_inputs(clean_root)
    output = clean_root / "dataset"
    prepare_dataset(clean_panel, clean_turns, clean_split, output)
    with pytest.raises(FileExistsError, match="refusing to overwrite"):
        prepare_dataset(clean_panel, clean_turns, clean_split, output)


def test_m743_dataset_reconciles_terminal_turn_scores_to_panel(tmp_path):
    panel, turns, split = synthetic_inputs(tmp_path)
    events = [json.loads(line) for line in turns.read_text(encoding="utf-8").splitlines()]
    events[1]["scores_after"] = [999, 888]
    turns.write_text("".join(json.dumps(row) + "\n" for row in events), encoding="utf-8")
    with pytest.raises(ValueError, match="terminal scores disagree"):
        prepare_dataset(panel, turns, split, tmp_path / "dataset")
