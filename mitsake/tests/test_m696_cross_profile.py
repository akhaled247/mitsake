from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import m696_score


def test_turn_normalization_changes_only_the_expected_opponent_id(tmp_path):
    source = tmp_path / "raw.jsonl"
    destination = tmp_path / "normalized.jsonl"
    rows = [
        {"agent_id": "macondo-hasty", "turn_index": 0, "acting_rack_before": "ABCDE??"},
        {"agent_id": "search", "turn_index": 1},
    ]
    source.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    m696_score.normalize_turns(source, destination, "macondo-hasty")
    normalized = [json.loads(line) for line in destination.read_text(encoding="utf-8").splitlines()]
    assert normalized[0]["agent_id"] == "macondo-simming"
    assert normalized[0]["acting_rack_before"] == "ABCDE??"
    assert normalized[1] == rows[1]


def test_profile_stratified_bootstrap_is_seeded_and_equal_weighted():
    groups = {"macondo-hasty": [1.0, 3.0], "macondo-simming": [2.0, 4.0]}
    first = m696_score.bootstrap_profile_mean(groups)
    second = m696_score.bootstrap_profile_mean(groups)
    assert first == second
    assert first[0] <= 2.5 <= first[1]


def test_panel_identity_accepts_ex043_merged_lexicon_field():
    panel = {
        "opponent_bot": "macondo-hasty",
        "opponent_version": "v0.13.9+NWL23.kwg+cgp-bot",
        "lexicon": "nwl23",
        "truncated_games": 0,
        "turn_telemetry_includes_macondo_rack": True,
        "turn_telemetry_includes_search_rack": False,
    }
    m696_score.validate_panel_identity(panel, "macondo-hasty")


def test_m632_confirmation_frozen_temperature_field_is_recognized():
    m696_score.validate_m632_model_record(
        {"frozen_temperatures": {"bag_count_before_ge_10": 6, "bag_count_before_lt_10": 4}}
    )
