from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = set(range(20270308, 20270328))
ARMS = {"control": "equity_score_union", "treatment": "equity_score_union_capfill"}
T_CRIT_DF19 = 2.093024054


def main() -> None:
    frozen = json.loads((EXP / "M-601_implementation_freeze.json").read_text(encoding="utf-8"))
    hash_failures = []
    for item in frozen["files"]:
        data = (ROOT / item["path"]).read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            hash_failures.append(item["path"])
    panels, checks = {}, {}
    terms = ("error", "failed", "failure", "timeout", "panic", "traceback", "illegal", "invalid move", "court mismatch")
    for arm, pool in ARMS.items():
        panel = json.loads((EXP / f"M-601_{arm}_panel.json").read_text(encoding="utf-8"))
        games = panel.get("games_detail", [])
        log = (EXP / f"M-601_{arm}_panel.log").read_text(encoding="utf-8", errors="replace").lower()
        log_matches = {term: log.count(term) for term in terms}
        seeds = [int(g["seed"]) for g in games]
        settings = (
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
            "20_games_scheduled": panel.get("games") == 20 and panel.get("scheduled_games") == 20,
            "exact_seed_coverage": len(games) == 20 and set(seeds) == SEEDS,
            "terminal": all(not g["truncated"] and g["end_reason"] == "playout" for g in games),
            "no_truncations": panel.get("truncated_games") == 0,
            "candidate_pool": panel.get("search_candidate_pool") == pool,
            "exact_ex182_settings": settings,
            "pinned_macondo": panel.get("opponent_bot") == "macondo-simming" and panel.get("opponent_version") == "v0.13.9+NWL23.kwg+cgp-bot",
            "no_total_deadline": panel.get("search_total_decision_deadline_ms") is None,
            "no_reserve": panel.get("search_decision_deadline_reserve_ms") == 0,
            "no_cooperative_override": panel.get("search_cooperative_movegen_deadline") is False,
            "clean_log": not any(log_matches.values()),
            "log_matches": log_matches,
            "seeds": seeds,
        }
        checks[arm]["pass"] = all(v for k, v in checks[arm].items() if k not in ("log_matches", "seeds", "pass"))
        panels[arm] = panel
    wall = sum(float(p["total_wall_seconds"]) for p in panels.values())
    valid = not hash_failures and wall <= 14400 and all(c["pass"] for c in checks.values())
    audit = {"experiment_id": "M-601", "frozen_hash_failures": hash_failures, "arms": checks,
             "combined_panel_wall_seconds": wall, "combined_wall_cap_seconds": 14400,
             "integrity_passed": bool(valid), "outcome_analysis_permitted": bool(valid)}
    (EXP / "M-601_integrity_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not valid:
        raise SystemExit("M601 integrity failed; paired outcomes withheld")

    games = {arm: {int(g["seed"]): g for g in p["games_detail"]} for arm, p in panels.items()}
    paired = {seed: float(games["treatment"][seed]["spread_search"]) - float(games["control"][seed]["spread_search"]) for seed in sorted(SEEDS)}
    mean = statistics.mean(paired.values())
    sd = statistics.stdev(paired.values())
    half = T_CRIT_DF19 * sd / math.sqrt(len(paired))
    ci = [mean - half, mean + half]
    summaries = {}
    for arm, panel in panels.items():
        rows = panel["games_detail"]
        decisions = sum(int(g["search_decisions"]) for g in rows)
        trials = sum(int(g["depth2_trials_full"]) for g in rows)
        elapsed = sum(float(g["search_rollout_elapsed_ms"]) for g in rows)
        summaries[arm] = {
            "wins": panel["wins"], "draws": panel["draws"], "losses": panel["losses"],
            "mean_spread": panel["mean_spread"], "spread_ci95": panel["spread_ci95"],
            "search_decisions": decisions, "full_depth2_trials": trials,
            "full_trials_per_decision": trials / decisions if decisions else None,
            "rollout_elapsed_ms": elapsed, "rollout_ms_per_decision": elapsed / decisions if decisions else None,
            "exact_endgame_solves": sum(int(g.get("exact_endgame_solves", 0)) for g in rows),
            "exact_endgame_nodes": sum(int(g.get("exact_endgame_nodes", 0)) for g in rows),
            "exact_endgame_seconds": sum(float(g.get("exact_endgame_seconds", 0)) for g in rows),
        }
    relative = mean >= 8 and ci[0] > 0
    against = ci[1] < 0
    out = {
        "experiment_id": "M-601", "integrity_passed": True, "arm_summaries": summaries,
        "paired_differences_treatment_minus_control": paired,
        "paired_primary": {"mean": mean, "t95_df19": ci,
                           "positive_pairs": sum(x > 0 for x in paired.values()),
                           "negative_pairs": sum(x < 0 for x in paired.values()),
                           "ties": sum(x == 0 for x in paired.values()),
                           "supports_registered_relative_evidence": relative,
                           "evidence_against_superiority": against,
                           "classification": "relative evidence" if relative else ("evidence against" if against else "inconclusive")},
        "pooling_with_prior_blocks": False, "strength_inference_scope": "relative EX-182 cohort only",
        "default_change_authorized": False, "champion_change_authorized": False,
    }
    (EXP / "M-601_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity": "PASS", "paired_primary": out["paired_primary"]}, indent=2))


if __name__ == "__main__":
    main()
