from __future__ import annotations

from tests.test_m1245_macondo_elite_audit import _fixture as m1245_fixture
from scripts.m1246_trial_strength_audit import (
    BASE_SEED,
    GAMES,
    NWL23_KLV2_SHA256,
    OPPONENT_VERSION,
    audit_records,
)


def _fixture():
    old_panel, progress, turns = m1245_fixture()
    for row in progress:
        if row.get("record_type") == "panel_start":
            row["experiment_id"] = "M1246"
            row["base_seed"] = BASE_SEED
        elif row.get("record_type") == "panel_seed_schedule":
            row["game_seeds"] = [BASE_SEED + i // 2 for i in range(GAMES)]
        elif row.get("record_type") in {"game_start", "game_complete"}:
            index = row["game_index"]
            row["seed"] = BASE_SEED + index // 2
            if row.get("record_type") == "game_complete":
                row["row"]["seed"] = row["seed"]
    for event in turns:
        event["seed"] = BASE_SEED + event["game_index"] // 2
        if event["agent_id"] == "macondo-zig-auto":
            event["decision_provenance"] = {
                "siu_external_stop_requested": False,
                "siu_external_stop_deadline_ms": 1000.0,
                "siu_external_stop_reserve_ms": 20.0,
            }
    for item in old_panel["games_detail"]:
        item["seed"] = BASE_SEED + item["index"] // 2
    panel = dict(old_panel)
    panel.update({
        "experiment_id": "M1246", "opponent_version": OPPONENT_VERSION,
        "siu_hard_wall_deadline_ms": 1000.0,
        "siu_external_stop_reserve_ms": 20.0,
        "siu_external_stop_grace_ms": 100.0,
        "search_nwl23_klv2_sha256": NWL23_KLV2_SHA256,
        "search_cooperative_movegen_deadline": True,
    })
    return panel, progress, turns


def test_m1246_audit_requires_expected_trial_arm_and_stop_provenance():
    panel, progress, turns = _fixture()
    result = audit_records(panel, progress, turns, expected_trials=4)
    assert result["stage"] == "integrity_pass_strength_summary_complete"
    panel["siu_external_stop_grace_ms"] = 99.0
    failed = audit_records(panel, progress, turns, expected_trials=4)
    assert failed["stage"] == "integrity_failed"
    assert not failed["strength_inference_permitted"]


def test_m1246_audit_rejects_missing_siu_stop_metadata():
    panel, progress, turns = _fixture()
    panel["trials"] = 24
    next(event for event in turns if event["agent_id"] == "macondo-zig-auto").pop("decision_provenance")
    result = audit_records(panel, progress, turns, expected_trials=24)
    assert result["stage"] == "integrity_failed"
    assert any("SIU stop provenance" in error for error in result["integrity_errors"])
