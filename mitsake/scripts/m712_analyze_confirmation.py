"""Verify and analyze M712's complete conditional confirmation panel."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import stats

import m630_analyze_margin_cvar_panel as common

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MANIFEST = EXP / "M-712_confirmation_collection_manifest.json"
FREEZE = EXP / "M-712_confirmation_freeze.json"
SCREEN_ANALYSIS = EXP / "M-631_screen_analysis.json"
OUTPUT = EXP / "M-712_confirmation_analysis.json"
SEEDS = list(range(20296618, 20296628))
GAMES = 10


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_path(value: str) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def main() -> None:
    if OUTPUT.exists():
        raise SystemExit("refusing to overwrite M-712_confirmation_analysis.json")
    if not all(path.is_file() for path in (MANIFEST, FREEZE, SCREEN_ANALYSIS)):
        raise SystemExit("M712 confirmation manifest/freeze and qualifying screen are required")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    screen = json.loads(SCREEN_ANALYSIS.read_text(encoding="utf-8"))
    if screen.get("status") != "PASS_SCREEN_CONTINUE" or screen.get("integrity") != "PASS":
        raise SystemExit("M712 confirmation is not authorized by the frozen screen gates")
    if manifest.get("status") != "COMPLETE" or len(manifest.get("arms", [])) != 2:
        raise SystemExit("both M712 confirmation arms must complete before analysis")
    if (frozen.get("status") != "FROZEN_PRE_COLLECTION" or frozen.get("stage") != "fresh_confirmation"
            or frozen.get("macondo_helper_timeout_seconds") != 12):
        raise SystemExit("M712 confirmation freeze mismatch")
    if frozen.get("prior_screen_analysis_sha256") != digest(SCREEN_ANALYSIS):
        raise SystemExit("prior screen analysis differs from M712 freeze")
    if frozen.get("prior_screen_manifest_sha256") != digest(EXP / "M-631_screen_collection_manifest.json"):
        raise SystemExit("prior screen manifest differs from M712 freeze")
    mismatches = [item["path"] for item in frozen["frozen_files"]
                  if digest(frozen_path(item["path"])) != item["sha256"]]
    if mismatches:
        raise SystemExit(f"frozen input hashes differ: {mismatches}")
    arms = {item["arm"]: item for item in manifest["arms"]}
    if set(arms) != {"A_spread", "B_margin_cvar25"}:
        raise SystemExit("manifest must contain exactly the two registered arms")
    for label, arm in arms.items():
        for path_key, hash_key in (("panel", "panel_sha256"), ("turns", "turns_sha256"), ("log", "log_sha256")):
            artifact = frozen_path(arm[path_key])
            if not artifact.is_file() or digest(artifact) != arm[hash_key]:
                raise SystemExit(f"artifact integrity failed: {label}:{path_key}")

    panels = {label: json.loads(frozen_path(arm["panel"]).read_text(encoding="utf-8"))
              for label, arm in arms.items()}
    issues: list[str] = []
    objectives = {"A_spread": "spread", "B_margin_cvar25": "margin_cvar25"}
    for label, panel in panels.items():
        games = panel.get("games_detail", [])
        seeds = [int(game["seed"]) for game in games]
        if (panel.get("scheduled_games") != GAMES or len(games) != GAMES or seeds != SEEDS
                or panel.get("truncated_games", 0) != 0 or any(g.get("truncated") for g in games)):
            issues.append(f"{label}:game_seed_or_truncation_integrity")
        if panel.get("search_depth2_objective") != objectives[label]:
            issues.append(f"{label}:objective")
        if panel.get("opponent_version") != "v0.13.9+NWL23.kwg+cgp-bot" or panel.get("opponent_bot") != "macondo-simming":
            issues.append(f"{label}:opponent")
        if panel.get("turn_telemetry_includes_search_rack"):
            issues.append(f"{label}:private_rack_telemetry")
        if any(not game.get("end_reason") for game in games):
            issues.append(f"{label}:terminal_reason")
    for field in common.COURT_FIELDS:
        if field != "search_depth2_objective" and panels["A_spread"].get(field) != panels["B_margin_cvar25"].get(field):
            issues.append(f"court:{field}")
    for label, arm in arms.items():
        rows = [json.loads(line) for line in frozen_path(arm["turns"]).read_text(encoding="utf-8").splitlines() if line.strip()]
        groups: dict[int, list[dict]] = {}
        for row in rows:
            groups.setdefault(int(row["game_index"]), []).append(row)
        if sorted(groups) != list(range(GAMES)):
            issues.append(f"{label}:turn_game_coverage")
        if sorted({int(row["seed"]) for row in rows}) != SEEDS:
            issues.append(f"{label}:turn_seed_coverage")
        for game_index, game_rows in groups.items():
            game_rows.sort(key=lambda row: int(row["turn_index"]))
            if [int(row["turn_index"]) for row in game_rows] != list(range(len(game_rows))):
                issues.append(f"{label}:turn_gap:{game_index}")
            if not game_rows[-1].get("game_over"):
                issues.append(f"{label}:nonterminal:{game_index}")
            if any("acting_rack_before" in row or "search_rack" in row for row in game_rows):
                issues.append(f"{label}:private_rack:{game_index}")
    if issues:
        OUTPUT.write_text(json.dumps({"experiment_id": "M-712", "stage": "confirmation",
                                      "status": "INVALID_INTEGRITY", "issues": issues,
                                      "freeze_sha256": digest(FREEZE), "manifest_sha256": digest(MANIFEST)},
                                     indent=2) + "\n", encoding="utf-8")
        raise SystemExit(f"integrity failed; no paired analysis: {issues}")

    summaries = {label: common.arm_summary(panel) for label, panel in panels.items()}
    spreads = {label: {int(game["seed"]): float(game["spread_search"]) for game in panel["games_detail"]}
               for label, panel in panels.items()}
    differences = np.asarray([spreads["B_margin_cvar25"][seed] - spreads["A_spread"][seed] for seed in SEEDS])
    mean_delta = float(differences.mean())
    ci = stats.t.interval(0.95, df=len(differences)-1, loc=mean_delta, scale=float(stats.sem(differences)))
    control, treatment = summaries["A_spread"], summaries["B_margin_cvar25"]
    trial_diff = abs(treatment["mean_full_trials_per_decision"]-control["mean_full_trials_per_decision"]) / max(control["mean_full_trials_per_decision"], 1e-12)
    control_ms, treatment_ms = control["mean_search_ms_per_decision"], treatment["mean_search_ms_per_decision"]
    time_diff = (abs(float(treatment_ms)-float(control_ms))/max(float(control_ms),1e-12)
                 if control_ms is not None and treatment_ms is not None else float("inf"))
    matched = trial_diff <= .05 and time_diff <= .05
    if not matched:
        status = "COMPUTE_MISMATCHED"
    elif mean_delta >= 8.0 and float(ci[0]) > 0.0:
        status = "RELATIVE_GATE_PASS"
    elif float(ci[1]) < 0.0:
        status = "EVIDENCE_AGAINST_TREATMENT"
    else:
        status = "RELATIVE_GATE_INCONCLUSIVE"
    output = {
        "experiment_id": "M-712", "stage": "confirmation", "status": status, "integrity": "PASS",
        "seed_range": SEEDS, "paired_spread_differences_B_minus_A": differences.tolist(),
        "paired_mean_spread_delta": mean_delta, "paired_t_ci95": [float(ci[0]), float(ci[1])],
        "relative_compute": {"full_trials_relative_difference": trial_diff,
                             "mean_search_ms_control": control_ms, "mean_search_ms_treatment": treatment_ms,
                             "mean_search_ms_relative_difference": time_diff, "matched_within_5_percent": matched},
        "arms": summaries, "freeze_sha256": digest(FREEZE),
        "manifest_sha256": digest(MANIFEST), "no_default_champion_or_official_rung_change": True,
    }
    OUTPUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"experiment_id": "M-712", "status": status,
                      "paired_mean": mean_delta, "paired_ci95": output["paired_t_ci95"],
                      "compute_matched": matched}, indent=2))


if __name__ == "__main__":
    main()
