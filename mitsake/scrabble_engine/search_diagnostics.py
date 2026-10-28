"""Aggregate SearchAgent telemetry for bench JSON (EX-043 / M-71)."""

from __future__ import annotations

from typing import Any

from .agents import SearchAgent


def search_agent_game_diagnostics(agent: SearchAgent) -> dict[str, Any]:
    """Per-game search-side counters after ``play_search_vs_macondo``."""
    decisions = int(agent.decision_index)
    cap_hits = int(agent.cumulative_depth2_cap_hits)
    rollout_ms = float(getattr(agent, "cumulative_rollout_elapsed_ms", 0.0))
    return {
        "search_decisions": decisions,
        "depth2_cap_hits": cap_hits,
        "depth2_cap_hit_fraction": round(cap_hits / decisions, 4) if decisions else None,
        "depth2_trials_full": int(agent.cumulative_depth2_trials_full),
        "depth2_trials_fallback_depth1": int(agent.cumulative_depth2_trials_fallback_depth1),
        "root_playout_trials": int(agent.root_playout_trials),
        "search_rollout_elapsed_ms": round(rollout_ms, 3),
        "mean_search_ms_per_decision": round(rollout_ms / decisions, 3) if decisions else None,
        "exact_endgame_solves": int(agent.cumulative_exact_endgame_solves),
        "exact_endgame_nodes": int(agent.cumulative_exact_endgame_nodes),
        "exact_endgame_seconds": round(agent.cumulative_exact_endgame_seconds, 6),
        "posterior_updates": int(agent.cumulative_posterior_updates),
        "posterior_particles": int(agent.cumulative_posterior_particles),
        "posterior_effective_sample_size_sum": round(agent.cumulative_posterior_ess_sum, 4),
        "posterior_sampling_seconds": round(agent.cumulative_posterior_sampling_seconds, 6),
        "posterior_fallbacks": int(agent.cumulative_posterior_fallbacks),
    }


def aggregate_search_diagnostics(games: list[dict[str, Any]]) -> dict[str, Any]:
    """Panel-level roll-up from ``games_detail`` / Macondo row dicts."""
    decisions = 0
    cap_hits = 0
    rollout_ms = 0.0
    d2_full = 0
    d2_fb = 0
    exact_solves = 0
    exact_nodes = 0
    exact_seconds = 0.0
    posterior_updates = 0
    posterior_particles = 0
    posterior_ess = 0.0
    posterior_seconds = 0.0
    posterior_fallbacks = 0
    games_with = 0
    for row in games:
        if row.get("search_decisions") is None:
            continue
        games_with += 1
        decisions += int(row["search_decisions"])
        cap_hits += int(row.get("depth2_cap_hits", 0))
        rollout_ms += float(row.get("search_rollout_elapsed_ms", 0.0))
        d2_full += int(row.get("depth2_trials_full", 0))
        d2_fb += int(row.get("depth2_trials_fallback_depth1", 0))
        exact_solves += int(row.get("exact_endgame_solves", 0))
        exact_nodes += int(row.get("exact_endgame_nodes", 0))
        exact_seconds += float(row.get("exact_endgame_seconds", 0.0))
        posterior_updates += int(row.get("posterior_updates", 0))
        posterior_particles += int(row.get("posterior_particles", 0))
        posterior_ess += float(row.get("posterior_effective_sample_size_sum", 0.0))
        posterior_seconds += float(row.get("posterior_sampling_seconds", 0.0))
        posterior_fallbacks += int(row.get("posterior_fallbacks", 0))
    if games_with == 0:
        return {}
    return {
        "games_with_search_diagnostics": games_with,
        "search_decisions_total": decisions,
        "depth2_cap_hits_total": cap_hits,
        "depth2_cap_hit_fraction": round(cap_hits / decisions, 4) if decisions else None,
        "depth2_trials_full_total": d2_full,
        "depth2_trials_fallback_depth1_total": d2_fb,
        "search_rollout_elapsed_ms_total": round(rollout_ms, 3),
        "mean_search_ms_per_decision": round(rollout_ms / decisions, 3) if decisions else None,
        "exact_endgame_solves_total": exact_solves,
        "exact_endgame_nodes_total": exact_nodes,
        "exact_endgame_seconds_total": round(exact_seconds, 6),
        "posterior_updates_total": posterior_updates,
        "posterior_particles_total": posterior_particles,
        "posterior_effective_sample_size_sum": round(posterior_ess, 4),
        "posterior_sampling_seconds_total": round(posterior_seconds, 6),
        "posterior_fallbacks_total": posterior_fallbacks,
    }
