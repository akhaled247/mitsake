"""EX-042 external bench harness: seed guards, manifest, merge schema."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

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


def test_ex043_native_partial_flag_requires_pair_trial_samples():
    proc = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "ex043_macondo_panel.py"),
            "--macondo-opponent",
            "macondo-level5-prob",
            "--base-seed",
            "20261681",
            "--games",
            "2",
            "--json-out",
            str(ROOT / "tests" / "_ex043_should_not_run.json"),
            "--search-native-partial-opponent-rack",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode != 0
    assert "pair-trial-samples" in proc.stderr.lower() or "pair_trial" in proc.stderr.lower()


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
        search_native_partial_opponent_rack=True,
        search_exact_endgame_tile_threshold=10,
    )
    assert report["search_rollout_depth"] == 2
    assert report["search_rollout_depth_ms_cap"] == 1200.0
    assert report["search_pair_trial_samples"] is True
    assert report["search_native_partial_opponent_rack"] is True
    assert report["search_exact_endgame_tile_threshold"] == 10


def test_ex043_manifest_experiment_id_default():
    from scripts.ex043_macondo_panel import DEFAULT_EX_ID

    assert DEFAULT_EX_ID == "EX-043"


def test_ex043_native_warmup_loads_trie_and_reports_elapsed(monkeypatch):
    import scrabble_engine.native_bridge as native_bridge
    import scripts.ex043_macondo_panel as panel

    seen = []
    clock = iter((10.0, 10.0125))
    monkeypatch.setattr(native_bridge, "_ensure_trie", lambda lexicon: seen.append(lexicon))
    monkeypatch.setattr(panel.time, "perf_counter", lambda: next(clock))
    lexicon = object()

    elapsed_ms = panel._warm_native_search(lexicon)

    assert seen == [lexicon]
    assert abs(elapsed_ms - 12.5) < 1e-8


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


def test_macondo_match_adaptive_late_depth_is_opt_in(monkeypatch):
    import scrabble_engine.agents as agents
    from scrabble_engine.macondo_match import _search_agent

    monkeypatch.setattr(agents, "rust_engine_enabled", lambda: True)
    agent = _search_agent(
        42,
        candidates=12,
        trials=16,
        rollout_depth=2,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
        search_adaptive_late_game_depth=True,
    )
    assert agent.rollout_depth == 2
    assert agent.adaptive_late_game_depth is True


def test_macondo_match_constructs_bagless_agent_under_registered_config(monkeypatch):
    import scrabble_engine.agents as agents
    from scrabble_engine.macondo_match import _search_agent

    monkeypatch.setattr(agents, "rust_engine_enabled", lambda: True)
    agent = _search_agent(
        81001,
        candidates=12,
        trials=16,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
        bagless_horizon_endgame=True,
    )
    assert agent.bagless_horizon_endgame is True

    disabled = _search_agent(
        81002,
        candidates=12,
        trials=16,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_parallel_rollouts=True,
    )
    assert disabled.bagless_horizon_endgame is False


def test_macondo_match_constructs_symmetric_root_agent_under_registered_config(monkeypatch):
    import scrabble_engine.agents as agents
    from scrabble_engine.macondo_match import _search_agent

    monkeypatch.setattr(agents, "rust_engine_enabled", lambda: True)
    agent = _search_agent(
        95201,
        candidates=12,
        trials=8,
        rollout_depth=2,
        rollout_depth_ms_cap=6000.0,
        candidate_pool="equity_score_union",
        search_depth2_symmetric_root_support=True,
    )
    assert agent.search_depth2_symmetric_root_support is True


def test_macondo_match_forwards_bagless_endgame_flag(monkeypatch):
    import scrabble_engine.macondo_match as macondo_match
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import Lexicon

    lexicon = Lexicon(["AT", "TA"])
    finished_game = Game.new(lexicon, seed=813)
    finished_game.over = True
    finished_game.end_reason = "fixture_complete"
    monkeypatch.setattr(macondo_match.Game, "new", lambda _lex, seed: finished_game)
    captured = []

    def agent_factory(seed, **kwargs):
        captured.append((seed, kwargs))
        return object()

    monkeypatch.setattr(macondo_match, "_search_agent", agent_factory)
    monkeypatch.setattr(macondo_match, "search_agent_game_diagnostics", lambda _agent: {})

    for enabled in (False, True):
        macondo_match.play_search_vs_macondo(
            lexicon,
            813,
            game_index=0,
            macondo_exe=Path("unused-macondo"),
            macondo_cwd=Path("."),
            lua_script=None,
            search_bagless_horizon_endgame=enabled,
        )

    assert [kwargs["bagless_horizon_endgame"] for _, kwargs in captured] == [False, True]


def test_macondo_match_forwards_symmetric_root_support_flag(monkeypatch):
    import scrabble_engine.macondo_match as macondo_match
    from scrabble_engine.game import Game
    from scrabble_engine.lexicon import Lexicon

    lexicon = Lexicon(["AT", "TA"])
    finished_game = Game.new(lexicon, seed=95202)
    finished_game.over = True
    finished_game.end_reason = "fixture_complete"
    monkeypatch.setattr(macondo_match.Game, "new", lambda _lex, seed: finished_game)
    captured = []

    def agent_factory(seed, **kwargs):
        captured.append((seed, kwargs))
        return object()

    monkeypatch.setattr(macondo_match, "_search_agent", agent_factory)
    monkeypatch.setattr(macondo_match, "search_agent_game_diagnostics", lambda _agent: {})
    for enabled in (False, True):
        macondo_match.play_search_vs_macondo(
            lexicon,
            95202,
            game_index=0,
            macondo_exe=Path("unused-macondo"),
            macondo_cwd=Path("."),
            lua_script=None,
            search_depth2_symmetric_root_support=enabled,
        )
    assert [kwargs["search_depth2_symmetric_root_support"] for _, kwargs in captured] == [False, True]


def test_ex043_cli_accepts_adaptive_late_depth():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"), "--help"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert proc.returncode == 0
    assert "--search-adaptive-late-game-depth" in proc.stdout


def test_ex043_cli_accepts_bagless_horizon_endgame():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"), "--help"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert proc.returncode == 0
    assert "--search-bagless-horizon-endgame" in proc.stdout


def test_ex043_cli_accepts_symmetric_root_support():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"), "--help"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert proc.returncode == 0
    assert "--search-depth2-symmetric-root-support" in proc.stdout


def test_ex043_cli_exposes_wide_paired_halving_allocator():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "ex043_macondo_panel.py"), "--help"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert proc.returncode == 0
    assert "wide_paired_sequential_halving" in proc.stdout


def test_ex043_panel_routes_and_reports_bagless_flag(tmp_path, monkeypatch):
    from types import SimpleNamespace

    import scripts.ex043_macondo_panel as panel
    from scrabble_engine.lexicon import Lexicon

    macondo_dir = tmp_path / "macondo"
    macondo_dir.mkdir()
    (macondo_dir / "macondo.exe").write_bytes(b"fixture")
    opponent = SimpleNamespace(
        opponent_id="macondo-simming", oracle="cgp_bot", bot_code="SIMMING_BOT"
    )
    seen = []

    monkeypatch.setattr(panel, "get_macondo_opponent", lambda _name: opponent)
    monkeypatch.setattr(panel, "assert_panel_ready", lambda _opponent: None)
    monkeypatch.setattr(panel, "require_cgp_bot_helper", lambda _directory: tmp_path / "helper")
    monkeypatch.setattr(panel, "get_cached_lexicon", lambda _path: Lexicon(["AT", "TA"]))
    monkeypatch.setattr(panel, "merge_external_scores", lambda _manifest, games, **_kwargs: {"games": games})
    monkeypatch.setattr(panel, "aggregate_search_diagnostics", lambda _games: {})
    monkeypatch.setattr(panel, "_git_revision", lambda: "fixture")

    def fake_play(_lexicon, seed, **kwargs):
        seen.append((kwargs["search_bagless_horizon_endgame"], seed))
        return {
            "seed": seed,
            "score_search": 400,
            "score_opponent": 390,
            "spread_search": 10,
            "wall_seconds": 1.0,
        }

    monkeypatch.setattr(panel, "play_search_vs_macondo", fake_play)
    reports = []
    for index, enabled in enumerate((False, True)):
        output = tmp_path / f"panel-{index}.json"
        argv = [
            "--base-seed", "20261601", "--games", "1",
            "--macondo-dir", str(macondo_dir),
            "--macondo-opponent", "macondo-simming",
            "--json-out", str(output),
        ]
        if enabled:
            argv.append("--search-bagless-horizon-endgame")
        assert panel.main(argv) == 0
        reports.append(json.loads(output.read_text(encoding="utf-8")))

    assert seen == [(False, 20261601), (True, 20261601)]
    assert [report["search_bagless_horizon_endgame"] for report in reports] == [False, True]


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


def test_aggregate_search_diagnostics_preserves_all_parallel_workers():
    first = [index + 1 for index in range(16)]
    second = [2 * (index + 1) for index in range(16)]
    result = aggregate_search_diagnostics([
        {"seed": 1, "score_search": 0, "score_opponent": 0, "search_decisions": 1, "parallel_worker_jobs": first},
        {"seed": 2, "score_search": 0, "score_opponent": 0, "search_decisions": 1, "parallel_worker_jobs": second},
    ])
    assert result["parallel_worker_jobs_total"] == [a + b for a, b in zip(first, second)]
    assert len(result["parallel_worker_jobs_total"]) == 16
    assert result["parallel_jobs_completed_total"] == sum(first) + sum(second)


def test_aggregate_search_diagnostics_counts_effective_rollout_depths():
    result = aggregate_search_diagnostics([{
        "search_decisions": 3,
        "rollout_depths_by_decision": [2, 4, 2],
    }])
    assert result["rollout_depth_counts"] == {"2": 2, "4": 1}


def test_m383_timer_residuals_and_external_merge_roundtrip():
    games = [{
        "seed": 20268301,
        "score_search": 400,
        "score_opponent": 350,
        "search_decisions": 2,
        "root_movegen_ms_by_decision": [10.0, 20.0],
        "native_search_call_ms_by_decision": [40.0, 70.0],
        "full_decision_wall_ms_by_decision": [50.0, 90.0],
    }]
    manifest = build_seed_manifest(
        experiment_id="M-383-TIMER-TELEMETRY-TEST",
        base_seed=20268301,
        games=1,
        opponent="macondo-simming",
        opponent_version="test",
        lexicon_label="nwl23",
    )
    report = merge_external_scores(manifest, games, git_revision=None, wall_seconds=1.0)
    diagnostics = report["search_diagnostics"]
    assert report["games_detail"][0]["root_movegen_ms_by_decision"] == [10.0, 20.0]
    assert diagnostics["root_movegen_ms_total"] == 30.0
    assert diagnostics["native_search_call_ms_total"] == 110.0
    assert diagnostics["full_decision_wall_ms_total"] == 140.0
    assert diagnostics["native_post_root_ms_total"] == 80.0
    assert diagnostics["python_and_outer_ms_total"] == 30.0


def test_m383_nested_timing_aggregation_rejects_overlap_beyond_tolerance():
    with pytest.raises(ValueError, match="2 ms tolerance"):
        aggregate_search_diagnostics([{
            "search_decisions": 1,
            "root_movegen_ms_by_decision": [20.0],
            "native_search_call_ms_by_decision": [10.0],
            "full_decision_wall_ms_by_decision": [30.0],
        }])


def test_merge_external_preserves_depth2_decision_budget_records():
    manifest = build_seed_manifest(
        experiment_id="M-380-TELEMETRY-TEST",
        base_seed=20266769,
        games=1,
        opponent="macondo-simming",
        opponent_version="test",
        lexicon_label="nwl23",
    )
    records = [
        {
            "allocator": "uniform_fixed12",
            "root_count": 12,
            "eligible": True,
            "root_ids": list(range(12)),
            "candidate_visits": [8] * 12,
            "requested_calls": 96,
            "completed_full_calls": 96,
            "fallback_calls": 0,
            "cap_hit": False,
            "decision_ms": 521.25,
        },
        {
            "allocator": "uniform_fixed12",
            "root_count": 5,
            "eligible": False,
            "root_ids": list(range(5)),
            "candidate_visits": [8] * 5,
            "requested_calls": 40,
            "completed_full_calls": 40,
            "fallback_calls": 0,
            "cap_hit": False,
            "decision_ms": 90.0,
        },
    ]
    games = [
        {
            "seed": 20266769,
            "score_search": 400,
            "score_opponent": 350,
            "depth2_decision_budget_records": records,
        }
    ]

    report = merge_external_scores(manifest, games, git_revision=None, wall_seconds=1.0)

    assert report["games_detail"][0]["depth2_decision_budget_records"] == records


def test_merge_external_preserves_m962_wrapper_telemetry_fields():
    manifest = build_seed_manifest(
        experiment_id="M-967-TELEMETRY-TEST",
        base_seed=20266780,
        games=1,
        opponent="macondo-elite",
        opponent_version="test",
        lexicon_label="nwl23",
    )
    telemetry = {
        "macondo_bestplay_wall_ms_total": 12.5,
        "macondo_bestplay_wall_ms_by_decision": [5.0, 7.5],
        "macondo_bestplay_context_errors": ["", "context deadline exceeded"],
        "macondo_process_cpu_seconds": 0.75,
        "macondo_helper_wall_seconds_total": 2.0,
        "macondo_helper_call_count": 2,
        "macondo_helper_timed_out": False,
        "macondo_helper_cpu_limit_fired": False,
        "mitsake_process_cpu_seconds": 1.5,
    }
    expected_types = {
        "macondo_bestplay_wall_ms_total": float,
        "macondo_bestplay_wall_ms_by_decision": list,
        "macondo_bestplay_context_errors": list,
        "macondo_process_cpu_seconds": float,
        "macondo_helper_wall_seconds_total": float,
        "macondo_helper_call_count": int,
        "macondo_helper_timed_out": bool,
        "macondo_helper_cpu_limit_fired": bool,
        "mitsake_process_cpu_seconds": float,
    }
    games = [
        {
            "seed": 20266780,
            "score_search": 400,
            "score_opponent": 350,
            **telemetry,
        }
    ]

    report = merge_external_scores(manifest, games, git_revision=None, wall_seconds=1.0)
    row = report["games_detail"][0]
    for key, value in telemetry.items():
        assert key in row
        assert type(row[key]) is expected_types[key]
        assert row[key] == value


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
