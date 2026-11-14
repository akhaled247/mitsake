from __future__ import annotations

import hashlib
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SEEDS = set(range(20270328, 20270333))
ARMS = {"control": "max_score", "treatment": "equity_softmax_all"}


def main() -> None:
    frozen = json.loads((EXP / "M-602_implementation_freeze.json").read_text(encoding="utf-8"))
    hash_failures = []
    for item in frozen["files"]:
        data = (ROOT / item["path"]).read_bytes()
        if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
            hash_failures.append(item["path"])
    panels, checks = {}, {}
    terms = ("error", "failed", "failure", "timeout", "panic", "traceback", "illegal", "invalid move", "court mismatch")
    for arm, reply in ARMS.items():
        panel = json.loads((EXP / f"M-602_{arm}_panel.json").read_text(encoding="utf-8"))
        games = panel.get("games_detail", [])
        log = (EXP / f"M-602_{arm}_panel.log").read_text(encoding="utf-8", errors="replace").lower()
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
            and panel.get("search_rollout_utility") == "legacy"
            and panel.get("search_exact_endgame_tile_threshold") == 6
        )
        checks[arm] = {
            "five_games": panel.get("games") == 5 and panel.get("scheduled_games") == 5,
            "exact_seeds": len(games) == 5 and set(seeds) == SEEDS,
            "terminal": all(not g["truncated"] and g["end_reason"] == "playout" for g in games),
            "no_truncations": panel.get("truncated_games") == 0,
            "root_pool_unchanged": panel.get("search_candidate_pool") == "equity_score_union",
            "reply_policy": panel.get("search_reply_eval") == reply,
            "exact_ex182_settings": settings,
            "pinned_simming": panel.get("opponent_bot") == "macondo-simming"
            and panel.get("opponent_version") == "v0.13.9+NWL23.kwg+cgp-bot",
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
    valid = not hash_failures and wall <= 7200 and all(c["pass"] for c in checks.values())
    audit = {"experiment_id": "M-602", "frozen_hash_failures": hash_failures, "arms": checks,
             "combined_panel_wall_seconds": wall, "combined_wall_cap_seconds": 7200,
             "integrity_passed": bool(valid), "outcome_analysis_permitted": bool(valid)}
    (EXP / "M-602_integrity_audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not valid:
        raise SystemExit("M602 integrity failed; outcomes withheld")

    games = {arm: {int(g["seed"]): g for g in p["games_detail"]} for arm, p in panels.items()}
    paired = {seed: float(games["treatment"][seed]["spread_search"]) - float(games["control"][seed]["spread_search"]) for seed in sorted(SEEDS)}
    summaries = {}
    for arm, panel in panels.items():
        rows = panel["games_detail"]
        decisions = sum(int(g["search_decisions"]) for g in rows)
        calls = [float(x) for g in rows for x in g.get("native_search_call_ms_by_decision", [])]
        full_wall = [float(x) for g in rows for x in g.get("full_decision_wall_ms_by_decision", [])]
        summaries[arm] = {
            "wins": panel["wins"], "draws": panel["draws"], "losses": panel["losses"],
            "mean_spread": panel["mean_spread"], "spread_ci95": panel["spread_ci95"],
            "search_decisions": decisions,
            "full_depth2_trials": sum(int(g["depth2_trials_full"]) for g in rows),
            "full_trials_per_decision": sum(int(g["depth2_trials_full"]) for g in rows) / decisions if decisions else None,
            "rollout_ms_per_decision": sum(float(g["search_rollout_elapsed_ms"]) for g in rows) / decisions if decisions else None,
            "native_call_ms_mean": statistics.mean(calls) if calls else None,
            "native_call_ms_max": max(calls) if calls else None,
            "full_decision_wall_ms_max": max(full_wall) if full_wall else None,
            "exact_endgame_solves": sum(int(g.get("exact_endgame_solves", 0)) for g in rows),
            "exact_endgame_nodes": sum(int(g.get("exact_endgame_nodes", 0)) for g in rows),
            "exact_endgame_seconds": sum(float(g.get("exact_endgame_seconds", 0)) for g in rows),
        }
    harmful = all(v < 0 for v in paired.values()) and statistics.mean(paired.values()) <= -40
    out = {
        "experiment_id": "M-602", "integrity_passed": True, "arm_summaries": summaries,
        "paired_differences_treatment_minus_control": paired,
        "paired_mean_descriptive_only": statistics.mean(paired.values()),
        "all_five_losses_and_mean_at_most_minus_40": harmful,
        "classification": "obvious harm" if harmful else "descriptive screen; harm stop not triggered",
        "strength_inference": False, "default_change_authorized": False,
    }
    (EXP / "M-602_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity": "PASS", "paired_mean_descriptive_only": out["paired_mean_descriptive_only"], "harmful_screen": harmful}, indent=2))


if __name__ == "__main__":
    main()
