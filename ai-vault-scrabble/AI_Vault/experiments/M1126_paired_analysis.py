"""Frozen paired-cluster analysis for the M1126 Quackle depth-2 panel."""
from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

EXP = Path(__file__).resolve().parent
SEED_START = 20302171
N_CLUSTERS = 40
BOOTSTRAPS = 10_000
BOOTSTRAP_SEED = 1126


def read_arm(prefix: str) -> list[dict]:
    progress = EXP / f"{prefix}_progress.jsonl"
    rows = [json.loads(line) for line in progress.read_text(encoding="utf-8").splitlines() if line]
    if len(rows) != N_CLUSTERS:
        raise ValueError(f"{prefix}: expected {N_CLUSTERS} progress clusters, found {len(rows)}")
    out = []
    for i, row in enumerate(rows):
        expected_seed = SEED_START + i
        if row.get("cluster") != i + 1 or row.get("seed") != expected_seed:
            raise ValueError(f"{prefix}: cluster/seed mismatch at row {i + 1}")
        pair_path = EXP / f"{prefix}_cluster{i + 1:02d}.summary.json"
        pair = json.loads(pair_path.read_text(encoding="utf-8"))
        if pair.get("seed") != expected_seed or len(pair.get("games", [])) != 2:
            raise ValueError(f"{prefix}: pair summary mismatch for seed {expected_seed}")
        for seat, game in enumerate(pair["games"]):
            if game.get("seed") != expected_seed or game.get("seat") != seat:
                raise ValueError(f"{prefix}: game assignment mismatch for seed {expected_seed}")
            if game.get("returncode") != 0 or game.get("audit_status") != "PASS" or not game.get("terminal"):
                raise ValueError(f"{prefix}: game integrity failure for seed {expected_seed}, seat {seat}")
            charged = game["charged_game_wall_ms_by_engine"]
            if max(charged.values()) > 60_000:
                raise ValueError(f"{prefix}: cumulative side clock exceeded for seed {expected_seed}")
        if row.get("spread_by_game") != [g["game_summary"]["mitsake_spread"] for g in pair["games"]]:
            raise ValueError(f"{prefix}: progress does not reconcile to pair summary")
        out.append(pair)
    summary = json.loads((EXP / f"{prefix}_panel_summary.json").read_text(encoding="utf-8"))
    if summary.get("clusters") != N_CLUSTERS or summary.get("games") != 2 * N_CLUSTERS or not summary.get("all_clusters_complete"):
        raise ValueError(f"{prefix}: panel summary incomplete")
    return out


def points(spread: float) -> float:
    return 1.0 if spread > 0 else 0.5 if spread == 0 else 0.0


def ci(values: list[float], rng: random.Random) -> list[float]:
    draws = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(BOOTSTRAPS))
    return [draws[int(.025 * (len(draws) - 1))], draws[int(.975 * (len(draws) - 1))]]


def arm_summary(pairs: list[dict]) -> dict:
    spreads = [s for pair in pairs for s in pair["spread_by_game"]]
    walls = {engine: sum(pair["charged_game_wall_ms_by_engine"][engine] for pair in pairs)
             for engine in ("Mitsake", "Quackle Toronto")}
    return {
        "wins": sum(s > 0 for s in spreads), "draws": sum(s == 0 for s in spreads),
        "losses": sum(s < 0 for s in spreads),
        "match_point_rate": sum(points(s) for s in spreads) / len(spreads),
        "mean_spread": sum(spreads) / len(spreads),
        "charged_game_wall_ms_by_engine": walls,
        "mean_charged_wall_ms_per_game_by_engine": {k: v / len(spreads) for k, v in walls.items()},
    }


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: M1126_paired_analysis.py CONTROL_PREFIX CANDIDATE_PREFIX")
    control = read_arm(sys.argv[1])
    candidate = read_arm(sys.argv[2])
    control_points = [sum(points(x) for x in p["spread_by_game"]) / 2 for p in control]
    candidate_points = [sum(points(x) for x in p["spread_by_game"]) / 2 for p in candidate]
    control_spreads = [sum(p["spread_by_game"]) / 2 for p in control]
    candidate_spreads = [sum(p["spread_by_game"]) / 2 for p in candidate]
    point_delta = [b - a for a, b in zip(control_points, candidate_points)]
    spread_delta = [b - a for a, b in zip(control_spreads, candidate_spreads)]
    rng = random.Random(BOOTSTRAP_SEED)
    result = {
        "experiment": "M1126", "status": "INTEGRITY_PASS_PAIRED_ANALYSIS",
        "seed_start": SEED_START, "clusters": N_CLUSTERS, "games_per_arm": 2 * N_CLUSTERS,
        "bootstrap_resamples": BOOTSTRAPS, "bootstrap_seed": BOOTSTRAP_SEED,
        "control": arm_summary(control), "candidate": arm_summary(candidate),
        "candidate_minus_control": {
            "cluster_match_point_delta_mean": sum(point_delta) / N_CLUSTERS,
            "cluster_match_point_delta_bootstrap_95_ci": ci(point_delta, rng),
            "cluster_spread_delta_mean": sum(spread_delta) / N_CLUSTERS,
            "cluster_spread_delta_bootstrap_95_ci": ci(spread_delta, rng),
        },
        "integrity": {"all_80_games_per_arm_terminal_replayable_and_under_clock": True,
                      "all_40_seed_clusters_paired": True},
        "interpretation": "exploratory external strength comparison; no champion promotion",
    }
    out = EXP / "M1126_paired_results.json"
    with out.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
