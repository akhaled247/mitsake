#!/usr/bin/env python3
"""Integrity-gated analysis of preregistered M-957 8-trial selection stability."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-957"
N_BLOCKS = 6
BLOCK_SIZE = 8
N_WORLDS = 48
PAIR_COUNT = N_BLOCKS * (N_BLOCKS - 1) // 2
EXPECTED_SEEDS = list(range(20298795, 20298815))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mean_ci(values: list[float]) -> dict:
    n = len(values)
    mean = statistics.mean(values)
    if n < 2:
        return {"n_seed_clusters": n, "mean": mean, "lower_95": None, "upper_95": None}
    se = stats.sem(values)
    q = stats.t.ppf(0.975, n - 1)
    return {
        "n_seed_clusters": n,
        "mean": mean,
        "lower_95": mean - q * se,
        "upper_95": mean + q * se,
    }


def wilson(successes: int, n: int) -> list[float]:
    z = stats.norm.ppf(0.975)
    p = successes / n
    denominator = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return [center - half, center + half]


def block_means(world_values: list[float]) -> list[float]:
    out = []
    for b in range(N_BLOCKS):
        chunk = world_values[b * BLOCK_SIZE : (b + 1) * BLOCK_SIZE]
        out.append(sum(chunk) / BLOCK_SIZE)
    return out


def argmax_stable(values: list[float]) -> int:
    best_i = 0
    best_v = values[0]
    for i, v in enumerate(values):
        if v > best_v:
            best_v = v
            best_i = i
    return best_i


def pairwise_agreement(winners: list[int]) -> float:
    agree = 0
    n = len(winners)
    for i in range(n):
        for j in range(i + 1, n):
            if winners[i] == winners[j]:
                agree += 1
    return agree / (n * (n - 1) / 2)


def spearman_mean(block_vectors: list[list[float]]) -> float:
    k = len(block_vectors[0])
    if k <= 1:
        return 1.0
    rhos = []
    for i in range(N_BLOCKS):
        for j in range(i + 1, N_BLOCKS):
            rho, _ = stats.spearmanr(block_vectors[i], block_vectors[j])
            if rho is None or not math.isfinite(float(rho)):
                const_i = len(set(block_vectors[i])) == 1
                const_j = len(set(block_vectors[j])) == 1
                rho = 1.0 if const_i and const_j else 0.0
            rhos.append(float(rho))
    return statistics.mean(rhos)


def analyze_position(row: dict) -> dict:
    cands = row["candidate_rows"]
    k = len(cands)
    if k < 1:
        raise ValueError("empty support")
    per_cand_worlds = [list(map(float, c["world_values"])) for c in cands]
    per_cand_replies = [list(map(float, c["world_reply_scores"])) for c in cands]
    per_cand_blocks = [block_means(vals) for vals in per_cand_worlds]
    winners = []
    for b in range(N_BLOCKS):
        means = [per_cand_blocks[c][b] for c in range(k)]
        winners.append(argmax_stable(means))
    agreement = pairwise_agreement(winners)
    counts = {}
    for w in winners:
        counts[w] = counts.get(w, 0) + 1
    modal = max(counts.items(), key=lambda kv: (kv[1], -kv[0]))[0]
    modal_freq = counts[modal] / N_BLOCKS
    # half samples: blocks 0-2 vs 3-5
    early = [statistics.mean(per_cand_blocks[c][:3]) for c in range(k)]
    late = [statistics.mean(per_cand_blocks[c][3:]) for c in range(k)]
    sel_early = argmax_stable(early)
    sel_late = argmax_stable(late)
    oracle_late = max(late)
    oracle_early = max(early)
    regret_forward = oracle_late - late[sel_early]
    regret_reverse = oracle_early - early[sel_late]
    crossfit_regret = 0.5 * (regret_forward + regret_reverse)
    full_means = [sum(vals) / N_WORLDS for vals in per_cand_worlds]
    prod_i = int(row["production_selected_index"])
    prod_rank = 1 + sum(1 for i, m in enumerate(full_means) if i != prod_i and m > full_means[prod_i])
    prod_block_frac = sum(1 for w in winners if w == prod_i) / N_BLOCKS
    reply_full = [sum(vals) / N_WORLDS for vals in per_cand_replies]
    block_vectors = [[per_cand_blocks[c][b] for c in range(k)] for b in range(N_BLOCKS)]
    return {
        "seed": row["seed"],
        "pairwise_block_agreement": agreement,
        "all_six_agree": int(len(set(winners)) == 1),
        "modal_frequency": modal_freq,
        "n_distinct_block_winners": len(set(winners)),
        "block_winners": winners,
        "modal_index": modal,
        "crossfit_regret": crossfit_regret,
        "crossfit_regret_forward": regret_forward,
        "crossfit_regret_reverse": regret_reverse,
        "production_48_mean": full_means[prod_i],
        "production_rank_by_48_mean": prod_rank,
        "production_block_selection_fraction": prod_block_frac,
        "production_minus_modal_48_mean": full_means[prod_i] - full_means[modal],
        "spearman_mean_pairwise": spearman_mean(block_vectors),
        "legal_root_count": row["legal_root_count"],
        "production_root_count": row["production_root_count"],
        "reply_cost_production_minus_modal": reply_full[prod_i] - reply_full[modal],
        "elapsed_seconds": row["elapsed_seconds"],
        "completed": row["completed"],
        "block_winner_in_support": True,
    }


def self_test() -> None:
    winners = [0, 0, 0, 1, 1, 2]
    got = pairwise_agreement(winners)
    expected = 4 / 15
    if abs(got - expected) > 1e-12:
        raise SystemExit(f"self-test agreement {got} != {expected}")
    # two candidates, opposite blocks -> regret 1.0 each direction if means differ by 1
    row = {
        "seed": 0,
        "production_selected_index": 0,
        "legal_root_count": 10,
        "production_root_count": 2,
        "elapsed_seconds": 0.1,
        "completed": True,
        "candidate_rows": [
            {"world_values": [1.0] * 24 + [0.0] * 24, "world_reply_scores": [5.0] * 48},
            {"world_values": [0.0] * 24 + [1.0] * 24, "world_reply_scores": [7.0] * 48},
        ],
    }
    parsed = analyze_position(row)
    if abs(parsed["crossfit_regret"] - 1.0) > 1e-12:
        raise SystemExit(f"self-test regret {parsed['crossfit_regret']}")
    if parsed["all_six_agree"] != 0:
        raise SystemExit("self-test expected disagreement")
    print(json.dumps({"self_test": "PASS", "pairwise_fixture": got, "crossfit_regret_fixture": parsed["crossfit_regret"]}))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return

    freeze = json.loads((EXP / "source_freeze.json").read_text())
    raw = json.loads((EXP / "raw_diagnostic.json").read_text())
    errors = []
    if raw["positions_sha256"] != freeze["positions_sha256"]:
        errors.append("position hash mismatch")
    if raw["lexicon_sha256"] != freeze["lexicon_sha256"]:
        errors.append("lexicon hash mismatch")
    if raw["extension_sha256"] != freeze["extension_sha256"]:
        errors.append("extension hash mismatch")
    for name, digest in raw["source_sha256"].items():
        if freeze["source_sha256"].get(name) != digest:
            errors.append(f"source hash mismatch: {name}")
    rows = raw["results"]
    if [int(r["seed"]) for r in rows] != EXPECTED_SEEDS or len(rows) != 20:
        errors.append("seed panel mismatch")
    for row in rows:
        if not row.get("completed"):
            errors.append(f"seed {row['seed']}: incomplete")
        if row.get("cap_hit"):
            errors.append(f"seed {row['seed']}: cap_hit")
        if int(row["production_root_count"]) != len(row["candidate_rows"]):
            errors.append(f"seed {row['seed']}: support count mismatch")
        prod_i = int(row["production_selected_index"])
        if not (0 <= prod_i < len(row["candidate_rows"])):
            errors.append(f"seed {row['seed']}: selected index")
        for cand in row["candidate_rows"]:
            if len(cand["world_values"]) != N_WORLDS or len(cand["world_reply_scores"]) != N_WORLDS:
                errors.append(f"seed {row['seed']}: incomplete world row")
            if any(not math.isfinite(float(v)) for v in cand["world_values"] + cand["world_reply_scores"]):
                errors.append(f"seed {row['seed']}: non-finite diagnostic value")
    if errors:
        result = {"experiment_id": "M-957", "status": "INVALID", "integrity_errors": sorted(set(errors))}
        (EXP / "analysis.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(json.dumps(result, indent=2))
        raise SystemExit(2)

    parsed = [analyze_position(r) for r in rows]
    all_agree = sum(p["all_six_agree"] for p in parsed)
    result = {
        "experiment_id": "M-957",
        "status": "COMPLETE_DIAGNOSTIC",
        "integrity_pass": True,
        "integrity_errors": [],
        "interpretation": (
            "Descriptive position-level 8-trial sampling-stability diagnostic only. "
            "No competitive-strength, keep/revert, or promotion claim. "
            "M948 defined no numeric instability threshold; none is invented here."
        ),
        "primary_pairwise_block_agreement": mean_ci([p["pairwise_block_agreement"] for p in parsed]),
        "all_six_agree": {
            "successes": all_agree,
            "n": len(parsed),
            "rate": all_agree / len(parsed),
            "wilson_95_ci": wilson(all_agree, len(parsed)),
        },
        "modal_frequency": mean_ci([p["modal_frequency"] for p in parsed]),
        "n_distinct_block_winners": mean_ci([float(p["n_distinct_block_winners"]) for p in parsed]),
        "crossfit_regret": mean_ci([p["crossfit_regret"] for p in parsed]),
        "production_48_mean": mean_ci([p["production_48_mean"] for p in parsed]),
        "production_rank_by_48_mean_median": statistics.median([p["production_rank_by_48_mean"] for p in parsed]),
        "production_block_selection_fraction": mean_ci([p["production_block_selection_fraction"] for p in parsed]),
        "production_minus_modal_48_mean": mean_ci([p["production_minus_modal_48_mean"] for p in parsed]),
        "spearman_mean_pairwise": mean_ci([p["spearman_mean_pairwise"] for p in parsed]),
        "legal_root_count_median": statistics.median([p["legal_root_count"] for p in parsed]),
        "legal_root_count_min": min(p["legal_root_count"] for p in parsed),
        "legal_root_count_max": max(p["legal_root_count"] for p in parsed),
        "production_support_count_median": statistics.median([p["production_root_count"] for p in parsed]),
        "production_support_count_min": min(p["production_root_count"] for p in parsed),
        "production_support_count_max": max(p["production_root_count"] for p in parsed),
        "reply_cost_production_minus_modal": mean_ci([p["reply_cost_production_minus_modal"] for p in parsed]),
        "mean_position_elapsed_seconds": statistics.mean([p["elapsed_seconds"] for p in parsed]),
        "block_winner_always_in_production_support": True,
        "positions_sha256": raw["positions_sha256"],
        "raw_diagnostic_sha256": sha(EXP / "raw_diagnostic.json"),
        "source_freeze_sha256": sha(EXP / "source_freeze.json"),
        "analysis_script_sha256": sha(Path(__file__).resolve()),
        "per_seed": parsed,
    }
    (EXP / "analysis.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "integrity_pass": True,
        "primary_pairwise_block_agreement": result["primary_pairwise_block_agreement"],
        "all_six_agree": result["all_six_agree"],
        "crossfit_regret": result["crossfit_regret"],
        "spearman_mean_pairwise": result["spearman_mean_pairwise"],
    }, indent=2))


if __name__ == "__main__":
    main()
