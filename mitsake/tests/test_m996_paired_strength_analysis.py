"""Synthetic tests for M-996 paired baseline/candidate Macondo panel analysis."""

from __future__ import annotations

import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "m996_paired_strength_analysis.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("m996_paired", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _expected_spread_ci(deltas: list[float]) -> dict:
    m996 = _load_module()
    return m996._student_t_ci(deltas)


def test_synthetic_paired_means_and_ci_shape(tmp_path: Path) -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    report = m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)

    assert report["analysis_class"] == m996.ANALYSIS_CLASS
    assert report["confirmatory_verdict"] is None
    assert report["limitation"] == m996.LIMITATION
    assert m996.SPREAD_NOTE in report["spread_note"]

    assert report["baseline_arm"]["wins"] == 3
    assert report["baseline_arm"]["draws"] == 1
    assert report["baseline_arm"]["losses"] == 0
    assert report["baseline_arm"]["mean_spread_search"] == 10.0

    assert report["candidate_arm"]["wins"] == 3
    assert report["candidate_arm"]["draws"] == 1
    assert report["candidate_arm"]["mean_spread_search"] == 15.0

    spread_block = report["paired_by_seed_cluster"]["candidate_minus_baseline_spread_search"]
    deltas = [10.0, 0.0]
    expected = _expected_spread_ci(deltas)
    assert spread_block["n"] == 2
    assert spread_block["mean"] == pytest.approx(sum(deltas) / 2)
    assert spread_block["sd"] == pytest.approx(expected["sd"])
    assert spread_block["se"] == pytest.approx(expected["se"])
    assert spread_block["df"] == 1
    assert spread_block["ci_lower"] == pytest.approx(expected["ci_lower"])
    assert spread_block["ci_upper"] == pytest.approx(expected["ci_upper"])
    assert spread_block["interval"] == "two_sided_95_student_t"

    mp_block = report["paired_by_seed_cluster"]["candidate_minus_baseline_match_points"]
    mp_deltas = [0.25, -0.25]
    mp_expected = _expected_spread_ci(mp_deltas)
    assert mp_block["mean"] == pytest.approx(0.0)
    assert mp_block["ci_lower"] == pytest.approx(mp_expected["ci_lower"])
    assert mp_block["ci_upper"] == pytest.approx(mp_expected["ci_upper"])
    assert mp_block["exploratory"] is True
    assert "n_seed_clusters=2" in (mp_block["exploratory_reason"] or "")

    wall_block = report["paired_by_seed_cluster"]["decision_wall_ms_total"]
    assert wall_block["geometric_mean_ratio_candidate_over_baseline"] == pytest.approx(1.0)
    assert wall_block["one_sided_95_upper_bound_ratio"] == pytest.approx(1.0)

    out = tmp_path / "analysis.json"
    m996.atomic_write_json(out, report)
    assert out.is_file()


def test_seed_mismatch_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    candidate["games_detail"][2]["seed"] = 999_999
    with pytest.raises(m996.AnalysisError, match="seed 999999"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_missing_decision_wall_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    del baseline["games_detail"][0]["full_decision_wall_ms_total"]
    with pytest.raises(m996.AnalysisError, match="full_decision_wall_ms_total"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_incomplete_games_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    baseline["games_detail"] = baseline["games_detail"][:2]
    with pytest.raises(m996.AnalysisError, match="games_detail length"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_cli_refuses_overwrite(tmp_path: Path) -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair()
    base = tmp_path / "panels"
    base.mkdir()
    baseline_path = base / "baseline.json"
    candidate_path = base / "candidate.json"
    baseline_path.write_text(json.dumps(baseline), encoding="utf-8")
    candidate_path.write_text(json.dumps(candidate), encoding="utf-8")
    output = tmp_path / "out.json"
    output.write_text("{}", encoding="utf-8")

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--baseline-panel",
            str(baseline_path),
            "--candidate-panel",
            str(candidate_path),
            "--base-seed",
            "990000",
            "--games",
            "4",
            "--output",
            str(output),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 2
    assert "refusing to overwrite" in proc.stderr


def test_cli_happy_path_writes_output(tmp_path: Path) -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair()
    base = tmp_path / "panels"
    base.mkdir()
    baseline_path = base / "baseline.json"
    candidate_path = base / "candidate.json"
    baseline_path.write_text(json.dumps(baseline), encoding="utf-8")
    candidate_path.write_text(json.dumps(candidate), encoding="utf-8")
    output = tmp_path / "out.json"

    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--baseline-panel",
            str(baseline_path),
            "--candidate-panel",
            str(candidate_path),
            "--base-seed",
            "990000",
            "--games",
            "4",
            "--output",
            str(output),
            "--overwrite",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload["limitation"] == m996.LIMITATION
    assert payload["paired_by_seed_cluster"]["candidate_minus_baseline_spread_search"]["mean"] == pytest.approx(
        5.0
    )


def test_nonpositive_wall_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    candidate["games_detail"][1]["full_decision_wall_ms_total"] = 0.0
    with pytest.raises(m996.AnalysisError, match="must be positive"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_odd_games_rejected() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    with pytest.raises(m996.AnalysisError, match="even"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=3)


def test_missing_top_level_scheduled_games_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    del baseline["scheduled_games"]
    with pytest.raises(m996.AnalysisError, match="scheduled_games missing"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_missing_top_level_truncated_games_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    baseline["truncated_games"] = None
    with pytest.raises(m996.AnalysisError, match="truncated_games"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_fractional_final_score_rejected() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    row = baseline["games_detail"][0]
    row["score_a"] = 320.5
    row["score_b"] = 300
    row["score_search"] = 320.5
    row["score_opponent"] = 300
    with pytest.raises(m996.AnalysisError, match="strict integer"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_missing_final_scores_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    row = baseline["games_detail"][0]
    del row["score_a"]
    del row["score_b"]
    del row["score_search"]
    del row["score_opponent"]
    with pytest.raises(m996.AnalysisError, match="missing final scores"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_wrong_candidate_trials_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    candidate["trials"] = 32
    with pytest.raises(m996.AnalysisError, match="trials"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_wrong_opponent_provenance_between_arms_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    candidate["opponent_version"] = "Macondo-wrong-version"
    with pytest.raises(m996.AnalysisError, match="opponent_version"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_wrong_worker_provenance_between_arms_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    candidate["m996_provenance"]["m962_panel_provenance"]["workers"]["GOMAXPROCS"] = "8"
    with pytest.raises(m996.AnalysisError, match="GOMAXPROCS"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_mismatched_arm_search_package_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    baseline["candidates"] = 8
    with pytest.raises(m996.AnalysisError, match="candidates"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_mismatched_shared_search_consider_exchanges_between_arms_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    baseline["search_consider_exchanges"] = False
    candidate["search_consider_exchanges"] = True
    with pytest.raises(m996.AnalysisError, match="search_consider_exchanges"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_wall_ratio_upper_bound_with_variation() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=880_000, games=4)
    baseline["games_detail"][2]["full_decision_wall_ms_total"] = 2000.0
    baseline["games_detail"][3]["full_decision_wall_ms_total"] = 2000.0
    candidate["games_detail"][2]["full_decision_wall_ms_total"] = 2200.0
    candidate["games_detail"][3]["full_decision_wall_ms_total"] = 2200.0
    report = m996.run_analysis(baseline, candidate, base_seed=880_000, games=4)
    log_deltas = [0.0, math.log(1.1)]
    wall_ci = m996._student_t_ci(log_deltas, one_sided_upper=True)
    block = report["paired_by_seed_cluster"]["decision_wall_ms_total"]
    assert block["paired_log_ratio_candidate_over_baseline"]["ci_upper"] == pytest.approx(wall_ci["ci_upper"])
    assert block["one_sided_95_upper_bound_ratio"] == pytest.approx(math.exp(wall_ci["ci_upper"]))


def test_wrong_pinned_macondo_asset_hash_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    baseline["m996_provenance"]["m962_panel_provenance"]["macondo_exe"]["sha256"] = (
        "deadbeef" * 8
    )
    with pytest.raises(m996.AnalysisError, match="macondo_exe.sha256"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_wrong_pinned_opponent_version_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    baseline["opponent_version"] = "v0.13.9+wrong-opponent-pin"
    with pytest.raises(m996.AnalysisError, match="opponent_version"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)


def test_changed_outer_wrapper_sha_between_arms_fails_closed() -> None:
    m996 = _load_module()
    baseline, candidate = m996.build_synthetic_pair(base_seed=990_000, games=4)
    candidate["m996_provenance"]["wrapper_sha256"] = "different_outer_wrapper_sha256"
    with pytest.raises(m996.AnalysisError, match="wrapper_sha256"):
        m996.run_analysis(baseline, candidate, base_seed=990_000, games=4)