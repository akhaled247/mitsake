from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = set(range(20270273, 20270278))
ARMS = {
    "control": "equity_score_union",
    "fixed96": "equity4_score8_budget96",
    "capfill": "equity4_score8_capfill",
}


def _verify_hashes(frozen: dict[str, object]) -> list[str]:
    failures = []
    for item in frozen["files"]:
        data = (ROOT / item["path"]).read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            failures.append(item["path"])
    return failures


def _panel_checks(arm: str, pool: str) -> tuple[dict[str, object], dict[str, object]]:
    panel = json.loads((EXP / f"M-597_{arm}_panel.json").read_text(encoding="utf-8"))
    games = panel.get("games_detail", [])
    log = (EXP / f"M-597_{arm}_panel.log").read_text(encoding="utf-8", errors="replace").lower()
    error_terms = ("error", "failed", "failure", "timeout", "panic", "traceback")
    error_matches = {term: log.count(term) for term in error_terms}
    seeds = [int(game["seed"]) for game in games]
    checks = {
        "five_scheduled_games": panel.get("games") == 5 and panel.get("scheduled_games") == 5,
        "exact_seed_set": len(games) == 5 and set(seeds) == SEEDS,
        "terminal_games": all(not game["truncated"] and game["end_reason"] == "playout" for game in games),
        "zero_truncations": panel.get("truncated_games") == 0,
        "candidate_pool": panel.get("search_candidate_pool") == pool,
        "official_cap": panel.get("search_rollout_depth_ms_cap") == 1200,
        "no_total_decision_deadline": panel.get("search_total_decision_deadline_ms") is None,
        "no_reserve": panel.get("search_decision_deadline_reserve_ms") == 0,
        "no_cooperative_override": panel.get("search_cooperative_movegen_deadline") is False,
        "court_settings": (
            panel.get("search_rollout_depth") == 2
            and panel.get("candidates") == 12
            and panel.get("trials") == 8
            and panel.get("search_depth2_objective") == "spread"
            and panel.get("search_depth2_transition") == "legacy"
            and panel.get("search_depth2_rack_sampling") == "uniform"
            and panel.get("search_clock_policy") == "flat"
            and panel.get("search_depth2_allocator") == "uniform"
            and panel.get("search_opponent_rack_model") == "uniform"
            and panel.get("search_depth2_inner_eval") == "score"
            and panel.get("search_reply_eval") == "max_score"
            and panel.get("search_rollout_utility") == "legacy"
            and panel.get("search_exact_endgame_tile_threshold") == 6
        ),
        "pinned_opponent": panel.get("opponent_version") == "v0.13.9+NWL23.kwg+cgp-bot",
        "clean_log": not any(error_matches.values()),
    }
    return panel, {
        "checks": checks,
        "error_log_matches": error_matches,
        "seeds": seeds,
        "pass": all(checks.values()),
    }


def _arm_metrics(panel: dict[str, object], arm: str) -> dict[str, object]:
    games = panel["games_detail"]
    decisions = sum(int(game["search_decisions"]) for game in games)
    full_trials = sum(int(game["depth2_trials_full"]) for game in games)
    rollout_ms = sum(float(game["search_rollout_elapsed_ms"]) for game in games)
    budget_records = [record for game in games for record in game.get("depth2_decision_budget_records", [])]
    ranges = []
    accounting_errors = []
    for index, record in enumerate(budget_records):
        visits = [int(value) for value in record.get("candidate_visits", [])]
        if int(record.get("root_count", -1)) != len(visits) or not visits:
            accounting_errors.append({"record": index, "reason": "root_count_vector_mismatch", "root_count": record.get("root_count"), "visits": len(visits)})
        if sum(visits) != int(record.get("completed_full_calls", -1)) + int(record.get("fallback_calls", -1)):
            accounting_errors.append({"record": index, "reason": "visit_trial_accounting_mismatch"})
        fallbacks = int(record.get("fallback_calls", 0))
        if arm == "capfill" and (fallbacks > 1 or (fallbacks == 1 and not record.get("cap_hit"))):
            accounting_errors.append({"record": index, "reason": "unregistered_capfill_fallback", "fallback_calls": fallbacks, "cap_hit": record.get("cap_hit")})
        if visits:
            ranges.append(max(visits) - min(visits))
    return {
        "games": len(games),
        "wins": int(panel["wins"]),
        "draws": int(panel["draws"]),
        "losses": int(panel["losses"]),
        "mean_spread": float(panel["mean_spread"]),
        "spreads_by_seed": {str(int(game["seed"])): float(game["spread_search"]) for game in games},
        "paired_decision_count": decisions,
        "depth2_trials_full": full_trials,
        "full_trials_per_search_decision": full_trials / decisions if decisions else None,
        "search_rollout_elapsed_ms": rollout_ms,
        "mean_search_ms_per_decision": rollout_ms / decisions if decisions else None,
        "budget_records": len(budget_records),
        "eligible_root_records": len(ranges),
        "per_record_visit_range_median": statistics.median(ranges) if ranges else None,
        "per_record_visit_range_max": max(ranges) if ranges else None,
        "per_record_visit_range_le_1_fraction": sum(value <= 1 for value in ranges) / len(ranges) if ranges else None,
        "records_with_range_gt_1": sum(value > 1 for value in ranges),
        "visit_accounting_errors": accounting_errors,
        "total_panel_wall_seconds": float(panel["total_wall_seconds"]),
    }


def main() -> None:
    frozen = json.loads((EXP / "M-597_implementation_freeze.json").read_text(encoding="utf-8"))
    hash_failures = _verify_hashes(frozen)
    panels: dict[str, dict[str, object]] = {}
    arm_integrity: dict[str, dict[str, object]] = {}
    for arm, pool in ARMS.items():
        panel, checks = _panel_checks(arm, pool)
        panels[arm] = panel
        arm_integrity[arm] = checks
    wall_seconds = sum(float(panel["total_wall_seconds"]) for panel in panels.values())
    metrics = {arm: _arm_metrics(panel, arm) for arm, panel in panels.items()}
    accounting_clean = all(not metric["visit_accounting_errors"] for metric in metrics.values())
    valid = (
        not hash_failures
        and wall_seconds <= 7200
        and all(result["pass"] for result in arm_integrity.values())
        and accounting_clean
    )
    audit = {
        "experiment_id": "M-597",
        "analysis_correction": {
            "script": "mitsake/scripts/m597_capfill_ex182_analysis_integrity_correction.py",
            "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "amendment_note": "ai-vault-scrabble/AI_Vault/experiments/M-597_integrity_analysis_correction.md",
            "amendment_note_sha256": hashlib.sha256((EXP / "M-597_integrity_analysis_correction.md").read_bytes()).hexdigest(),
            "reason": "The frozen analyzer equated configured candidate capacity with per-position legal root count and prohibited the single in-flight cap-crossing fallback allowed by preregistration. This correction checks actual root-count/vector agreement and permits at most one accounted fallback on a cap-hit cap-fill decision; it does not change thresholds.",
        },
        "frozen_hash_failures": hash_failures,
        "arms": arm_integrity,
        "combined_panel_wall_seconds": wall_seconds,
        "combined_wall_cap_seconds": 7200,
        "visit_accounting_clean": accounting_clean,
        "integrity_passed": bool(valid),
        "outcome_analysis_permitted": bool(valid),
    }
    (EXP / "M-597_integrity_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not valid:
        raise SystemExit("M597 integrity gate failed; do not interpret outcomes")

    paired: dict[str, dict[str, float]] = {}
    game_maps = {
        arm: {int(game["seed"]): game for game in panel["games_detail"]}
        for arm, panel in panels.items()
    }
    for arm in ARMS:
        if arm == "control":
            continue
        paired[arm] = {
            str(seed): float(game_maps[arm][seed]["spread_search"])
            - float(game_maps["control"][seed]["spread_search"])
            for seed in sorted(SEEDS)
        }

    fixed = metrics["fixed96"]
    capfill = metrics["capfill"]
    trial_gain = capfill["full_trials_per_search_decision"] / fixed["full_trials_per_search_decision"] - 1
    time_gain = capfill["mean_search_ms_per_decision"] / fixed["mean_search_ms_per_decision"] - 1
    mechanism = {
        "trials_per_decision_gain_fraction": trial_gain,
        "trials_gate_20pct_pass": trial_gain >= 0.20,
        "mean_search_time_gain_fraction": time_gain,
        "search_time_gate_15pct_pass": time_gain >= 0.15,
        "median_per_record_visit_range": capfill["per_record_visit_range_median"],
        "visit_balance_gate_median_range_le_1_pass": (
            capfill["per_record_visit_range_median"] is not None
            and capfill["per_record_visit_range_median"] <= 1
        ),
        "all_mechanism_gates_pass": (
            trial_gain >= 0.20
            and time_gain >= 0.15
            and capfill["per_record_visit_range_median"] is not None
            and capfill["per_record_visit_range_median"] <= 1
        ),
    }
    capfill_deltas = list(paired["capfill"].values())
    obvious_harm = all(value < 0 for value in capfill_deltas) and statistics.mean(capfill_deltas) <= -40
    out = {
        "experiment_id": "M-597",
        "analysis_correction": audit["analysis_correction"],
        "integrity_passed": True,
        "metrics_by_arm": metrics,
        "paired_spread_differences_vs_union": paired,
        "descriptive_paired_means_vs_union": {
            arm: statistics.mean(values.values()) for arm, values in paired.items()
        },
        "mechanism": mechanism,
        "obvious_harm_gate_triggered": obvious_harm,
        "branch_advancement_justified": bool(mechanism["all_mechanism_gates_pass"] and not obvious_harm),
        "strength_significance_claim": False,
        "champion_change_authorized": False,
    }
    (EXP / "M-597_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity": "PASS", "mechanism": mechanism, "obvious_harm": obvious_harm}, indent=2))


if __name__ == "__main__":
    main()
