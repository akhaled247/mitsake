"""Frozen paired simple-regret analysis for the M690 held-out cohort."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
INPUT = EXP / "M-690_heldout_results.json"
OUT = EXP / "M-690_heldout_analysis.json"
BOOTSTRAPS = 10_000
BOOTSTRAP_SEED = 690690


def percentile_position_ci(differences: list[float]) -> tuple[float, float]:
    if not differences or any(not math.isfinite(value) for value in differences):
        raise ValueError("M690 bootstrap requires finite held-out paired differences")
    rng = random.Random(BOOTSTRAP_SEED)
    n = len(differences)
    means = [sum(differences[rng.randrange(n)] for _ in range(n)) / n
             for _ in range(BOOTSTRAPS)]
    means.sort()
    low_index = math.floor(0.025 * (BOOTSTRAPS - 1))
    high_index = math.ceil(0.975 * (BOOTSTRAPS - 1))
    return means[low_index], means[high_index]


def analyze(result: dict) -> dict:
    if result.get("status") != "HELDOUT_COMPLETE":
        raise RuntimeError("M690 held-out result failed the preregistered data-quality gate")
    rows = result.get("rows", [])
    if len(rows) != 12 or result.get("completed_roots") != 12:
        raise RuntimeError("M690 primary analysis requires all 12 held-out roots")
    differences = []
    disagreements = []
    phase_differences: dict[str, list[float]] = {
        "opening": [], "midgame": [], "low_bag": [],
    }
    for row in rows:
        pssh = float(row["pssh_regret_reference1"])
        ucb = float(row["ucb1_regret_reference1"])
        if not math.isfinite(pssh) or not math.isfinite(ucb):
            raise ValueError("M690 regrets must be finite")
        delta = ucb - pssh
        differences.append(delta)
        phase_differences[row["phase"]].append(delta)
        disagreements.append(row["pssh_selected_index"] != row["ucb1_selected_index"])
    mean = statistics.mean(differences)
    low, high = percentile_position_ci(differences)
    if low > 0 and mean > 0:
        status = "PSSH_LOWER_SIMPLE_REGRET"
    elif high < 0:
        status = "PSSH_EVIDENCE_AGAINST"
    else:
        status = "INCONCLUSIVE"
    payload = {
        "experiment": "M690", "status": status,
        "primary_metric": "mean(UCB1 simple regret - PSSH simple regret) vs reference batch 1",
        "heldout_root_count": len(differences),
        "mean_regret_reduction": mean,
        "position_bootstrap_95_ci": [low, high],
        "bootstrap_replicates": BOOTSTRAPS,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_method": "percentile; resample whole held-out positions; prescribed floor/ceil order-statistic endpoints",
        "per_position_regret_reductions": differences,
        "selection_disagreement_count": sum(disagreements),
        "phase_mean_regret_reduction": {
            phase: statistics.mean(values) for phase, values in phase_differences.items()
        },
        "reference_stable_roots": result["stable_reference_roots"],
        "no_competitive_strength_or_promotion_claim": True,
        "heldout_results_sha256": result["result_sha256"],
    }
    payload["analysis_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return payload


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M690 held-out analysis: {OUT}")
    result = json.loads(INPUT.read_text(encoding="utf-8"))
    payload = analyze(result)
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
