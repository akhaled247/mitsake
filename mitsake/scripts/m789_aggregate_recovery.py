"""Transparent recovery for M789 aggregation after a frozen schema-key mismatch."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import scipy.stats

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
DATA = EXP / "M-789_data"
OUT = EXP / "M-789_aggregate.json"
SEEDS = tuple(range(20297456, 20297461))
ARMS = ("game_time_fixed", "game_time_bank")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def interval(values: list[float]) -> dict:
    n = len(values)
    mean = sum(values) / n
    if n < 2:
        return {"n_clusters": n, "mean": mean, "ci95": [None, None]}
    se = scipy.stats.sem(values)
    half = float(scipy.stats.t.ppf(0.975, n - 1) * se)
    return {"n_clusters": n, "mean": mean, "ci95": [mean - half, mean + half]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", required=True)
    args = parser.parse_args()
    if OUT.exists():
        raise SystemExit(f"refusing to overwrite one-shot aggregate: {OUT}")
    progress_path = EXP / "M-789_collection_progress.jsonl"
    progress = [json.loads(line) for line in progress_path.read_text(encoding="utf-8").splitlines() if line]
    valid_seeds = {
        row["seed"] for row in progress
        if row.get("status") == "INTEGRITY_PASS" and row.get("integrity_only") is True
    }
    if valid_seeds != set(SEEDS):
        raise SystemExit(f"complete valid seed panel required; got {sorted(valid_seeds)}")

    clusters: list[dict] = []
    arm_samples = {arm: [] for arm in ARMS}
    for seed in SEEDS:
        cluster_dir = DATA / str(seed)
        cluster_path = cluster_dir / "process_record.json"
        cluster = json.loads(cluster_path.read_text(encoding="utf-8"))
        if cluster.get("status") != "INTEGRITY_PASS" or not cluster.get("cross_arm_initial_state_pairing_valid"):
            raise SystemExit(f"cluster integrity failure: {seed}")
        arm_rows = {}
        for arm in ARMS:
            arm_dir = cluster_dir / arm
            process = json.loads((arm_dir / "process_record.json").read_text(encoding="utf-8"))
            panel_path = arm_dir / "panel.json"
            panel = json.loads(panel_path.read_text(encoding="utf-8"))
            if process.get("status") != "INTEGRITY_PASS" or len(panel.get("games_detail", [])) != 2:
                raise SystemExit(f"arm integrity/data failure: {seed}/{arm}")
            rows = panel["games_detail"]
            if {row.get("index") for row in rows} != {0, 1}:
                raise SystemExit(f"seat-swap game rows missing: {seed}/{arm}")
            if len({row.get("pairing_key") for row in rows}) != 1 or {row.get("agent_a_starts") for row in rows} != {True, False}:
                raise SystemExit(f"seat-swap pairing invalid: {seed}/{arm}")
            arm_mean = sum(float(row["spread_search"]) for row in rows) / 2
            wall = sum(
                sum(float(ms) for ms in row["full_decision_wall_ms_by_decision"]) / 1000.0
                for row in rows
            )
            cpu = float(process["mitsake_process_cpu_seconds"])
            arm_samples[arm].append({
                "seed": seed, "mean_spread": arm_mean, "game_spreads": [row["spread_search"] for row in rows],
                "mitsake_wall_seconds": wall, "mitsake_process_cpu_seconds": cpu,
                "macondo_helper_cpu_seconds": float(process["macondo_helper_cpu_seconds"]),
                "panel_sha256": sha256(panel_path),
                "process_record_sha256": sha256(arm_dir / "process_record.json"),
            })
            arm_rows[arm] = arm_samples[arm][-1]
        clusters.append({
            "seed": seed,
            "spread_delta_bank_minus_fixed": arm_rows[ARMS[1]]["mean_spread"] - arm_rows[ARMS[0]]["mean_spread"],
            "wall_ratio_bank_over_fixed": arm_rows[ARMS[1]]["mitsake_wall_seconds"] / arm_rows[ARMS[0]]["mitsake_wall_seconds"],
            "cpu_ratio_bank_over_fixed": arm_rows[ARMS[1]]["mitsake_process_cpu_seconds"] / arm_rows[ARMS[0]]["mitsake_process_cpu_seconds"],
            "arms": arm_rows,
        })

    deltas = [row["spread_delta_bank_minus_fixed"] for row in clusters]
    wall_ratios = [row["wall_ratio_bank_over_fixed"] for row in clusters]
    cpu_ratios = [row["cpu_ratio_bank_over_fixed"] for row in clusters]
    all_treatment_games = [score for sample in arm_samples[ARMS[1]] for score in sample["game_spreads"]]
    treatment_mean = sum(all_treatment_games) / len(all_treatment_games)
    aggregate = {
        "experiment_id": "M-789", "analysis_version": 1,
        "source": "complete integrity-passed five-seed paired screen",
        "seed_order": list(SEEDS), "cluster_count": len(clusters), "game_count_per_arm": 10,
        "arms": arm_samples, "clusters": clusters,
        "primary_strength": {
            "paired_spread_delta": interval(deltas),
            "treatment_absolute_mean_spread": treatment_mean,
            "treatment_game_spreads": all_treatment_games,
            "crushed_gate_mean_spread_le_minus40": treatment_mean <= -40,
            "advancement_strength_gate": interval(deltas)["ci95"][0] is not None
                and interval(deltas)["ci95"][0] > 0 and interval(deltas)["mean"] >= 8
                and treatment_mean > -40,
        },
        "primary_resources": {
            "wall_ratio_bank_over_fixed": interval(wall_ratios),
            "process_cpu_ratio_bank_over_fixed": interval(cpu_ratios),
            "no_higher_wall_point_estimate": sum(wall_ratios) / len(wall_ratios) <= 1,
            "no_higher_cpu_point_estimate": sum(cpu_ratios) / len(cpu_ratios) <= 1,
        },
        "interpretation": "screen only; does not promote or change champion/defaults",
        "progress_sha256": sha256(progress_path),
    }
    OUT.write_text(json.dumps(aggregate, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "experiment_id": "M-789", "aggregate": str(OUT),
        "paired_delta": aggregate["primary_strength"]["paired_spread_delta"],
        "wall_ratio": aggregate["primary_resources"]["wall_ratio_bank_over_fixed"],
        "cpu_ratio": aggregate["primary_resources"]["process_cpu_ratio_bank_over_fixed"],
        "advancement_strength_gate": aggregate["primary_strength"]["advancement_strength_gate"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

