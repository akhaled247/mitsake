import json
from argparse import Namespace

import pytest

from scripts.m381_elapsed_compute_pair_analysis import analyze
from scripts.run_bench_external import build_seed_manifest, merge_external_scores


def _panel(phase, arm, allocator, games_count):
    base_seed = 20266794 if phase == "screen" else 20266799
    manifest = build_seed_manifest(
        experiment_id=f"M-381-{phase}-{arm}",
        base_seed=base_seed,
        games=games_count,
        opponent="macondo-simming",
        opponent_version="synthetic",
        lexicon_label="nwl23",
    )
    games = []
    for index, seed in enumerate(manifest["game_seeds"]):
        visits = (
            [8] * 12
            if allocator == "uniform_fixed12"
            else [3] * 6 + [9] * 3 + [21] + [39] * 2
        )
        records = [
            {
                "allocator": allocator,
                "root_count": 12,
                "eligible": True,
                "root_ids": list(range(12)),
                "candidate_visits": visits,
                "requested_calls": 96 if allocator == "uniform_fixed12" else 144,
                "completed_full_calls": 96 if allocator == "uniform_fixed12" else 144,
                "fallback_calls": 0,
                "cap_hit": False,
                "decision_ms": 100.0,
            }
        ]
        if index == 0:
            records.append(
                {
                    "allocator": allocator,
                    "root_count": 5,
                    "eligible": False,
                    "root_ids": list(range(5)),
                    "candidate_visits": [8] * 5,
                    "requested_calls": 40,
                    "completed_full_calls": 40,
                    "fallback_calls": 0,
                    "cap_hit": False,
                    "decision_ms": 30.0,
                }
            )
        games.append(
            {
                "seed": seed,
                "score_search": 400 + index,
                "score_opponent": 350,
                "search_decisions": 2,
                "depth2_cap_hits": 0,
                "depth2_decision_budget_records": records,
            }
        )
    report = merge_external_scores(
        manifest,
        games,
        git_revision="synthetic",
        wall_seconds=1.0,
        search_trials=8 if allocator == "uniform_fixed12" else 12,
        search_candidates=12,
        search_rollout_depth=2,
        search_rollout_depth_ms_cap=6000.0,
        search_candidate_pool="equity_score_union",
        search_opponent_rack_model="uniform",
    )
    report.update(
        {
            "opponent_bot": "macondo-simming",
            "search_depth2_allocator": allocator,
            "search_depth2_objective": "spread",
            "search_depth2_transition": "legacy",
            "search_depth2_rack_sampling": "uniform",
            "search_diagnostics": {
                "depth2_cap_hit_fraction": 0.0,
                "mean_search_ms_per_decision": 100.0 if allocator == "uniform_fixed12" else 96.0,
                "mean_root_gen_ms_per_decision": 30.0,
            },
        }
    )
    return report


def _analyze(tmp_path, phase, games_count):
    control = _panel(phase, "control", "uniform_fixed12", games_count)
    treatment = _panel(phase, "treatment", "paired_sequential_halving", games_count)
    control_path, treatment_path = tmp_path / "control.json", tmp_path / "treatment.json"
    control_integrity = tmp_path / "control-integrity.json"
    treatment_integrity = tmp_path / "treatment-integrity.json"
    control_path.write_text(json.dumps(control), encoding="utf-8")
    treatment_path.write_text(json.dumps(treatment), encoding="utf-8")
    control_integrity.write_text('{"integrity_pass": true}', encoding="utf-8")
    treatment_integrity.write_text('{"integrity_pass": true}', encoding="utf-8")
    args = Namespace(
        phase=phase,
        control=control_path,
        treatment=treatment_path,
        control_integrity=control_integrity,
        treatment_integrity=treatment_integrity,
    )
    return analyze(args), control, args


def test_m381_screen_analyzer_accepts_merged_telemetry_and_low_root_records(tmp_path):
    result, control, _ = _analyze(tmp_path, "screen", 5)

    assert control["games_detail"][0]["depth2_decision_budget_records"]
    assert result["experiment_id"] == "M-381"
    assert result["paired_games"] == 5
    assert result["all_eligible_decisions_exact_root_call_schedule"] is True
    assert result["elapsed_compute_ms_per_decision"]["parity_gate_pass"] is True
    assert result["screen_continuation_gate_pass"] is True
    assert result["eligible_depth2_decisions"] == 10
    assert result["ineligible_low_root_decisions"] == 2


def test_m381_confirm_analyzer_uses_registered_bootstrap_seed(tmp_path):
    result, _, args = _analyze(tmp_path, "confirm", 20)
    repeated = analyze(args)

    assert result["experiment_id"] == "M-381"
    assert result["bootstrap_seed"] == 3810001
    assert result["paired_bootstrap_95"] == repeated["paired_bootstrap_95"]
    assert len(result["paired_bootstrap_95"]) == 2


@pytest.mark.parametrize(
    ("field", "value"),
    [("cap_hit", True), ("fallback_calls", 1)],
)
def test_m381_analyzer_rejects_capped_or_fallback_eligible_decisions(tmp_path, field, value):
    _, control, args = _analyze(tmp_path, "screen", 5)
    record = control["games_detail"][0]["depth2_decision_budget_records"][0]
    record[field] = value
    args.control.write_text(json.dumps(control), encoding="utf-8")

    with pytest.raises(ValueError, match="eligible-decision call/cap gate"):
        analyze(args)


def test_m381_analyzer_rejects_elapsed_compute_mismatch(tmp_path):
    _, control, args = _analyze(tmp_path, "screen", 5)
    control["search_diagnostics"]["mean_search_ms_per_decision"] = 20.0
    args.control.write_text(json.dumps(control), encoding="utf-8")
    result = analyze(args)
    assert result["elapsed_compute_ms_per_decision"]["parity_gate_pass"] is False
    assert result["screen_continuation_gate_pass"] is False
