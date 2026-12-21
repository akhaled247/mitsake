"""Synthetic tests for M-996 EX043 turn telemetry two-ply diagnostic."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m996_turn_diagnostic.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("m996_diag", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ranking_most_negative_two_ply_delta(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    turns_path.write_text("\n".join(json.dumps(row, separators=(",", ":")) for row in events) + "\n", encoding="utf-8")
    report = m996.run_analysis(
        panel,
        turns_path,
        experiment_id="M-996-SYNTH",
        base_seed=500_000,
        games=2,
        top_k=5,
    )
    top = report["top_negative_two_ply_intervals"]
    assert top, "expected at least one negative interval"
    assert top[0]["two_ply_spread_delta"] == pytest.approx(-18.0)
    assert top[0]["provenance"]["turn_index_root"] == 0
    assert top[0]["provenance"]["turn_index_next_search"] == 2
    assert len(top[0]["opponent_reply_between"]) == 1
    assert top[0]["opponent_reply_between"][0]["agent_id"] == "macondo"
    assert "acting_rack_before" not in top[0]["opponent_reply_between"][0]
    assert report["attribution_limitation"] == m996.ATTRIBUTION_LIMITATION


def test_seat_swap_seed_validation_rejects_mismatch(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    panel["games_detail"][1]["seed"] = 999_999
    turns_path.write_text(json.dumps(events[0]) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="seat-swap expected"):
        m996.run_analysis(
            panel,
            turns_path,
            experiment_id="M-996-SYNTH",
            base_seed=500_000,
            games=2,
            top_k=3,
        )


def test_missing_telemetry_fields_fail_closed(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    panel["scheduled_games"] = 1
    panel["games"] = 1
    panel["games_detail"] = panel["games_detail"][:1]
    del events[0]["spread_search_before"]
    events[0]["game_over"] = True
    events[0]["end_reason"] = "playout"
    turns_path.write_text(json.dumps(events[0]) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="spread_search_before"):
        m996.run_analysis(
            panel,
            turns_path,
            experiment_id="M-996-SYNTH",
            base_seed=500_000,
            games=1,
            top_k=3,
        )


def test_duplicate_turn_identity_rejected(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    panel["scheduled_games"] = 1
    panel["games"] = 1
    panel["games_detail"] = panel["games_detail"][:1]
    dup = dict(events[0])
    game0 = [events[0]]
    game0[0]["game_over"] = True
    game0[0]["end_reason"] = "playout"
    turns_path.write_text(
        json.dumps(game0[0], separators=(",", ":")) + "\n" + json.dumps(dup, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate turn identity"):
        m996.run_analysis(
            panel,
            turns_path,
            experiment_id="M-996-SYNTH",
            base_seed=500_000,
            games=1,
            top_k=3,
        )


def test_cli_refuses_overwrite_without_flag(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    panel_path = tmp_path / "panel.json"
    out_path = tmp_path / "out.json"
    panel_path.write_text(json.dumps(panel), encoding="utf-8")
    turns_path.write_text("\n".join(json.dumps(row) for row in events) + "\n", encoding="utf-8")
    out_path.write_text("{}", encoding="utf-8")

    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--panel",
            str(panel_path),
            "--turns",
            str(turns_path),
            "--output",
            str(out_path),
            "--experiment-id",
            "M-996-SYNTH",
            "--base-seed",
            "500000",
            "--games",
            "2",
            "--top-k",
            "3",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env=env,
    )
    assert proc.returncode == 2
    assert "refusing to overwrite" in proc.stderr


def test_missing_turn_telemetry_capture_flags_fail_closed(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    panel["turn_telemetry_includes_search_public_views"] = False
    turns_path.write_text("\n".join(json.dumps(row) for row in events) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="turn_telemetry_includes_search_public_views"):
        m996.run_analysis(
            panel,
            turns_path,
            experiment_id="M-996-SYNTH",
            base_seed=500_000,
            games=2,
            top_k=3,
        )


def test_missing_m996_provenance_capture_flags_fail_closed(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    panel["m996_provenance"]["include_search_rack_in_turns"] = False
    turns_path.write_text("\n".join(json.dumps(row) for row in events) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="include_search_rack_in_turns"):
        m996.run_analysis(
            panel,
            turns_path,
            experiment_id="M-996-SYNTH",
            base_seed=500_000,
            games=2,
            top_k=3,
        )


def test_invalid_public_view_board_or_rack_fail_closed(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    events[0]["public_view_before"]["board"] = [[None] * 10 for _ in range(10)]
    turns_path.write_text("\n".join(json.dumps(row) for row in events) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="15x15"):
        m996.run_analysis(
            panel,
            turns_path,
            experiment_id="M-996-SYNTH",
            base_seed=500_000,
            games=2,
            top_k=3,
        )

    events[0]["public_view_before"]["board"] = [[None for _ in range(15)] for _ in range(15)]
    del events[0]["public_view_before"]["rack"]
    turns_path.write_text("\n".join(json.dumps(row) for row in events) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="acting rack"):
        m996.run_analysis(
            panel,
            turns_path,
            experiment_id="M-996-SYNTH",
            base_seed=500_000,
            games=2,
            top_k=3,
        )


def test_attribution_limitation_present_in_output(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    turns_path.write_text("\n".join(json.dumps(row) for row in events) + "\n", encoding="utf-8")
    report = m996.run_analysis(
        panel,
        turns_path,
        experiment_id="M-996-SYNTH",
        base_seed=500_000,
        games=2,
        top_k=1,
    )
    assert "not counterfactual regret" in report["attribution_limitation"].lower()
    assert report["limitations"]["counterfactual_regret"] == "not_computed"


def test_turn_telemetry_path_mismatch_fail_closed(tmp_path: Path):
    m996 = _load_module()
    turns_path = tmp_path / "turns.jsonl"
    panel, events = m996.build_synthetic_fixtures(turns_jsonl=turns_path)
    panel["m996_provenance"]["turn_telemetry_jsonl"] = str(tmp_path / "other_turns.jsonl")
    turns_path.write_text("\n".join(json.dumps(row) for row in events) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="m996_provenance.turn_telemetry_jsonl"):
        m996.run_analysis(
            panel,
            turns_path,
            experiment_id="M-996-SYNTH",
            base_seed=500_000,
            games=2,
            top_k=3,
        )