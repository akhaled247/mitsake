from __future__ import annotations

import pytest

from scripts.m1245_phase_contribution_diagnostic import analyze, bag_phase, main


def _event(index: int, actor: str, bag: int, before: float, after: float, elapsed: float = 100.0):
    return {
        "event_type": "completed_decision",
        "game_index": index,
        "agent_id": actor,
        "bag_count_before": bag,
        "decision_elapsed_ms": elapsed,
        "spread_search_before": before,
        "spread_search_after": after,
        "search_fallback_provenance": {},
    }


def _panel_and_turns():
    games = []
    turns = []
    for index in range(200):
        spread = 7 if index % 2 == 0 else -5
        games.append({"index": index, "score_a": 400 + spread, "score_b": 400})
        turns.extend(
            [
                _event(index, "search", 8, 0, 3, 101),
                _event(index, "macondo-zig-auto", 1, 3, spread, 110),
            ]
        )
    return {"experiment_id": "M1245", "scheduled_games": 200, "games_detail": games}, turns


def test_bag_phase_boundaries():
    assert [bag_phase(x) for x in (0, 1, 2, 7, 8, 100)] == [
        "empty", "one", "low", "low", "mid_high", "mid_high"
    ]
    with pytest.raises(ValueError):
        bag_phase(-1)


def test_descriptive_phase_contribution_reconciles_and_keeps_sides_separate():
    panel, turns = _panel_and_turns()
    result = analyze(
        panel,
        turns,
        {"stage": "integrity_pass_strength_summary_complete"},
    )
    assert result["stage"] == "descriptive_bag_phase_accounting_no_strength_inference"
    assert result["phase_summary"]["mid_high"]["decision_counts"] == {"mitsake": 200, "macondo": 0}
    assert result["phase_summary"]["one"]["decision_counts"] == {"mitsake": 0, "macondo": 200}
    assert result["phase_summary"]["mid_high"]["phase_spread_contribution"]["mean_spread_points"] == 3
    assert result["phase_summary"]["one"]["phase_spread_contribution"]["mean_spread_points"] == -2


def test_diagnostic_requires_independent_integrity_pass():
    panel, turns = _panel_and_turns()
    with pytest.raises(ValueError, match="audit did not pass"):
        analyze(panel, turns, {"stage": "integrity_failed"})


def test_diagnostic_rejects_private_rack_fields():
    panel, turns = _panel_and_turns()
    turns[0]["acting_rack_before"] = "AEINRST"
    with pytest.raises(ValueError, match="hidden rack"):
        analyze(panel, turns, {"stage": "integrity_pass_strength_summary_complete"})


def test_cli_persists_reproducibility_hashes(tmp_path):
    import hashlib
    import json

    panel, turns = _panel_and_turns()
    panel_path = tmp_path / "panel.json"
    turns_path = tmp_path / "turns.jsonl"
    audit_path = tmp_path / "audit.json"
    output_path = tmp_path / "phase.json"
    panel_path.write_text(json.dumps(panel), encoding="utf-8")
    turns_path.write_text("".join(json.dumps(row) + "\n" for row in turns), encoding="utf-8")
    audit_path.write_text(json.dumps({"stage": "integrity_pass_strength_summary_complete"}), encoding="utf-8")
    assert main([
        "--panel", str(panel_path), "--turns", str(turns_path),
        "--audit", str(audit_path), "--out", str(output_path),
    ]) == 0
    result = json.loads(output_path.read_text(encoding="utf-8"))
    assert result["input_sha256"] == {
        "panel": hashlib.sha256(panel_path.read_bytes()).hexdigest(),
        "turns": hashlib.sha256(turns_path.read_bytes()).hexdigest(),
        "audit": hashlib.sha256(audit_path.read_bytes()).hexdigest(),
    }
    assert len(result["analysis_source_sha256"]) == 64
    assert len(result["preregistration_sha256"]) == 64
