"""Integrity-first root-cluster analysis for M721 transfer results."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
FREEZE = EXP / "M-721_implementation_freeze.json"
COHORT = EXP / "M-721_target_cohort.json"
RESULTS = EXP / "M-721_target_results.json"
ROWS = EXP / "M-721_target_rows.jsonl"
OUT = EXP / "M-721_target_analysis.json"
BOOTSTRAPS, BOOT_SEED = 10_000, 7210901


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def checked(path: Path, status: str, field: str) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8")); body = dict(doc)
    claimed = body.pop(field, None)
    if doc.get("status") != status or claimed != canonical_sha(body):
        raise RuntimeError(f"M721 {path.name} checksum/status failure")
    return doc


def ci(values: list[float], seed: int) -> list[float]:
    rng = random.Random(seed); n = len(values)
    boot = [sum(values[rng.randrange(n)] for _ in range(n)) / n for _ in range(BOOTSTRAPS)]
    q = np.quantile(np.asarray(boot), [0.025, 0.975], method="linear")
    return [float(q[0]), float(q[1])]


def main() -> None:
    if OUT.exists():
        raise FileExistsError("refusing to overwrite M721 analysis")
    freeze = checked(FREEZE, "FROZEN_PRE_COLLECTION", "freeze_sha256")
    cohort = checked(COHORT, "COHORT_FROZEN", "cohort_sha256")
    result = checked(RESULTS, "COMPLETE", "results_sha256")
    if (result.get("roots_complete") != 20 or len(result.get("roots", [])) != 20
            or cohort.get("root_count") != 20
            or result.get("implementation_freeze_sha256") != sha(FREEZE)
            or result.get("cohort_sha256") != cohort.get("cohort_sha256")):
        raise RuntimeError("M721 result/cohort/freeze linkage failed")
    rows = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line]
    if len(rows) != 20 or rows != result["roots"]:
        raise RuntimeError("M721 stream/final results mismatch")

    cohort_by_seed = {int(row["source_seed"]): row for row in cohort["roots"]}
    primary, secondary = [], []
    seen_worlds, seen_evaluators = set(), set()
    seats, profiles, oracle_matches = {0: 0, 1: 0}, {}, {"pairwise": 0, "ridge": 0, "equity": 0}
    inference, elapsed, calls = [], [], 0
    for row in result["roots"]:
        seed = int(row["source_seed"])
        source = cohort_by_seed.get(seed)
        if source is None or int(source["turn_index"]) != int(row["turn_index"]):
            raise RuntimeError("M721 row does not match public source root")
        if int(row["search_seat"]) != int(source["search_seat"]):
            raise RuntimeError("M721 seat metadata mismatch")
        means = list(map(float, row["reference_candidate_means"]))
        keys = row["candidate_keys"]
        if (len(keys) != 12 or len({json.dumps(k, sort_keys=True) for k in keys}) != 12
                or len(means) != 12 or any(not np.isfinite(x) for x in means)):
            raise RuntimeError("M721 candidate/value shape or finiteness failure")
        if (row["calls"] != 1536 or row["per_action_counts"] != [128] * 12
                or len(row["world_ids"]) != 128 or len(set(row["world_ids"])) != 128
                or len(row["evaluator_ids"]) != 128 or len(set(row["evaluator_ids"])) != 128
                or len(row["world_digests"]) != 128):
            raise RuntimeError("M721 exact call/world integrity failure")
        if seen_worlds.intersection(row["world_ids"]) or seen_evaluators.intersection(row["evaluator_ids"]):
            raise RuntimeError("M721 RNG streams overlap across roots")
        seen_worlds.update(row["world_ids"]); seen_evaluators.update(row["evaluator_ids"])
        oracle = max(range(12), key=lambda i: (means[i], -i))
        if oracle != row["oracle_choice"]:
            raise RuntimeError("M721 oracle choice does not recompute")
        expected_choices = {
            "pairwise": max(range(12), key=lambda i: (row["pairwise_predictions"][i], -i)),
            "ridge": max(range(12), key=lambda i: (row["ridge_predictions"][i], -i)),
            "equity": max(range(12), key=lambda i: (row["equity_scores"][i], -i)),
        }
        for arm, choice in expected_choices.items():
            if choice != row[f"{arm}_choice"]:
                raise RuntimeError(f"M721 {arm} choice does not recompute")
            expected_regret = means[oracle] - means[choice]
            if abs(expected_regret - row[f"{arm}_regret"]) > 1e-9:
                raise RuntimeError(f"M721 {arm} regret does not recompute")
            oracle_matches[arm] += int(choice == oracle)
        primary.append(row["pairwise_regret"] - row["equity_regret"])
        secondary.append(row["pairwise_regret"] - row["ridge_regret"])
        seats[int(row["search_seat"])] += 1
        profiles[row["opponent_profile"]] = profiles.get(row["opponent_profile"], 0) + 1
        inference.append(float(row["inference_ms"])); elapsed.append(float(row["elapsed_seconds"]))
        calls += int(row["calls"])

    primary_ci = ci(primary, BOOT_SEED)
    secondary_ci = ci(secondary, BOOT_SEED + 1)
    primary_mean = float(np.mean(primary)); secondary_mean = float(np.mean(secondary))
    if primary_mean <= -1.0 and primary_ci[1] < 0 and secondary_ci[1] <= 0:
        disposition = "ADVANCE_DIAGNOSTIC"
    elif primary_ci[0] > 0:
        disposition = "EVIDENCE_AGAINST"
    else:
        disposition = "INCONCLUSIVE"
    report = {
        "experiment": "M721", "status": "INTEGRITY_PASS", "disposition": disposition,
        "roots": 20, "total_native_calls": calls,
        "pairwise_minus_equity_regret_mean": primary_mean,
        "pairwise_minus_equity_regret_median": float(np.median(primary)),
        "pairwise_minus_equity_ci95": primary_ci,
        "pairwise_minus_ridge_regret_mean": secondary_mean,
        "pairwise_minus_ridge_ci95": secondary_ci,
        "oracle_match_rates": {name: count / 20 for name, count in oracle_matches.items()},
        "search_seats": seats, "opponent_profiles": profiles,
        "model_inference_p95_ms": float(np.quantile(inference, 0.95)),
        "root_runtime_p95_seconds": float(np.quantile(elapsed, 0.95)),
        "bootstrap_replicates": BOOTSTRAPS, "bootstrap_seed": BOOT_SEED,
        "integrity": {"freeze/cohort/result links": True, "stream parity": True,
                      "exact calls and disjoint RNG streams": True, "finite values": True,
                      "choices and regrets recomputed": True},
    }
    report["analysis_sha256"] = canonical_sha(report)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
