from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
PROGRESS = EXP / "M1279_teacher_root_terminal_transfer_progress.jsonl"
RESULT = EXP / "M1279_teacher_root_terminal_transfer.json"
M1277 = EXP / "M1277_macondo_model_root_transfer.json"
OUTPUT = EXP / "M1279_teacher_root_terminal_transfer_audit.json"
NCLUSTERS, NWORLDS, BOOTSTRAPS = 8, 32, 20_000
SEED = 127909073


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def flat_result(result: dict) -> dict[tuple, dict]:
    flat = {}
    for row in result["rows"]:
        for policy, games in row["games"].items():
            for game in games:
                key = (int(row["cluster"]), int(game["world_index"]), policy, game["root_candidate"])
                if key in flat:
                    raise RuntimeError(f"duplicate result game {key}")
                flat[key] = game
    return flat


def metrics(games: dict[tuple, dict], policy: str, seed: int) -> dict:
    per_cluster_mp, per_cluster_spread = [], []
    for cluster in sorted({key[0] for key in games}):
        mp, spread = [], []
        for world in range(NWORLDS):
            model = games[(cluster, world, policy, "model")]
            equity = games[(cluster, world, policy, "equity")]
            mp.append(float(model["match_points"]) - float(equity["match_points"]))
            spread.append(int(model["spread_actor_minus_opponent"]) - int(equity["spread_actor_minus_opponent"]))
        per_cluster_mp.append(mp)
        per_cluster_spread.append(spread)
    rng = random.Random(seed)
    b_mp, b_spread = [], []
    for _ in range(BOOTSTRAPS):
        clusters = [rng.randrange(NCLUSTERS) for _ in range(NCLUSTERS)]
        sample_mp, sample_spread = [], []
        for cluster_index in clusters:
            worlds = [rng.randrange(NWORLDS) for _ in range(NWORLDS)]
            sample_mp.append(statistics.fmean(per_cluster_mp[cluster_index][w] for w in worlds))
            sample_spread.append(statistics.fmean(per_cluster_spread[cluster_index][w] for w in worlds))
        b_mp.append(statistics.fmean(sample_mp))
        b_spread.append(statistics.fmean(sample_spread))
    b_mp.sort()
    b_spread.sort()
    return {
        "mean_model_minus_equity_match_points": statistics.mean(statistics.mean(x) for x in per_cluster_mp),
        "hierarchical_cluster_world_bootstrap_95_ci": [b_mp[int(.025 * (BOOTSTRAPS - 1))], b_mp[int(.975 * (BOOTSTRAPS - 1))]],
        "mean_model_minus_equity_spread": statistics.mean(statistics.mean(x) for x in per_cluster_spread),
        "spread_hierarchical_bootstrap_95_ci": [b_spread[int(.025 * (BOOTSTRAPS - 1))], b_spread[int(.975 * (BOOTSTRAPS - 1))]],
        "worlds": NWORLDS,
    }


def close(a, b) -> bool:
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return math.isclose(a, b, rel_tol=0.0, abs_tol=1e-12)
    return a == b


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing to overwrite {OUTPUT}")
    result = json.loads(RESULT.read_text(encoding="utf-8-sig"))
    m1277 = json.loads(M1277.read_text(encoding="utf-8-sig"))
    with PROGRESS.open(encoding="utf-8") as stream:
        progress_rows = [json.loads(line) for line in stream if line.strip()]
    progress, output = {}, flat_result(result)
    for game in progress_rows:
        key = (int(game["cluster"]), int(game["world_index"]), game["policy"], game["root_candidate"])
        if key in progress:
            raise RuntimeError(f"duplicate progress game {key}")
        progress[key] = game
    expected = NCLUSTERS * NWORLDS * 2 * 2
    if len(progress) != expected or progress.keys() != output.keys():
        raise RuntimeError(f"incomplete or mismatched durable progress: {len(progress)}/{expected}")
    prior_seed_files = list(EXP.glob("M1279_teacher_root_terminal_transfer_partial_*.jsonl"))
    prior_seed_files += list(EXP.glob("M1279_teacher_root_terminal_transfer_invalid_attempt*_progress.jsonl"))
    prior_seeds = set()
    for path in prior_seed_files:
        prior_seeds.update(int(json.loads(line)["assignment_seed"])
                           for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    current_seeds = {int(game["assignment_seed"]) for game in progress.values()}
    if prior_seeds & current_seeds:
        raise RuntimeError(f"retired world assignments were reused: {len(prior_seeds & current_seeds)}")
    for key, game in progress.items():
        if game != output[key]:
            raise RuntimeError(f"progress/result payload mismatch at {key}")
        if not game["terminal"] or game["turns_after_root"] > 120 or game["turns_after_root"] <= 0:
            raise RuntimeError(f"nonterminal or invalid-length game at {key}")
        expected_outcome = "W" if game["spread_actor_minus_opponent"] > 0 else "D" if game["spread_actor_minus_opponent"] == 0 else "L"
        expected_mp = 1.0 if expected_outcome == "W" else .5 if expected_outcome == "D" else 0.0
        if game["outcome"] != expected_outcome or game["match_points"] != expected_mp:
            raise RuntimeError(f"terminal WDL mismatch at {key}")
        trace = game["public_action_trace"]
        if not trace or not trace[0].get("root") or trace[0]["action"] != game["root_action"]:
            raise RuntimeError(f"root action trace mismatch at {key}")
        if any(bool(row.get("root")) for row in trace[1:]):
            raise RuntimeError(f"multiple root markers at {key}")
    for cluster in sorted({key[0] for key in progress}):
        for world in range(NWORLDS):
            ids = {progress[(cluster, world, policy, root)]["world_id"]
                   for policy in ("max_score", "depth1_search") for root in ("equity", "model")}
            seeds = {progress[(cluster, world, policy, root)]["assignment_seed"]
                     for policy in ("max_score", "depth1_search") for root in ("equity", "model")}
            if len(ids) != 1 or len(seeds) != 1:
                raise RuntimeError(f"world pairing mismatch at {(cluster, world)}")
    primary = metrics(progress, "depth1_search", SEED ^ 0x1111)
    secondary = metrics(progress, "max_score", SEED ^ 0x2222)
    frozen_compute = statistics.mean(float(row["model_decision_compute_ms"]) for row in m1277["rows"])
    checks = {
        "primary_depth1_search": close(primary, result["metrics"]["primary_depth1_search"]),
        "secondary_max_score": close(secondary, result["metrics"]["secondary_max_score"]),
        "model_compute_mean_ms": math.isclose(frozen_compute, result["metrics"]["model_root_compute_mean_ms"], abs_tol=1e-12),
        "registered_gate": (primary["mean_model_minus_equity_match_points"] > 0
                            and primary["hierarchical_cluster_world_bootstrap_95_ci"][0] > 0),
        "registered_gate_matches_result": result["metrics"]["registered_primary_gate_pass"] == (
            primary["mean_model_minus_equity_match_points"] > 0
            and primary["hierarchical_cluster_world_bootstrap_95_ci"][0] > 0
        ),
    }
    if not all(checks.values()):
        raise RuntimeError(f"independent audit mismatch: {checks}")
    audit = {
        "experiment": "M1279", "status": "AUDIT_PASS",
        "progress_sha256": sha(PROGRESS), "result_sha256": sha(RESULT), "frozen_model_screen_sha256": sha(M1277),
        "progress_records": len(progress), "expected_records": expected,
        "checks": checks, "independent_primary_metrics": primary,
        "independent_secondary_metrics": secondary,
        "registered_primary_gate_pass": result["metrics"]["registered_primary_gate_pass"],
    }
    with OUTPUT.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(audit, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(audit, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
