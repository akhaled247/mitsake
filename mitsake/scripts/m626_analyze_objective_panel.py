"""Verify both frozen M626 panels before computing the paired-spread gate."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
MANIFEST = EXP / "M-626_collection_manifest.json"
FREEZE = EXP / "M-626_implementation_freeze.json"
OUT = EXP / "M-626_objective_analysis.json"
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


def load_panel(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M626 objective analysis")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    if manifest.get("status") != "COMPLETE" or len(manifest.get("arms", [])) != 2:
        raise SystemExit("both M626 collection arms must finish before analysis")
    hash_mismatches = [
        item["path"] for item in freeze["frozen_files"]
        if digest(ROOT / item["path"]) != item["sha256"]
    ]
    if hash_mismatches:
        raise SystemExit(f"frozen input hash mismatch: {hash_mismatches}")

    arms = {item["arm"]: item for item in manifest["arms"]}
    if set(arms) != {"A_spread", "B_empirical_win"}:
        raise SystemExit("completed manifest does not contain exactly the registered arms")
    artifact_mismatches = []
    for arm in arms.values():
        for key, hash_key in (("panel", "panel_sha256"), ("turns", "turns_sha256"), ("log", "log_sha256")):
            path = ROOT / arm[key]
            if not path.is_file() or digest(path) != arm[hash_key]:
                artifact_mismatches.append(f"{arm['arm']}:{key}")
    if artifact_mismatches:
        raise SystemExit(f"post-collection artifact hash mismatch: {artifact_mismatches}")
    a = load_panel(arms["A_spread"]["panel"])
    b = load_panel(arms["B_empirical_win"]["panel"])
    integrity = []
    for label, panel, expected_objective in (
        ("A_spread", a, "spread"),
        ("B_empirical_win", b, "empirical_win_prob"),
    ):
        games = panel.get("games_detail", [])
        seeds = [int(game["seed"]) for game in games]
        if (panel.get("scheduled_games") != 100 or len(games) != 100
                or panel.get("truncated_games", 0) != 0
                or any(game.get("truncated") for game in games)
                or seeds != list(range(20270573, 20270673))):
            integrity.append(f"{label}:game_or_seed_integrity")
        if panel.get("search_depth2_objective") != expected_objective:
            integrity.append(f"{label}:wrong_objective")
        if panel.get("opponent_version") != "v0.13.9+NWL23.kwg+cgp-bot":
            integrity.append(f"{label}:opponent_version")
        if panel.get("turn_telemetry_includes_search_rack"):
            integrity.append(f"{label}:search_rack_telemetry_enabled")
    for field in COURT_FIELDS:
        expected_a = "spread" if field == "search_depth2_objective" else a.get(field)
        expected_b = "empirical_win_prob" if field == "search_depth2_objective" else b.get(field)
        if field == "search_depth2_objective":
            if expected_a != "spread" or expected_b != "empirical_win_prob":
                integrity.append("objective_arm_mismatch")
        elif expected_a != expected_b:
            integrity.append(f"court_mismatch:{field}")
    turn_integrity = []
    turn_seeds = []
    for label, arm in arms.items():
        turns_path = ROOT / arm["turns"]
        rows = [json.loads(line) for line in turns_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        by_game = {}
        for row in rows:
            by_game.setdefault(int(row["game_index"]), []).append(row)
        seeds = sorted({int(row["seed"]) for row in rows})
        if sorted(by_game) != list(range(100)) or seeds != list(range(20270573, 20270673)):
            turn_integrity.append(f"{label}:turn_seed_or_game_coverage")
        if any(not group[-1].get("game_over") for group in by_game.values()):
            turn_integrity.append(f"{label}:nonterminal_turn_group")
        if any("acting_rack_before" in row for row in rows):
            turn_integrity.append(f"{label}:rack_telemetry_present")
        turn_seeds.append(seeds)
    if turn_seeds[0] != turn_seeds[1]:
        turn_integrity.append("turn_seed_pairs_mismatch")
    integrity.extend(turn_integrity)
    if integrity:
        OUT.write_text(json.dumps({"experiment_id": "M-626", "status": "INVALID_INTEGRITY",
                                   "issues": integrity, "freeze_hash": digest(FREEZE)}, indent=2) + "\n",
                       encoding="utf-8")
        raise SystemExit(f"integrity failed; paired analysis not performed: {integrity}")

    a_games = {int(g["seed"]): g for g in a["games_detail"]}
    b_games = {int(g["seed"]): g for g in b["games_detail"]}
    seeds = sorted(a_games)
    differences = np.asarray([float(b_games[s]["spread_search"]) - float(a_games[s]["spread_search"]) for s in seeds])
    mean = float(np.mean(differences))
    se = float(stats.sem(differences))
    critical99 = float(stats.t.ppf(0.995, df=len(differences) - 1))
    ci99 = [mean - critical99 * se, mean + critical99 * se]
    critical95 = float(stats.t.ppf(0.975, df=len(differences) - 1))
    ci95 = [mean - critical95 * se, mean + critical95 * se]
    supported = mean >= 8.0 and ci99[0] > 0.0
    against = ci99[1] < 0.0
    output = {
        "experiment_id": "M-626",
        "status": "RELATIVE_GATE_PASS_ADOPTION_REVIEW_ONLY" if supported else "EVIDENCE_AGAINST_OBJECTIVE" if against else "RELATIVE_GATE_INCONCLUSIVE",
        "primary": {
            "paired_spread_differences_B_minus_A": [float(x) for x in differences],
            "paired_mean": mean,
            "paired_t_ci99_df99": ci99,
            "paired_t_ci95_df99": ci95,
            "advance_gate_mean_ge_8_and_ci99_lower_gt_0": supported,
        },
        "arms": {
            "A_spread": {"wins": a["wins"], "draws": a["draws"], "losses": a["losses"],
                         "mean_spread": a["mean_spread"], "spread_ci95": a["spread_ci95"],
                         "trials_full": a["search_diagnostics"].get("depth2_trials_full_total"),
                         "cap_hits": a["search_diagnostics"].get("depth2_cap_hits_total"),
                         "panel_wall_seconds": a.get("total_wall_seconds")},
            "B_empirical_win": {"wins": b["wins"], "draws": b["draws"], "losses": b["losses"],
                                "mean_spread": b["mean_spread"], "spread_ci95": b["spread_ci95"],
                                "trials_full": b["search_diagnostics"].get("depth2_trials_full_total"),
                                "cap_hits": b["search_diagnostics"].get("depth2_cap_hits_total"),
                                "panel_wall_seconds": b.get("total_wall_seconds")},
        },
        "integrity": "PASS",
        "freeze_sha256": digest(FREEZE),
        "collection_manifest_sha256": digest(MANIFEST),
        "no_default_or_champion_change": True,
    }
    OUT.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
