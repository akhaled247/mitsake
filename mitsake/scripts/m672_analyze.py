"""Integrity-first M672 screen/confirmation analysis."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-672_implementation_freeze.json"
SEEDS = {"screen": (20296153, 5), "confirm": (20296158, 20)}
TCRIT_DF19 = 2.093024054
ERROR_WORDS = ("error", "failed", "failure", "timeout", "panic", "traceback")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_sources() -> list[str]:
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if freeze.get("experiment") != "M672":
        return ["wrong or missing M672 freeze"]
    bad = []
    for item in freeze.get("files", []):
        path = REPO / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"] or sha(path) != item["sha256"]:
            bad.append(item["path"])
    return bad


def config_checks(data: dict, arm: str, expected_seeds: set[int]) -> dict[str, bool]:
    expected = {
        "control": ("equity", 6, 4, 1),
        "treatment": ("equity4_score8_budget96", 12, 8, 2),
    }[arm]
    games = data.get("games_detail", [])
    seeds = [int(g["seed"]) for g in games]
    return {
        "game_count": data.get("games") == len(expected_seeds) and data.get("scheduled_games") == len(expected_seeds),
        "experiment_id": data.get("experiment_id", "").startswith("M-672_"),
        "seed_coverage": len(seeds) == len(expected_seeds) and set(seeds) == expected_seeds and len(seeds) == len(set(seeds)),
        "terminal_games": all(not g.get("truncated", True) and g.get("end_reason") == "playout" for g in games),
        "panel_not_truncated": data.get("truncated_games") == 0,
        "arm_config": (data.get("search_candidate_pool"), data.get("candidates"), data.get("trials"), data.get("search_rollout_depth")) == expected,
        "common_clock": data.get("search_rollout_depth_ms_cap") == 1200.0,
        "search_settings": data.get("search_reply_eval") == "max_score" and data.get("search_rollout_utility") == "legacy" and data.get("search_exact_endgame_tile_threshold") == 6,
        "hidden_info_and_policy": data.get("search_opponent_rack_model") == "uniform" and data.get("search_depth2_objective") == "spread" and data.get("search_depth2_transition") == "legacy" and data.get("search_depth2_rack_sampling") == "uniform" and data.get("search_depth2_allocator") == "uniform" and data.get("search_clock_policy") == "flat",
        "score_guard": data.get("search_reject_score_sacrifice_override") is True,
        "no_added_deadline": data.get("search_total_decision_deadline_ms") is None and data.get("search_decision_deadline_reserve_ms") == 0.0 and data.get("search_cooperative_movegen_deadline") is False,
        "opponent": data.get("opponent_version") == "v0.13.9+NWL23.kwg+cgp-bot" and data.get("opponent_bot") == "macondo-simming",
    }


def load_integrity(stage: str) -> tuple[dict, dict, dict]:
    bad = verify_sources()
    if bad:
        raise RuntimeError(f"M672 source freeze mismatch: {bad}")
    base_seed, count = SEEDS[stage]
    expected = set(range(base_seed, base_seed + count))
    results, panels, arm_checks = {}, {}, {}
    run_path = EXP / f"M-672_{stage}_run_manifest.json"
    run = json.loads(run_path.read_text(encoding="utf-8"))
    missing = []
    for arm in ("control", "treatment"):
        prefix = f"M-672_{stage}_{arm}"
        panel_path = EXP / f"{prefix}_panel.json"
        console_path = EXP / f"{prefix}_console.log"
        turn_path = EXP / f"{prefix}_turns.jsonl"
        if not panel_path.is_file() or not console_path.is_file() or not turn_path.is_file():
            missing.extend(str(path.name) for path in (panel_path, console_path, turn_path) if not path.is_file())
            continue
        data = json.loads(panel_path.read_text(encoding="utf-8"))
        console = console_path.read_text(encoding="utf-8", errors="replace").lower()
        err_counts = {word: console.count(word) for word in ERROR_WORDS}
        checks = config_checks(data, arm, expected)
        checks["run_return_code"] = any(x.get("arm") == arm and x.get("return_code") == 0 for x in run.get("arms", []))
        checks["turn_log_present"] = turn_path.is_file() and turn_path.stat().st_size > 0
        checks["clean_console"] = not any(err_counts.values())
        arm_checks[arm] = {"checks": checks, "console_error_matches": err_counts, "passed": all(checks.values())}
        results[arm] = data
        panels[arm] = {"panel_sha256": sha(panel_path), "turns_sha256": sha(turn_path), "console_sha256": sha(console_path)}
    if missing:
        return ({"experiment": "M672", "stage": stage, "sources_verified": True,
                 "integrity_passed": False, "missing_artifacts": sorted(missing),
                 "run_manifest_valid": False}, {}, run)
    combined_wall = float(run.get("combined_wall_seconds", math.inf))
    wall_cap = 7200 if stage == "screen" else 14400
    run_valid = (run.get("stage") == stage and run.get("wall_cap_seconds") == wall_cap
                 and run.get("completed") is True
                 and [x.get("arm") for x in run.get("arms", [])] == ["control", "treatment"]
                 and all(x.get("return_code") == 0 for x in run.get("arms", [])))
    integrity = run_valid and combined_wall <= wall_cap and all(v["passed"] for v in arm_checks.values())
    audit = {"experiment": "M672", "stage": stage, "sources_verified": True, "arms": arm_checks,
             "combined_wall_seconds": combined_wall, "combined_wall_cap_seconds": wall_cap,
             "run_manifest_valid": run_valid,
             "integrity_passed": integrity, "panel_hashes": panels}
    return audit, results, run


def analyze(stage: str) -> None:
    audit, panels, run = load_integrity(stage)
    audit_path = EXP / f"M-672_{stage}_integrity_audit.json"
    audit_path.write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
    if not audit["integrity_passed"]:
        raise SystemExit(f"M672 {stage} integrity failed; outcomes not scored")
    maps = {arm: {int(g["seed"]): g for g in data["games_detail"]} for arm, data in panels.items()}
    seeds = sorted(maps["control"])
    differences = [float(maps["treatment"][s]["spread_search"]) - float(maps["control"][s]["spread_search"]) for s in seeds]
    mean = statistics.mean(differences)
    out = {
        "experiment": "M672", "stage": stage, "integrity_passed": True,
        "paired_mean_treatment_minus_champion": mean,
        "positive_pairs": sum(x > 0 for x in differences), "negative_pairs": sum(x < 0 for x in differences),
        "ties": sum(x == 0 for x in differences), "per_seed": {str(s): x for s, x in zip(seeds, differences)},
        "panel_metrics": {arm: {k: panels[arm].get(k) for k in ("mean_spread", "spread_ci95", "wins", "draws", "losses", "mean_search_ms_per_decision", "search_diagnostics")} for arm in panels},
        "actual_combined_wall_seconds": run["combined_wall_seconds"], "champion_change_authorized": False,
        "panel_hashes": audit["panel_hashes"],
    }
    if stage == "screen":
        futility = screen_futility_stop(differences)
        out["futility_stop"] = futility
        out["confirmation_authorized"] = not futility
        result_path = EXP / "M-672_screen_results.json"
        result_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        activation = {"experiment": "M672", "confirmation_authorized": not futility,
                      "futility_stop": futility, "screen_sha256": sha(result_path)}
        (EXP / "M-672_screen_activation.json").write_text(json.dumps(activation, indent=2) + "\n", encoding="utf-8")
    else:
        sd = statistics.stdev(differences)
        half = TCRIT_DF19 * sd / math.sqrt(len(differences))
        ci = [mean - half, mean + half]
        supported = mean >= 8.0 and ci[0] > 0.0
        against = ci[1] < 0.0
        out["paired_t_95_ci_df19"] = ci
        out["relative_adoption_gate_passed"] = supported
        out["classification"] = "supports adoption review" if supported else ("evidence against tested implementation" if against else "inconclusive")
        (EXP / "M-672_confirmation_results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"stage": stage, "integrity": "PASS", "mean_delta": mean,
                      "confirmation_authorized": out.get("confirmation_authorized"),
                      "classification": out.get("classification")}, indent=2))


def screen_futility_stop(differences: list[float]) -> bool:
    """Registered screen futility rule; not a strength or adoption test."""
    return len(differences) == 5 and all(value < 0.0 for value in differences) and statistics.mean(differences) <= -40.0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("screen", "confirm"))
    args = parser.parse_args()
    analyze(args.stage)


if __name__ == "__main__":
    main()
