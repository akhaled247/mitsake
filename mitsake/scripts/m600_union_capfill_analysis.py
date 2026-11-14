from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = set(range(20270303, 20270308))
ARMS = {"control": "equity_score_union", "treatment": "equity_score_union_capfill"}


def main() -> None:
    frozen = json.loads((EXP / "M-600_implementation_freeze.json").read_text(encoding="utf-8"))
    hash_failures = []
    for item in frozen["files"]:
        data = (ROOT / item["path"]).read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            hash_failures.append(item["path"])
    panels = {}
    checks = {}
    terms = ("error", "failed", "failure", "timeout", "panic", "traceback", "illegal", "invalid move", "court mismatch")
    for arm, pool in ARMS.items():
        panel = json.loads((EXP / f"M-600_{arm}_panel.json").read_text(encoding="utf-8"))
        games = panel.get("games_detail", [])
        log = (EXP / f"M-600_{arm}_panel.log").read_text(encoding="utf-8", errors="replace").lower()
        log_matches = {term: log.count(term) for term in terms}
        seeds = [int(game["seed"]) for game in games]
        court = (
            panel.get("search_rollout_depth") == 2
            and panel.get("search_rollout_depth_ms_cap") == 1200
            and panel.get("candidates") == 12 and panel.get("trials") == 8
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
        )
        checks[arm] = {
            "five_games": panel.get("games") == 5 and panel.get("scheduled_games") == 5,
            "exact_seeds": len(games) == 5 and set(seeds) == SEEDS,
            "terminal": all(not g["truncated"] and g["end_reason"] == "playout" for g in games),
            "no_truncations": panel.get("truncated_games") == 0,
            "candidate_pool": panel.get("search_candidate_pool") == pool,
            "exact_ex182_settings": court,
            "pinned_simming": panel.get("opponent_bot") == "macondo-simming"
            and panel.get("opponent_version") == "v0.13.9+NWL23.kwg+cgp-bot",
            "no_total_deadline": panel.get("search_total_decision_deadline_ms") is None,
            "no_reserve": panel.get("search_decision_deadline_reserve_ms") == 0,
            "no_cooperative_override": panel.get("search_cooperative_movegen_deadline") is False,
            "clean_log": not any(log_matches.values()),
        }
        panels[arm] = panel
        checks[arm]["log_matches"] = log_matches
        checks[arm]["seeds"] = seeds
        checks[arm]["pass"] = all(value for key, value in checks[arm].items() if key not in ("log_matches", "seeds", "pass"))
    wall = sum(float(panel["total_wall_seconds"]) for panel in panels.values())
    valid = not hash_failures and wall <= 7200 and all(c["pass"] for c in checks.values())
    audit = {
        "experiment_id": "M-600", "frozen_hash_failures": hash_failures,
        "arms": checks, "combined_panel_wall_seconds": wall,
        "combined_wall_cap_seconds": 7200, "integrity_passed": bool(valid),
        "outcome_analysis_permitted": bool(valid),
    }
    (EXP / "M-600_integrity_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not valid:
        raise SystemExit("M600 integrity failed; outcomes withheld")

    summaries = {}
    paired = {}
    by_seed = {arm: {int(g["seed"]): g for g in p["games_detail"]} for arm, p in panels.items()}
    for seed in sorted(SEEDS):
        paired[seed] = float(by_seed["treatment"][seed]["spread_search"]) - float(by_seed["control"][seed]["spread_search"])
    for arm, panel in panels.items():
        games = panel["games_detail"]
        decisions = sum(int(g["search_decisions"]) for g in games)
        full_trials = sum(int(g["depth2_trials_full"]) for g in games)
        rollout_ms = sum(float(g["search_rollout_elapsed_ms"]) for g in games)
        records = [r for g in games for r in g.get("depth2_decision_budget_records", [])]
        ranges, telemetry_errors = [], []
        fallbacks = 0
        for ix, record in enumerate(records):
            visits = [int(v) for v in record.get("candidate_visits", [])]
            fallback = int(record.get("fallback_calls", 0))
            fallbacks += fallback
            if not visits or int(record.get("root_count", -1)) != len(visits):
                telemetry_errors.append({"record": ix, "reason": "root_count_vector_mismatch"})
            if sum(visits) != int(record.get("completed_full_calls", -1)) + fallback:
                telemetry_errors.append({"record": ix, "reason": "visit_accounting_mismatch"})
            if fallback > 1 or (fallback and not record.get("cap_hit", False)):
                telemetry_errors.append({"record": ix, "reason": "unregistered_fallback"})
            if visits:
                ranges.append(max(visits) - min(visits))
        native = [float(x) for g in games for x in g.get("native_search_call_ms_by_decision", [])]
        full_wall = [float(x) for g in games for x in g.get("full_decision_wall_ms_by_decision", [])]
        summaries[arm] = {
            "games": len(games), "wins": panel["wins"], "draws": panel["draws"], "losses": panel["losses"],
            "mean_spread": panel["mean_spread"], "spread_ci95": panel["spread_ci95"],
            "search_decisions": decisions, "depth2_trials_full": full_trials,
            "full_trials_per_decision": full_trials / decisions if decisions else None,
            "rollout_elapsed_ms": rollout_ms,
            "rollout_ms_per_decision": rollout_ms / decisions if decisions else None,
            "native_call_ms_mean": statistics.mean(native) if native else None,
            "native_call_ms_max": max(native) if native else None,
            "full_decision_wall_ms_max": max(full_wall) if full_wall else None,
            "budget_records": len(records), "median_root_visit_range": statistics.median(ranges) if ranges else None,
            "max_root_visit_range": max(ranges) if ranges else None,
            "capfill_fallback_calls": fallbacks, "telemetry_errors": telemetry_errors,
        }
    c, t = summaries["control"], summaries["treatment"]
    trial_ratio = t["full_trials_per_decision"] / c["full_trials_per_decision"] if c["full_trials_per_decision"] else None
    time_ratio = t["rollout_ms_per_decision"] / c["rollout_ms_per_decision"] if c["rollout_ms_per_decision"] else None
    telemetry_clean = not any(s["telemetry_errors"] for s in summaries.values())
    mechanism = {
        "full_trials_at_least_20pct_higher": trial_ratio is not None and trial_ratio >= 1.20,
        "rollout_elapsed_at_least_15pct_higher": time_ratio is not None and time_ratio >= 1.15,
        "treatment_median_root_range_at_most_1": t["median_root_visit_range"] is not None and t["median_root_visit_range"] <= 1,
        "telemetry_accounting_clean": telemetry_clean,
        "full_trial_rate_ratio": trial_ratio, "rollout_time_rate_ratio": time_ratio,
    }
    harmful = all(value < 0 for value in paired.values()) and statistics.mean(paired.values()) <= -40
    out = {
        "experiment_id": "M-600", "integrity_passed": True, "arm_summaries": summaries,
        "paired_differences_treatment_minus_control": paired,
        "paired_mean_descriptive_only": statistics.mean(paired.values()),
        "all_five_losses_and_mean_at_most_minus_40": harmful,
        "mechanism_gates": mechanism,
        "classification": "mechanism gates pass" if all(mechanism.values()) else "mechanism gates fail",
        "strength_inference": False, "default_change_authorized": False,
    }
    (EXP / "M-600_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity": "PASS", "mechanism_gates": mechanism, "harmful_screen": harmful}, indent=2))


if __name__ == "__main__":
    main()
