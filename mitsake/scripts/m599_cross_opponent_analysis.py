from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = set(range(20270298, 20270303))
POOLS = {"control": "equity_score_union", "treatment": "equity4_score8_capfill"}


def main() -> None:
    frozen = json.loads((EXP / "M-599_implementation_freeze.json").read_text(encoding="utf-8"))
    hash_failures = []
    for item in frozen["files"]:
        data = (ROOT / item["path"]).read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            hash_failures.append(item["path"])
    panels = {}
    checks = {}
    terms = ("error", "failed", "failure", "timeout", "panic", "traceback", "illegal", "invalid move", "court mismatch")
    for arm, pool in POOLS.items():
        panel = json.loads((EXP / f"M-599_{arm}_panel.json").read_text(encoding="utf-8"))
        games = panel.get("games_detail", [])
        log = (EXP / f"M-599_{arm}_panel.log").read_text(encoding="utf-8", errors="replace").lower()
        matches = {term: log.count(term) for term in terms}
        seeds = [int(game["seed"]) for game in games]
        court = (
            panel.get("search_rollout_depth") == 2
            and panel.get("search_rollout_depth_ms_cap") == 1200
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
        )
        c = {
            "five_games": panel.get("games") == 5 and panel.get("scheduled_games") == 5,
            "exact_seeds": len(games) == 5 and set(seeds) == SEEDS,
            "terminal": all(not game["truncated"] and game["end_reason"] == "playout" for game in games),
            "no_truncations": panel.get("truncated_games") == 0,
            "candidate_pool": panel.get("search_candidate_pool") == pool,
            "exact_ex182_settings": court,
            "pinned_macondo_level5_prob": panel.get("opponent_bot") == "macondo-level5-prob"
            and panel.get("opponent_version") == "v0.13.9+NWL23.kwg+cgp-bot",
            "no_total_deadline": panel.get("search_total_decision_deadline_ms") is None,
            "no_reserve": panel.get("search_decision_deadline_reserve_ms") == 0,
            "no_cooperative_override": panel.get("search_cooperative_movegen_deadline") is False,
            "clean_log": not any(matches.values()),
        }
        checks[arm] = {"checks": c, "log_matches": matches, "seeds": seeds, "pass": all(c.values())}
        panels[arm] = panel
    wall = sum(float(panel["total_wall_seconds"]) for panel in panels.values())
    valid = not hash_failures and wall <= 7200 and all(result["pass"] for result in checks.values())
    audit = {
        "experiment_id": "M-599",
        "frozen_hash_failures": hash_failures,
        "arms": checks,
        "combined_panel_wall_seconds": wall,
        "combined_wall_cap_seconds": 7200,
        "integrity_passed": bool(valid),
        "outcome_analysis_permitted": bool(valid),
    }
    (EXP / "M-599_integrity_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not valid:
        raise SystemExit("M599 integrity failed; do not interpret outcomes")

    maps = {arm: {int(game["seed"]): game for game in panel["games_detail"]} for arm, panel in panels.items()}
    deltas = {
        seed: float(maps["treatment"][seed]["spread_search"])
        - float(maps["control"][seed]["spread_search"])
        for seed in sorted(SEEDS)
    }
    mean_delta = statistics.mean(deltas.values())
    obvious_harm = all(value < 0 for value in deltas.values()) and mean_delta <= -40
    summary = {}
    for arm, panel in panels.items():
        games = panel["games_detail"]
        decisions = sum(int(game["search_decisions"]) for game in games)
        trials = sum(int(game["depth2_trials_full"]) for game in games)
        elapsed = sum(float(game["search_rollout_elapsed_ms"]) for game in games)
        summary[arm] = {
            "wins": int(panel["wins"]), "draws": int(panel["draws"]), "losses": int(panel["losses"]),
            "mean_spread": float(panel["mean_spread"]), "spread_ci95": panel["spread_ci95"],
            "search_decisions": decisions, "depth2_trials_full": trials,
            "full_trials_per_decision": trials / decisions if decisions else None,
            "mean_rollout_ms_per_decision": elapsed / decisions if decisions else None,
            "panel_wall_seconds": float(panel["total_wall_seconds"]),
            "per_seed_spread": {str(int(game["seed"])): float(game["spread_search"]) for game in games},
        }
    result = {
        "experiment_id": "M-599", "integrity_passed": True,
        "arm_summaries": summary,
        "paired_differences_treatment_minus_control": {str(seed): value for seed, value in deltas.items()},
        "paired_mean_descriptive": mean_delta,
        "paired_positive_negative_ties": [sum(x > 0 for x in deltas.values()), sum(x < 0 for x in deltas.values()), sum(x == 0 for x in deltas.values())],
        "obvious_harm_gate_triggered": obvious_harm,
        "strength_significance_claim": False,
        "champion_change_authorized": False,
    }
    (EXP / "M-599_results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity": "PASS", "paired_mean_descriptive": mean_delta, "obvious_harm": obvious_harm}, indent=2))


if __name__ == "__main__":
    main()
