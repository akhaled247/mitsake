from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
ENGINE = ROOT / "mitsake"
sys.path.insert(0, str(ENGINE))
from scripts import m1247_view_generation_audit as replay


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines() if line]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit(stage: str, experiment: str, base_seed: int, clusters: int, smoke_seed: int) -> None:
    smoke = stage == "smoke"
    base, clusters, label = (smoke_seed, 1, "smoke") if smoke else (base_seed, clusters, "main")
    replay.EXPERIMENT_ID = f"{experiment}_{label}"
    replay.BASE_SEED = base
    replay.CLUSTERS = clusters
    replay.GAMES = clusters * 2
    replay.DECISION_LIMIT_MS = 2050.0
    replay.OPPONENT_VERSION = "macondo-zig-v1.0.8+NWL23"
    replay.EXPECTED_WORKERS = 1
    replay.EXPECTED_SIU_MODEL = "macondo-tf"
    panel_path = EXP / f"{experiment}_{label}.panel.json"
    progress_path = EXP / f"{experiment}_{label}.progress.jsonl"
    turns_path = EXP / f"{experiment}_{label}.turns.jsonl"
    panel = json.loads(panel_path.read_text(encoding="utf-8-sig"))
    result = replay.audit_records(panel, read_jsonl(progress_path), read_jsonl(turns_path))
    expected = {
        "candidates": 6,
        "trials": 4,
        "search_rollout_depth": 1,
        "search_total_decision_deadline_ms": 2000.0,
        "search_decision_deadline_reserve_ms": 20.0,
        "search_reply_eval": "max_score",
        "search_rollout_utility": "legacy",
        "search_opponent_rack_model": "uniform",
        "search_exact_endgame_tile_threshold": 6,
        "siu_movetime_ms": 2000,
        "siu_threads": 1,
        "search_workers": 1,
    }
    for key, want in expected.items():
        if panel.get(key) != want:
            result["integrity_errors"].append(f"{key}: expected {want!r}, got {panel.get(key)!r}")
    result["stage"] = "integrity_pass" if not result["integrity_errors"] else "integrity_failed"
    result["input_sha256"] = {p.name: sha(p) for p in (panel_path, progress_path, turns_path)}
    out = EXP / f"{experiment}_{label}_audit.json"
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"stage": result["stage"], "games": result["games_completed"],
                      "turn_events": result["turn_events"], "error_count": len(result["integrity_errors"]),
                      "outcome_fields_excluded": True}))
    if result["stage"] != "integrity_pass":
        raise SystemExit(2)


def analyze(experiment: str, clusters: int, bootstrap_seed: int) -> None:
    audit_path = EXP / f"{experiment}_main_audit.json"
    audit_result = json.loads(audit_path.read_text(encoding="utf-8"))
    if audit_result.get("stage") != "integrity_pass" or audit_result.get("outcome_fields_excluded") is not True:
        raise SystemExit("main blind integrity audit must pass before outcome analysis")
    panel_path = EXP / f"{experiment}_main.panel.json"
    panel = json.loads(panel_path.read_text(encoding="utf-8-sig"))
    rows = panel["games_detail"]
    games = 2 * clusters
    if len(rows) != games:
        raise SystemExit(f"expected exactly {games} audited games")
    by_seed: dict[int, list[float]] = {}
    for row in rows:
        by_seed.setdefault(int(row["seed"]), []).append(float(row["spread_search"]))
    if len(by_seed) != clusters or any(len(v) != 2 for v in by_seed.values()):
        raise SystemExit(f"expected {clusters} seat-swapped clusters with two games each")
    cluster_spread = [statistics.mean(by_seed[s]) for s in sorted(by_seed)]
    cluster_mp = [statistics.mean(1.0 if x > 0 else 0.5 if x == 0 else 0.0
                                 for x in by_seed[s]) for s in sorted(by_seed)]
    rng = random.Random(bootstrap_seed)
    boot_spread: list[float] = []
    boot_mp: list[float] = []
    for _ in range(20_000):
        indices = [rng.randrange(clusters) for _ in range(clusters)]
        boot_spread.append(statistics.mean(cluster_spread[i] for i in indices))
        boot_mp.append(statistics.mean(cluster_mp[i] for i in indices))
    boot_spread.sort()
    boot_mp.sort()
    spread_ci = [boot_spread[499], boot_spread[19499]]
    mp_ci = [boot_mp[499], boot_mp[19499]]
    game_spreads = [float(row["spread_search"]) for row in rows]
    turns = read_jsonl(EXP / f"{experiment}_main.turns.jsonl")
    agents = ("search", "macondo-zig-auto")
    time_summary = {}
    for agent in agents:
        vals = [float(t["decision_elapsed_ms"]) for t in turns if t.get("agent_id") == agent]
        time_summary[agent] = {"decisions": len(vals), "total_ms": sum(vals),
                               "mean_game_total_ms": sum(vals) / games,
                               "mean_decision_ms": statistics.mean(vals), "max_decision_ms": max(vals)}
    mean_mp = statistics.mean(cluster_mp)
    result = {
        "experiment": experiment,
        "stage": "ANALYZED_AFTER_BLIND_AUDIT",
        "opponent": "Macondo Zig v1.0.8 SIU go auto (macondo-tf)",
        "clusters": clusters,
        "games": games,
        "wins": sum(s > 0 for s in game_spreads),
        "draws": sum(s == 0 for s in game_spreads),
        "losses": sum(s < 0 for s in game_spreads),
        "mean_game_spread": statistics.mean(game_spreads),
        "mean_seed_cluster_spread": statistics.mean(cluster_spread),
        "seed_cluster_bootstrap_ci95": spread_ci,
        "mean_cluster_match_points": mean_mp,
        "cluster_match_points_bootstrap_ci95": mp_ci,
        "bootstrap_resamples": 20000,
        "bootstrap_seed": bootstrap_seed,
        "clock_ms": time_summary,
        "max_turn_ms": max(float(t["decision_elapsed_ms"]) for t in turns),
        "clear_registered_bar": mean_mp > 0.5 and mp_ci[0] > 0.5
                                and statistics.mean(game_spreads) >= 8.0 and spread_ci[0] > 0,
        "audit_sha256": sha(audit_path),
    }
    out = EXP / f"{experiment}_summary.json"
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(result, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("audit-smoke", "audit-main", "analyze-main"))
    parser.add_argument("--experiment", default="M1371")
    parser.add_argument("--smoke-seed", type=int, default=20303127)
    parser.add_argument("--base-seed", type=int, default=20303128)
    parser.add_argument("--clusters", type=int, default=20)
    parser.add_argument("--bootstrap-seed", type=int, default=13710001)
    args = parser.parse_args()
    stage = args.stage
    if stage == "audit-smoke":
        audit("smoke", args.experiment, args.base_seed, args.clusters, args.smoke_seed)
    elif stage == "audit-main":
        audit("main", args.experiment, args.base_seed, args.clusters, args.smoke_seed)
    else:
        analyze(args.experiment, args.clusters, args.bootstrap_seed)


if __name__ == "__main__":
    main()
