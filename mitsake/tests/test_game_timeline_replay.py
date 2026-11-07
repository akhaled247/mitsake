"""M-145: panel resolution and phase heuristic (no Macondo)."""

from scrabble_engine.repo_layout import AI_VAULT_ROOT
from pathlib import Path

from scrabble_engine.agents import SearchAgent, SearchStats
from scripts.game_timeline_replay import (
    _court_record,
    _court_agent,
    _phase_heuristic,
    _stats_record,
    resolve_panel_game,
    seeds_from_panel_json,
)

ROOT = Path(__file__).resolve().parents[1]
PANEL = AI_VAULT_ROOT / "experiments/bench-external/EX-196_confirm_20263571_10games.json"


def test_seeds_from_ex196_confirm_panel():
    seeds = seeds_from_panel_json(PANEL)
    assert seeds[0] == 20263571
    assert len(seeds) == 10


def test_resolve_panel_game_by_seed():
    import json

    panel = json.loads(PANEL.read_text(encoding="utf-8"))
    row, opponent = resolve_panel_game(panel, seed=20263572, game_index=None)
    assert int(row["seed"]) == 20263572
    assert opponent == "macondo-simming"


def test_phase_heuristic():
    assert _phase_heuristic(2, 80, None) == "opening"
    assert _phase_heuristic(15, 40, None) == "midgame"
    assert _phase_heuristic(20, 8, None) == "late"
    assert _phase_heuristic(10, 50, "playout") == "late"


def test_stats_record_mechanism_knobs_m163():
    agent = SearchAgent(
        rollout_depth=2,
        match_margin_weight=0.05,
        depth2_trial_rebalance_top_k=4,
    )
    agent.last_stats = SearchStats(candidates=12, trials=8, depth2_cap_hit=True)
    rec = _stats_record(agent)
    assert rec["match_margin_weight"] == 0.05
    assert rec["depth2_trial_rebalance_top_k"] == 4
    assert rec["depth2_cap_hit"] is True


def test_gumbel_policy_replay_override_and_turn_diagnostics():
    overrides = {
        "rollout_depth": 2,
        "trials": 64,
        "candidates": 12,
        "candidate_pool": "equity_score_union",
        "ms_cap": 6000.0,
        "search_gumbel_root_policy_improvement": True,
    }
    agent = _court_agent(20265566, overrides)
    assert agent.search_gumbel_root_policy_improvement is True
    assert _court_record(overrides)["search_gumbel_root_policy_improvement"] is True
    agent.last_stats = SearchStats(
        gumbel_pool_ranks=list(range(1, 17)),
        gumbel_selected_roots=list(range(1, 13)),
        gumbel_q_ranks=[0.5] * 12,
    )
    diagnostics = _stats_record(agent)
    assert diagnostics["gumbel_pool_ranks"] == list(range(1, 17))
    assert diagnostics["gumbel_selected_roots"] == list(range(1, 13))
    assert diagnostics["gumbel_q_ranks"] == [0.5] * 12


def test_total_decision_deadline_is_preserved_in_replay_court():
    overrides = {
        "rollout_depth": 2,
        "total_decision_deadline_ms": 6000.0,
        "search_cooperative_movegen_deadline": True,
        "search_decision_deadline_reserve_ms": 250.0,
    }
    agent = _court_agent(267, overrides)
    assert agent.total_decision_deadline_ms == 6000.0
    assert agent.search_cooperative_movegen_deadline is True
    assert agent.search_decision_deadline_reserve_ms == 250.0
    assert _court_record(overrides)["search_total_decision_deadline_ms"] == 6000.0
    assert _court_record(overrides)["search_cooperative_movegen_deadline"] is True
    assert _court_record(overrides)["search_decision_deadline_reserve_ms"] == 250.0


def test_top_two_thompson_policy_is_replayed_and_recorded():
    overrides = {
        "rollout_depth": 2,
        "trials": 32,
        "candidates": 24,
        "candidate_pool": "equity_score_union",
        "ms_cap": 6000.0,
        "search_parallel_rollouts": True,
        "search_parallel_root_policy": "top_two_thompson",
    }
    agent = _court_agent(273, overrides)
    assert agent.search_parallel_root_policy == "top_two_thompson"
    assert _court_record(overrides)["search_parallel_root_policy"] == "top_two_thompson"


def test_parallel_root_movegen_replay_override_is_recorded():
    overrides = {
        "rollout_depth": 2,
        "trials": 64,
        "candidates": 12,
        "candidate_pool": "equity_score_union",
        "ms_cap": 6000.0,
        "search_parallel_rollouts": True,
        "search_parallel_root_policy": "fixed",
        "search_parallel_root_movegen": True,
    }
    agent = _court_agent(274, overrides)
    assert agent.search_parallel_root_movegen is True
    assert _court_record(overrides)["search_parallel_root_movegen"] is True
    agent.last_stats = SearchStats(decision_deadline_overrun_ms=5.0)
    assert _stats_record(agent)["decision_deadline_overrun_ms"] == 5.0


def test_stats_record_includes_exact_endgame_telemetry():
    agent = SearchAgent()
    agent.last_stats = SearchStats(exact_solves=1, exact_nodes=123, exact_seconds=0.25)
    rec = _stats_record(agent)
    assert rec["exact_endgame_solves"] == 1
    assert rec["exact_endgame_nodes"] == 123
    assert rec["exact_endgame_seconds"] == 0.25


def test_stats_record_includes_implicit_minimax_backup_channels():
    agent = SearchAgent(seed=7)
    agent.last_stats = SearchStats(
        candidates=12,
        trials=64,
        imm_backup_active=True,
        imm_backup_fallback=False,
        imm_backup_candidate_coverage=[20, 18],
        imm_backup_legacy_means=[10.0, 8.0],
        imm_backup_heuristic_means=[4.0, 5.0],
        imm_backup_mixed_means=[8.5, 7.25],
    )
    rec = _stats_record(agent)
    assert rec["imm_backup_active"] is True
    assert rec["imm_backup_fallback"] is False
    assert rec["imm_backup_candidate_coverage"] == [20, 18]
    assert rec["imm_backup_legacy_means"] == [10.0, 8.0]
    assert rec["imm_backup_heuristic_means"] == [4.0, 5.0]
    assert rec["imm_backup_mixed_means"] == [8.5, 7.25]


def test_court_record_echoes_exact_endgame_threshold_override():
    record = _court_record({"exact_endgame_tile_threshold": 10})
    assert record["search_exact_endgame_tile_threshold"] == 10
    assert record["overrides"]["exact_endgame_tile_threshold"] == 10


def test_paired_complete_world_override_reaches_court_agent():
    agent = _court_agent(27, {"pair_trial_samples": True})
    assert agent.pair_trial_samples is True


def test_exact_endgame_threshold_override_reaches_court_agent():
    agent = _court_agent(27, {"exact_endgame_tile_threshold": 10})
    assert agent.exact_endgame_tile_threshold == 10
