"""Verify a complete frozen M630 stage before paired analysis."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
STAGES = {
    "screen": (20270773, 5, "M-630_screen_freeze.json"),
    "confirmation": (20270778, 10, "M-630_confirmation_freeze.json"),
}
COURT_FIELDS = [
    "opponent_version", "opponent_bot", "macondo_bot_code", "macondo_oracle", "lexicon",
    "candidates", "trials", "search_reply_eval", "search_rollout_utility", "search_rollout_depth",
    "search_rollout_depth_ms_cap", "search_exact_endgame_tile_threshold", "search_candidate_pool",
    "search_depth2_transition", "search_depth2_rack_sampling", "search_depth2_objective",
    "search_depth2_allocator", "search_opponent_rack_model", "search_total_decision_deadline_ms",
    "search_decision_deadline_reserve_ms", "search_cooperative_movegen_deadline",
]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_path(path_text: str) -> Path:
    path = Path(path_text)
    return path if path.is_absolute() else ROOT / path


def arm_summary(panel: dict) -> dict:
    games = panel["games_detail"]
    diag = panel.get("search_diagnostics", {})
    decisions = int(diag.get("search_decisions_total", 0))
    full_trials = int(diag.get("depth2_trials_full_total", 0))
    if decisions <= 0:
        raise ValueError("panel contains no instrumented search decisions")
    n = len(games)
    spreads = np.asarray([float(game["spread_search"]) for game in games])
    outcomes = np.asarray([float(game["outcome_a"]) for game in games])
    mean = float(spreads.mean())
    arm_ci = stats.t.interval(0.95, df=n - 1, loc=mean, scale=float(stats.sem(spreads)))
    bands = diag.get("cvar_state_band_decisions", {})
    clear_state_decisions = int(bands.get("lead", 0)) + int(bands.get("deficit", 0))
    active = int(diag.get("cvar_active_decisions", 0))
    activation = active / clear_state_decisions if clear_state_decisions else 0.0
    return {
        "games": n,
        "wins": int(np.sum(outcomes == 1.0)),
        "draws": int(np.sum(outcomes == 0.5)),
        "losses": int(np.sum(outcomes == 0.0)),
        "score_rate": float(outcomes.mean()),
        "mean_spread": mean,
        "spread_ci95_t": [float(arm_ci[0]), float(arm_ci[1])],
        "search_decisions": decisions,
        "mean_full_trials_per_decision": full_trials / decisions,
        "mean_search_ms_per_decision": diag.get("mean_search_ms_per_decision"),
        "cap_hits": int(diag.get("depth2_cap_hits_total", 0)),
        "full_trials": full_trials,
        "fallback_trials": int(diag.get("depth2_trials_fallback_depth1_total", 0)),
        "state_band_decisions": bands,
        "clear_state_decisions": clear_state_decisions,
        "tail_active_decisions": active,
        "tail_activation_fraction_clear_states": activation,
        "lower_tail_active_decisions": int(diag.get("cvar_lower_active_decisions", 0)),
        "upper_tail_active_decisions": int(diag.get("cvar_upper_active_decisions", 0)),
        "candidate_eligible_total": int(diag.get("cvar_eligible_candidates_total", 0)),
        "tail_mean_fallback_decisions": int(diag.get("cvar_mean_fallback_decisions", 0)),
        "candidate_sample_counts": diag.get("cvar_candidate_samples_total", []),
    }


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in STAGES:
        raise SystemExit("usage: m630_analyze_margin_cvar_panel.py screen|confirmation")
    stage = sys.argv[1]
    first_seed, games_per_arm, freeze_name = STAGES[stage]
    last_seed = first_seed + games_per_arm - 1
    manifest_path = EXP / f"M-630_{stage}_collection_manifest.json"
    freeze_path = EXP / freeze_name
    out_path = EXP / f"M-630_{stage}_analysis.json"
    if out_path.exists():
        raise SystemExit(f"refusing to overwrite {out_path.name}")
    if not manifest_path.is_file() or not freeze_path.is_file():
        raise SystemExit("collection manifest and stage freeze are required")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE" or len(manifest.get("arms", [])) != 2:
        raise SystemExit("both collection arms must complete before analysis")
    if freeze.get("status") != "FROZEN_PRE_COLLECTION" or freeze.get("stage") != stage:
        raise SystemExit("stage freeze mismatch")
    frozen_mismatches = [
        item["path"] for item in freeze["frozen_files"]
        if digest(frozen_path(item["path"])) != item["sha256"]
    ]
    if frozen_mismatches:
        raise SystemExit(f"frozen input hash mismatch: {frozen_mismatches}")
    arms = {item["arm"]: item for item in manifest["arms"]}
    if set(arms) != {"A_spread", "B_margin_cvar25"}:
        raise SystemExit("manifest must contain exactly the preregistered arms")
    artifact_mismatches = []
    for label, arm in arms.items():
        for path_key, hash_key in (("panel", "panel_sha256"), ("turns", "turns_sha256"), ("log", "log_sha256")):
            path = frozen_path(arm[path_key])
            if not path.is_file() or digest(path) != arm[hash_key]:
                artifact_mismatches.append(f"{label}:{path_key}")
    if artifact_mismatches:
        raise SystemExit(f"collected artifact hash mismatch: {artifact_mismatches}")

    panels = {
        label: json.loads(frozen_path(arm["panel"]).read_text(encoding="utf-8"))
        for label, arm in arms.items()
    }
    issues: list[str] = []
    expected_seeds = list(range(first_seed, last_seed + 1))
    expected_objectives = {"A_spread": "spread", "B_margin_cvar25": "margin_cvar25"}
    for label, panel in panels.items():
        games = panel.get("games_detail", [])
        seeds = [int(game["seed"]) for game in games]
        if (panel.get("scheduled_games") != games_per_arm or len(games) != games_per_arm
                or seeds != expected_seeds or panel.get("truncated_games", 0) != 0
                or any(game.get("truncated") for game in games)):
            issues.append(f"{label}:game_or_seed_integrity")
        if panel.get("search_depth2_objective") != expected_objectives[label]:
            issues.append(f"{label}:wrong_objective")
        if panel.get("opponent_version") != "v0.13.9+NWL23.kwg+cgp-bot":
            issues.append(f"{label}:opponent_version")
        if panel.get("opponent_bot") != "macondo-simming":
            issues.append(f"{label}:opponent_bot")
        if panel.get("turn_telemetry_includes_search_rack"):
            issues.append(f"{label}:search_rack_telemetry_present")
        if any(not game.get("end_reason") for game in games):
            issues.append(f"{label}:missing_terminal_reason")
    for field in COURT_FIELDS:
        if field == "search_depth2_objective":
            continue
        if panels["A_spread"].get(field) != panels["B_margin_cvar25"].get(field):
            issues.append(f"court_mismatch:{field}")

    turn_groups = {}
    arm_turn_seeds = {}
    for label, arm in arms.items():
        rows = [
            json.loads(line)
            for line in frozen_path(arm["turns"]).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        groups: dict[int, list[dict]] = {}
        for row in rows:
            groups.setdefault(int(row["game_index"]), []).append(row)
        if sorted(groups) != list(range(games_per_arm)):
            issues.append(f"{label}:turn_game_coverage")
        seeds = sorted({int(row["seed"]) for row in rows})
        arm_turn_seeds[label] = seeds
        if seeds != expected_seeds:
            issues.append(f"{label}:turn_seed_coverage")
        for game_index, rows_for_game in groups.items():
            rows_for_game.sort(key=lambda row: int(row["turn_index"]))
            if [int(row["turn_index"]) for row in rows_for_game] != list(range(len(rows_for_game))):
                issues.append(f"{label}:turn_gap:{game_index}")
            if not rows_for_game[-1].get("game_over"):
                issues.append(f"{label}:nonterminal_turns:{game_index}")
            if any("acting_rack_before" in row or "search_rack" in row for row in rows_for_game):
                issues.append(f"{label}:private_rack_telemetry:{game_index}")
        turn_groups[label] = groups
    if arm_turn_seeds.get("A_spread") != arm_turn_seeds.get("B_margin_cvar25"):
        issues.append("paired_turn_seed_mismatch")

    if issues:
        out_path.write_text(
            json.dumps({"experiment_id": "M-630", "stage": stage, "status": "INVALID_INTEGRITY",
                        "issues": issues, "freeze_sha256": digest(freeze_path),
                        "collection_manifest_sha256": digest(manifest_path)}, indent=2) + "\n",
            encoding="utf-8",
        )
        raise SystemExit(f"integrity failed; no paired analysis performed: {issues}")

    summaries = {label: arm_summary(panel) for label, panel in panels.items()}
    control = summaries["A_spread"]
    treatment = summaries["B_margin_cvar25"]
    seed_to_spread = {
        label: {int(game["seed"]): float(game["spread_search"]) for game in panels[label]["games_detail"]}
        for label in panels
    }
    differences = np.asarray([
        seed_to_spread["B_margin_cvar25"][seed] - seed_to_spread["A_spread"][seed]
        for seed in expected_seeds
    ])
    mean_delta = float(differences.mean())
    ci95 = stats.t.interval(0.95, df=len(differences) - 1,
                            loc=mean_delta, scale=float(stats.sem(differences)))
    trials_rel = abs(treatment["mean_full_trials_per_decision"] - control["mean_full_trials_per_decision"]) / max(control["mean_full_trials_per_decision"], 1e-12)
    control_ms = control["mean_search_ms_per_decision"]
    treatment_ms = treatment["mean_search_ms_per_decision"]
    time_rel = (abs(float(treatment_ms) - float(control_ms)) / max(float(control_ms), 1e-12)
                if control_ms is not None and treatment_ms is not None else float("inf"))
    compute_matched = trials_rel <= 0.05 and time_rel <= 0.05
    screen_advance = (
        treatment["mean_spread"] > -40.0
        and treatment["score_rate"] > 0.15
        and treatment["tail_activation_fraction_clear_states"] >= 0.50
        and compute_matched
    )
    if not compute_matched:
        status = "COMPUTE_MISMATCHED"
    elif stage == "screen":
        status = "PASS_SCREEN_CONTINUE" if screen_advance else "STOP_SCREEN"
    elif mean_delta >= 8.0 and float(ci95[0]) > 0.0:
        status = "RELATIVE_GATE_PASS"
    elif float(ci95[1]) < 0.0:
        status = "EVIDENCE_AGAINST_TREATMENT"
    else:
        status = "RELATIVE_GATE_INCONCLUSIVE"

    output = {
        "experiment_id": "M-630",
        "stage": stage,
        "status": status,
        "integrity": "PASS",
        "seed_range": expected_seeds,
        "paired_spread_differences_B_minus_A": [float(value) for value in differences],
        "paired_mean_spread_delta": mean_delta,
        "paired_t_ci95": [float(ci95[0]), float(ci95[1])],
        "relative_compute": {
            "full_trials_per_decision_control": control["mean_full_trials_per_decision"],
            "full_trials_per_decision_treatment": treatment["mean_full_trials_per_decision"],
            "full_trials_relative_difference": trials_rel,
            "mean_search_ms_control": control_ms,
            "mean_search_ms_treatment": treatment_ms,
            "mean_search_ms_relative_difference": time_rel,
            "matched_within_5_percent": compute_matched,
        },
        "arms": summaries,
        "screen_continuation_gate_passed": screen_advance if stage == "screen" else None,
        "freeze_sha256": digest(freeze_path),
        "collection_manifest_sha256": digest(manifest_path),
        "no_default_champion_or_official_rung_change": True,
    }
    out_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-630", "stage": stage, "status": status,
                      "integrity": "PASS", "paired_mean": mean_delta,
                      "paired_ci95": output["paired_t_ci95"], "compute_matched": compute_matched}, indent=2))


if __name__ == "__main__":
    main()
