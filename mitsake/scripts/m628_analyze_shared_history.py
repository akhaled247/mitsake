"""Frozen seed-cluster summary for M628 discovery and held-out splits."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 628_2026


def percentile(sorted_values: list[float], probability: float) -> float:
    if not sorted_values:
        raise ValueError("percentile needs at least one value")
    index = (len(sorted_values) - 1) * probability
    lower = int(index)
    upper = min(lower + 1, len(sorted_values) - 1)
    fraction = index - lower
    return sorted_values[lower] * (1 - fraction) + sorted_values[upper] * fraction


def analyze(split: str) -> dict:
    input_path = EXPERIMENTS / f"M-628_{split}_results.json"
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    if payload.get("status") != "COMPLETE":
        raise RuntimeError(f"{split} collection is not complete")
    expected = list(range(20270693, 20270713)) if split == "development" else list(range(20270713, 20270733))
    if payload.get("seeds") != expected:
        raise RuntimeError("seed list differs from preregistered split")
    if sorted(row["seed"] for row in payload["rows"]) != expected:
        raise RuntimeError("result rows do not cover the preregistered seed set")

    rows_by_seed = {row["seed"]: row for row in payload["rows"]}
    gaps = []
    divergent_seeds = []
    eligible_seeds = []
    timeout_seeds = []
    row_summaries = []
    for seed in expected:
        row = rows_by_seed[seed]
        analysis = row.get("analysis")
        if analysis is not None and row.get("status") == "ANALYZED":
            gap = float(analysis["clairvoyance_gap"])
            eligible_seeds.append(seed)
            if analysis["distinct_worldwise_best_action_count"] > 1:
                divergent_seeds.append(seed)
        else:
            gap = 0.0
            if "TIMEOUT" in row.get("status", ""):
                timeout_seeds.append(seed)
        gaps.append(gap)
        row_summaries.append(
            {
                "seed": seed,
                "status": row.get("status"),
                "gap": gap,
                "world_count": (analysis or {}).get("world_count"),
                "action_count": (analysis or {}).get("action_count"),
                "distinct_worldwise_best_action_count": (analysis or {}).get(
                    "distinct_worldwise_best_action_count"
                ),
                "elapsed_seconds": row.get("elapsed_seconds"),
            }
        )

    rng = random.Random(BOOTSTRAP_SEED)
    n = len(gaps)
    means = sorted(
        sum(gaps[rng.randrange(n)] for _ in range(n)) / n
        for _ in range(BOOTSTRAP_REPLICATES)
    )
    mean_gap = sum(gaps) / n
    return {
        "experiment_id": "M-628",
        "split": split,
        "status": "ANALYZED",
        "source_results": input_path.name,
        "source_results_sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(),
        "seed_count": n,
        "eligible_group_seed_count": len(eligible_seeds),
        "eligible_group_seeds": eligible_seeds,
        "divergent_best_action_seed_count": len(divergent_seeds),
        "divergent_best_action_seeds": divergent_seeds,
        "timeout_seed_count": len(timeout_seeds),
        "timeout_seeds": timeout_seeds,
        "primary_inference_available": not timeout_seeds,
        "mean_gap_points_zero_filled": mean_gap,
        "seed_cluster_bootstrap": {
            "replicates": BOOTSTRAP_REPLICATES,
            "seed": BOOTSTRAP_SEED,
            "ci95_percentile": [percentile(means, 0.025), percentile(means, 0.975)],
            "ci95_is_primary": not timeout_seeds,
        },
        "rows": row_summaries,
        "interpretation": (
            "No-group seeds contribute zero. Timeout seeds are descriptively zero-filled but "
            "make the primary interval unavailable. This is not a strength estimate."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "heldout"), required=True)
    args = parser.parse_args()
    result = analyze(args.split)
    output = EXPERIMENTS / f"M-628_{args.split}_analysis.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "split": args.split,
                "eligible": result["eligible_group_seed_count"],
                "divergent": result["divergent_best_action_seed_count"],
                "mean_gap": result["mean_gap_points_zero_filled"],
                "ci95": result["seed_cluster_bootstrap"]["ci95_percentile"],
                "timeouts": result["timeout_seed_count"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
