"""EX-042 external bench harness: seed guards, manifest, merge schema."""

import json
import subprocess
import sys
from pathlib import Path

from scripts.run_bench_external import build_seed_manifest, merge_external_scores
from scrabble_engine.search_diagnostics import aggregate_search_diagnostics

ROOT = Path(__file__).resolve().parents[1]


def test_manifest_uses_held_out_ex042_block():
    manifest = build_seed_manifest(
        experiment_id="EX-042",
        base_seed=20261681,
        games=20,
        opponent="macondo",
        opponent_version="14c080b57608",
        lexicon_label="nwl23",
    )
    assert manifest["game_seeds"] == list(range(20261681, 20261701))


def test_merge_external_produces_match_eval_summary_fields():
    manifest = build_seed_manifest(
        experiment_id="EX-042",
        base_seed=20261681,
        games=2,
        opponent="macondo",
        opponent_version="14c080b57608",
        lexicon_label="nwl23",
    )
    games = [
        {"seed": 20261681, "score_search": 400, "score_opponent": 350},
        {"seed": 20261682, "score_search": 300, "score_opponent": 320},
    ]
    report = merge_external_scores(manifest, games, git_revision="abc123", wall_seconds=1.0)
    assert report["agent_a"] == "search"
    assert report["agent_b"] == "macondo"
    assert report["mean_spread"] == 15.0
    assert report["games"] == 2
    assert report["bench_external"] is True
    assert len(report["games_detail"]) == 2


def test_merge_external_records_search_kwargs():
    manifest = build_seed_manifest(
        experiment_id="EX-098",
        base_seed=20262401,
        games=1,
        opponent="macondo",
        opponent_version="v0.13.8",
        lexicon_label="nwl23",
    )
    games = [{"seed": 20262401, "score_search": 400, "score_opponent": 350}]
    report = merge_external_scores(
        manifest,
        games,
        git_revision=None,
        wall_seconds=1.0,
        search_rollout_depth=2,
        search_rollout_depth_ms_cap=1200.0,
        search_trials=4,
        search_candidates=6,
        search_pair_trial_samples=True,
        search_exact_endgame_tile_threshold=10,
    )
    assert report["search_rollout_depth"] == 2
    assert report["search_rollout_depth_ms_cap"] == 1200.0
    assert report["search_pair_trial_samples"] is True
    assert report["search_exact_endgame_tile_threshold"] == 10


def test_ex043_manifest_experiment_id_default():
    from scripts.ex043_macondo_panel import DEFAULT_EX_ID

    assert DEFAULT_EX_ID == "EX-043"


def test_cli_manifest_rejects_forbidden_seed():
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "run_bench_external.py"),
            "manifest",
            "--base-seed",
            "20261010",
            "--games",
            "1",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0


def test_cli_merge_roundtrip(tmp_path):
    manifest = build_seed_manifest(
        experiment_id="EX-042",
        base_seed=20261681,
        games=1,
        opponent="macondo",
        opponent_version="14c080b57608",
        lexicon_label="nwl23",
    )
    man_path = tmp_path / "manifest.json"
    man_path.write_text(json.dumps(manifest), encoding="utf-8")
    scores_path = tmp_path / "scores.json"
    scores_path.write_text(
        json.dumps({"games": [{"seed": 20261681, "score_search": 410, "score_opponent": 400}]}),
        encoding="utf-8",
    )
    out_path = tmp_path / "merged.json"
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "run_bench_external.py"),
            "merge",
            "--manifest",
            str(man_path),
            "--external-scores",
            str(scores_path),
            "--json-out",
            str(out_path),
            "--overwrite",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0
    merged = json.loads(out_path.read_text(encoding="utf-8"))
    assert merged["wins"] == 1
    assert merged["mean_spread"] == 10.0


def test_macondo_match_search_trials_override():
    from scrabble_engine.macondo_match import _search_agent

    agent = _search_agent(42, trials=8, candidates=5)
    assert agent.trials == 8
    assert agent.candidates == 5


def test_macondo_match_cooperative_movegen_deadline_override():
    from scrabble_engine.macondo_match import _search_agent

    agent = _search_agent(
        42,
        rollout_depth=2,
        cooperative_movegen_deadline=True,
        decision_deadline_reserve_ms=250.0,
        total_decision_deadline_ms=6000.0,
    )
    assert agent.search_cooperative_movegen_deadline is True
    assert agent.search_decision_deadline_reserve_ms == 250.0


def test_macondo_match_search_reply_rollout_override():
    from scrabble_engine.macondo_match import _search_agent

    agent = _search_agent(
        42,
        reply_eval="max_equity",
        rollout_utility="equity_minus_reply_score",
    )
    assert agent.reply_eval == "max_equity"
    assert agent.rollout_utility == "equity_minus_reply_score"


def test_merge_external_search_diagnostics_roundtrip():
    manifest = build_seed_manifest(
        experiment_id="EX-POMDP",
        base_seed=20261681,
        games=2,
        opponent="macondo",
        opponent_version="v0.13.8",
        lexicon_label="nwl23",
    )
    games = [
        {
            "seed": 20261681,
            "score_search": 400,
            "score_opponent": 350,
            "search_decisions": 10,
            "depth2_cap_hits": 2,
            "search_rollout_elapsed_ms": 1000.0,
            "peg1_bstar_expansions": 3,
            "peg1_bstar_bound_updates": 12,
            "peg1_bstar_proof_terminations": 1,
            "peg1_bstar_invalid_intervals": 0,
            "peg1_iterative_tt_cross_world_probes": 7,
            "peg1_iterative_tt_cross_world_hits": 3,
            "movegen_deadline_interruptions": 2,
            "decision_deadline_overrun_ms_total": 125.0,
            "decision_deadline_overrun_count": 2,
            "decision_deadline_overrun_gt100ms_count": 1,
            "decision_deadline_overrun_ms_max": 110.0,
        },
        {
            "seed": 20261682,
            "score_search": 300,
            "score_opponent": 320,
            "search_decisions": 8,
            "depth2_cap_hits": 0,
            "search_rollout_elapsed_ms": 800.0,
        },
    ]
    report = merge_external_scores(manifest, games, git_revision=None, wall_seconds=1.0)
    assert report["games_detail"][0]["search_decisions"] == 10
    assert report["search_diagnostics"]["search_decisions_total"] == 18
    assert report["search_diagnostics"]["depth2_cap_hits_total"] == 2
    assert report["search_diagnostics"]["peg1_bstar_expansions_total"] == 3
    assert report["search_diagnostics"]["peg1_bstar_proof_terminations_total"] == 1
    assert report["search_diagnostics"]["peg1_iterative_tt_cross_world_probes_total"] == 7
    assert report["search_diagnostics"]["peg1_iterative_tt_cross_world_hits_total"] == 3
    assert report["search_diagnostics"]["movegen_deadline_interruptions_total"] == 2
    assert report["search_diagnostics"]["decision_deadline_overrun_ms_total"] == 125.0
    assert report["search_diagnostics"]["decision_deadline_overrun_count"] == 2
    assert report["search_diagnostics"]["decision_deadline_overrun_gt100ms_count"] == 1
    assert report["search_diagnostics"]["decision_deadline_overrun_ms_max"] == 110.0
    assert aggregate_search_diagnostics(games)["mean_search_ms_per_decision"] == 100.0


def test_merge_external_records_reply_rollout_kwargs():
    manifest = build_seed_manifest(
        experiment_id="EX-101",
        base_seed=20262431,
        games=1,
        opponent="macondo",
        opponent_version="v0.13.8",
        lexicon_label="nwl23",
    )
    games = [{"seed": 20262431, "score_search": 400, "score_opponent": 350}]
    report = merge_external_scores(
        manifest,
        games,
        git_revision=None,
        wall_seconds=1.0,
        search_reply_eval="max_score",
        search_rollout_utility="equity_minus_reply_score",
    )
    assert report["search_reply_eval"] == "max_score"
    assert report["search_rollout_utility"] == "equity_minus_reply_score"


def test_aggregate_search_diagnostics_preserves_gumbel_policy_evidence():
    diagnostics = aggregate_search_diagnostics(
        [
            {
                "search_decisions": 2,
                "gumbel_policy_decisions": 2,
                "gumbel_selected_root_rank_counts": [1, 1] + [0] * 14,
                "gumbel_q_rank_sums": [0.25, 1.5] + [0.0] * 10,
            }
        ]
    )
    assert diagnostics["gumbel_policy_decisions_total"] == 2
    assert diagnostics["gumbel_selected_root_rank_counts_total"][:2] == [1, 1]
    assert diagnostics["gumbel_q_rank_sums_total"][:2] == [0.25, 1.5]


def test_aggregate_search_diagnostics_reports_root_generation_latency():
    diagnostics = aggregate_search_diagnostics(
        [
            {
                "search_decisions": 2,
                "root_gen_seconds_total": 0.08,
                "root_gen_seconds_by_decision": [0.02, 0.06],
            }
        ]
    )
    assert diagnostics["root_gen_seconds_total"] == 0.08
    assert diagnostics["mean_root_gen_ms_per_decision"] == 40.0
    assert diagnostics["median_root_gen_ms_per_decision"] == 40.0


def test_merge_external_records_peg1_preendgame_flag():
    manifest = build_seed_manifest(
        experiment_id="EX-246",
        base_seed=20264661,
        games=1,
        opponent="macondo-simming",
        opponent_version="v0.13.8",
        lexicon_label="nwl23",
    )
    report = merge_external_scores(
        manifest,
        [{"seed": 20264661, "score_search": 350, "score_opponent": 340}],
        git_revision="abc123",
        wall_seconds=1.0,
        search_depth2_peg1_preendgame=True,
        search_depth2_peg1_iterative_tt=True,
        search_depth2_peg1_shared_tt=True,
    )
    assert report["search_depth2_peg1_preendgame"] is True
    assert report["search_depth2_peg1_iterative_tt"] is True
    assert report["search_depth2_peg1_shared_tt"] is True


def test_merge_external_records_iterative_peg1_flag():
    manifest = build_seed_manifest(
        experiment_id="EX-247",
        base_seed=20264666,
        games=1,
        opponent="macondo-simming",
        opponent_version="v0.13.8",
        lexicon_label="nwl23",
    )
    report = merge_external_scores(
        manifest,
        [{"seed": 20264666, "score_search": 350, "score_opponent": 340}],
        git_revision="abc123",
        wall_seconds=1.0,
        search_depth2_peg1_iterative_tt=True,
        search_depth2_peg1_lmr=True,
        search_depth2_peg1_aspiration=True,
        search_depth2_peg1_pvs=True,
    )
    assert report["search_depth2_peg1_iterative_tt"] is True
    assert report["search_depth2_peg1_lmr"] is True
    assert report["search_depth2_peg1_aspiration"] is True
    assert report["search_depth2_peg1_pvs"] is True
