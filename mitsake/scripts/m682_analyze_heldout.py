"""One-shot M682 heldout regret analysis under frozen criteria."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
RESULT = EXP / "M-682_heldout_exact_results.json"
COHORT_FREEZE = EXP / "M-682_cohort_freeze.json"
OUT = EXP / "M-682_heldout_analysis.json"
BOOTSTRAP_SEED = 6826001
BOOTSTRAP_REPS = 20_000


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def as_fraction(value: dict) -> Fraction:
    return Fraction(value["numerator"], value["denominator"])


def atom(value: Fraction) -> dict:
    return {"numerator": value.numerator, "denominator": value.denominator}


def quantile(sorted_values: list[float], probability: float) -> float:
    index = min(len(sorted_values) - 1, max(0, int(probability * len(sorted_values))))
    return sorted_values[index]


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to repeat M682 heldout analysis: {OUT}")
    data = json.loads(RESULT.read_text(encoding="utf-8"))
    if not data.get("complete") or len(data.get("results", [])) != 12:
        raise SystemExit("M682 heldout result file is incomplete")
    statuses = [row["status"] for row in data["results"]]
    exact = [row for row in data["results"] if row["status"] == "EXACT"]
    integrity_failures = sum(status == "INTEGRITY_FAILURE" for status in statuses)
    payload = {
        "experiment": "M682",
        "status": "INFEASIBLE",
        "heldout_result_sha256": digest(RESULT),
        "cohort_freeze_sha256": digest(COHORT_FREEZE),
        "selected_roots": 12,
        "exact_roots": len(exact),
        "resource_cap_roots": sum(status == "RESOURCE_CAP" for status in statuses),
        "integrity_failure_roots": integrity_failures,
        "heldout_values_analyzed": False,
    }
    if len(exact) < 10 or integrity_failures:
        payload["classification"] = (
            "INFEASIBLE_RESOURCE_CAP"
            if not integrity_failures else "INTEGRITY_FAILURE"
        )
    else:
        per_root = []
        for row in exact:
            paired = [
                as_fraction(control["regret"]) - as_fraction(treatment["regret"])
                for treatment, control in zip(row["treatment"], row["control"])
            ]
            per_root.append({
                "source_seed": row["source_seed"],
                "turn_index": row["turn_index"],
                "regret_improvement": atom(sum(paired, Fraction()) / len(paired)),
            })
        values = [as_fraction(item["regret_improvement"]) for item in per_root]
        mean = sum(values, Fraction()) / len(values)
        rng = random.Random(BOOTSTRAP_SEED)
        bootstrap_means = []
        for _ in range(BOOTSTRAP_REPS):
            draw = [values[rng.randrange(len(values))] for _ in values]
            bootstrap_means.append(float(sum(draw, Fraction()) / len(draw)))
        bootstrap_means.sort()
        lower = quantile(bootstrap_means, 0.025)
        upper = quantile(bootstrap_means, 0.975)
        positive = sum(value > 0 for value in values)
        nonpositive = sum(value <= 0 for value in values)
        advance = (
            len(exact) >= 10
            and mean >= 1
            and positive >= 9
            and lower > 0
        )
        against = (
            len(exact) >= 10
            and mean <= 0
            and nonpositive >= 9
            and integrity_failures == 0
        )
        payload.update({
            "heldout_values_analyzed": True,
            "root_regret_improvements": per_root,
            "mean_regret_improvement": atom(mean),
            "positive_root_count": positive,
            "nonpositive_root_count": nonpositive,
            "root_cluster_bootstrap": {
                "seed": BOOTSTRAP_SEED,
                "replications": BOOTSTRAP_REPS,
                "lower_95": lower,
                "upper_95": upper,
            },
            "classification": (
                "ADVANCE_DIAGNOSTIC" if advance
                else "EVIDENCE_AGAINST_REGISTERED_EFFECT" if against
                else "INCONCLUSIVE"
            ),
        })
        payload["status"] = payload["classification"]
    payload["analysis_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
