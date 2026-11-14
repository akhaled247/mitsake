from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = set(range(20270278, 20270298))
T_CRIT_DF19 = 2.093024054
ARMS = {"control": "equity_score_union", "treatment": "equity4_score8_capfill"}


def _hash_failures(frozen: dict[str, object]) -> list[str]:
    failures = []
    for item in frozen["files"]:
        data = (ROOT / item["path"]).read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            failures.append(item["path"])
    return failures


def _load_arm(arm: str, pool: str) -> tuple[dict[str, object], dict[str, object]]:
    panel = json.loads((EXP / f"M-598_{arm}_panel.json").read_text(encoding="utf-8"))
    games = panel.get("games_detail", [])
    log = (EXP / f"M-598_{arm}_panel.log").read_text(encoding="utf-8", errors="replace").lower()
    terms = ("error", "failed", "failure", "timeout", "panic", "traceback", "illegal", "invalid move", "court mismatch")
    log_matches = {term: log.count(term) for term in terms}
    seed_list = [int(game["seed"]) for game in games]
    checks = {
        "20_games_scheduled": panel.get("games") == 20 and panel.get("scheduled_games") == 20,
        "exact_seed_coverage": len(games) == 20 and set(seed_list) == SEEDS,
        "all_games_terminal": all(not game["truncated"] and game["end_reason"] == "playout" for game in games),
        "no_truncated_games": panel.get("truncated_games") == 0,
        "candidate_pool": panel.get("search_candidate_pool") == pool,
        "rollout_cap_1200": panel.get("search_rollout_depth_ms_cap") == 1200,
        "no_total_decision_deadline": panel.get("search_total_decision_deadline_ms") is None,
        "no_reserve": panel.get("search_decision_deadline_reserve_ms") == 0,
        "no_cooperative_override": panel.get("search_cooperative_movegen_deadline") is False,
        "exact_ex182_settings": (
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
        "pinned_macondo": panel.get("opponent_version") == "v0.13.9+NWL23.kwg+cgp-bot",
        "clean_log": not any(log_matches.values()),
    }
    return panel, {
        "checks": checks,
        "log_matches": log_matches,
        "seeds": seed_list,
        "pass": all(checks.values()),
    }


def _arm_summary(panel: dict[str, object]) -> dict[str, object]:
    games = panel["games_detail"]
    decisions = sum(int(game["search_decisions"]) for game in games)
    full_trials = sum(int(game["depth2_trials_full"]) for game in games)
    rollout_ms = sum(float(game["search_rollout_elapsed_ms"]) for game in games)
    native_calls = [float(value) for game in games for value in game.get("native_search_call_ms_by_decision", [])]
    full_wall = [float(value) for game in games for value in game.get("full_decision_wall_ms_by_decision", [])]
    records = [record for game in games for record in game.get("depth2_decision_budget_records", [])]
    visit_ranges = []
    telemetry_errors = []
    for index, record in enumerate(records):
        visits = [int(value) for value in record.get("candidate_visits", [])]
        if int(record.get("root_count", -1)) != len(visits) or not visits:
            telemetry_errors.append({"record": index, "reason": "root_count_vector_mismatch"})
        if sum(visits) != int(record.get("completed_full_calls", -1)) + int(record.get("fallback_calls", -1)):
            telemetry_errors.append({"record": index, "reason": "visit_accounting_mismatch"})
        if visits:
            visit_ranges.append(max(visits) - min(visits))
    return {
        "games": len(games),
        "wins": int(panel["wins"]),
        "draws": int(panel["draws"]),
        "losses": int(panel["losses"]),
        "mean_spread": float(panel["mean_spread"]),
        "spread_ci95": panel["spread_ci95"],
        "per_seed_spread": {str(int(game["seed"])): float(game["spread_search"]) for game in games},
        "search_decisions": decisions,
        "depth2_trials_full": full_trials,
        "full_trials_per_search_decision": full_trials / decisions if decisions else None,
        "search_rollout_elapsed_ms": rollout_ms,
        "mean_search_ms_per_decision": rollout_ms / decisions if decisions else None,
        "native_search_call_ms_mean": statistics.mean(native_calls) if native_calls else None,
        "native_search_call_ms_max": max(native_calls) if native_calls else None,
        "native_calls_over_1200ms": sum(value > 1200 for value in native_calls),
        "full_decision_wall_ms_mean": statistics.mean(full_wall) if full_wall else None,
        "full_decision_wall_ms_max": max(full_wall) if full_wall else None,
        "full_decisions_over_1200ms": sum(value > 1200 for value in full_wall),
        "budget_records": len(records),
        "median_root_visit_range": statistics.median(visit_ranges) if visit_ranges else None,
        "max_root_visit_range": max(visit_ranges) if visit_ranges else None,
        "capfill_fallback_calls": sum(int(record.get("fallback_calls", 0)) for record in records),
        "telemetry_errors": telemetry_errors,
        "panel_wall_seconds": float(panel["total_wall_seconds"]),
    }


def main() -> None:
    frozen = json.loads((EXP / "M-598_implementation_freeze.json").read_text(encoding="utf-8"))
    hashes = _hash_failures(frozen)
    panels: dict[str, dict[str, object]] = {}
    integrity: dict[str, dict[str, object]] = {}
    for arm, pool in ARMS.items():
        panels[arm], integrity[arm] = _load_arm(arm, pool)
    wall = sum(float(panel["total_wall_seconds"]) for panel in panels.values())
    summaries = {arm: _arm_summary(panel) for arm, panel in panels.items()}
    telemetry_clean = all(not summary["telemetry_errors"] for summary in summaries.values())
    valid = not hashes and wall <= 14400 and all(result["pass"] for result in integrity.values()) and telemetry_clean
    audit = {
        "experiment_id": "M-598",
        "frozen_hash_failures": hashes,
        "arms": integrity,
        "telemetry_accounting_clean": telemetry_clean,
        "combined_panel_wall_seconds": wall,
        "combined_wall_cap_seconds": 14400,
        "integrity_passed": bool(valid),
        "outcome_analysis_permitted": bool(valid),
    }
    (EXP / "M-598_integrity_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not valid:
        raise SystemExit("M598 integrity gate failed; strength analysis withheld")

    by_seed = {
        arm: {int(game["seed"]): game for game in panel["games_detail"]}
        for arm, panel in panels.items()
    }
    deltas = {
        seed: float(by_seed["treatment"][seed]["spread_search"])
        - float(by_seed["control"][seed]["spread_search"])
        for seed in sorted(SEEDS)
    }
    mean_delta = statistics.mean(deltas.values())
    sd_delta = statistics.stdev(deltas.values())
    half = T_CRIT_DF19 * sd_delta / math.sqrt(len(deltas))
    paired_ci = [mean_delta - half, mean_delta + half]
    relative_supported = mean_delta >= 8 and paired_ci[0] > 0
    relative_against = paired_ci[1] < 0
    treatment = summaries["treatment"]
    absolute_pass = float(treatment["mean_spread"]) >= 8 and float(treatment["spread_ci95"][0]) > 0
    out = {
        "experiment_id": "M-598",
        "integrity_passed": True,
        "arm_summaries": summaries,
        "paired_differences_treatment_minus_control": {str(seed): value for seed, value in deltas.items()},
        "paired_primary": {
            "mean": mean_delta,
            "t95_df19": paired_ci,
            "positive_pairs": sum(value > 0 for value in deltas.values()),
            "negative_pairs": sum(value < 0 for value in deltas.values()),
            "ties": sum(value == 0 for value in deltas.values()),
            "supports_relative_adoption_evidence": relative_supported,
            "evidence_against_candidate": relative_against,
            "classification": "adoption evidence" if relative_supported else ("evidence against" if relative_against else "inconclusive"),
        },
        "candidate_absolute_rung_gate": {
            "mean_at_least_8_and_ci_lower_gt_zero": absolute_pass,
            "mean_spread": treatment["mean_spread"],
            "spread_ci95": treatment["spread_ci95"],
        },
        "adoption_review_eligible": bool(relative_supported and absolute_pass),
        "champion_change_authorized": False,
        "pooling_with_prior_blocks": False,
    }
    (EXP / "M-598_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity": "PASS", "paired_primary": out["paired_primary"], "absolute_rung_gate": absolute_pass}, indent=2))


if __name__ == "__main__":
    main()
