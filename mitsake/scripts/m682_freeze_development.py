"""Freeze M682 development allocation, exact values, and interval analysis."""
from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
RESULT = EXP / "M-682_development_exact_results.json"
COHORT_FREEZE = EXP / "M-682_cohort_freeze.json"
SYNTHETIC_COVERAGE = EXP / "M-682_interval_coverage.json"
OUT = EXP / "M-682_development_analysis_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def as_fraction(value: dict) -> Fraction:
    return Fraction(value["numerator"], value["denominator"])


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M682 development freeze: {OUT}")
    data = json.loads(RESULT.read_text(encoding="utf-8"))
    if not data.get("complete") or len(data.get("results", [])) != 12:
        raise SystemExit("M682 development output must contain all 12 frozen roots")
    exact = [row for row in data["results"] if row["status"] == "EXACT"]
    resource_caps = sum(row["status"] == "RESOURCE_CAP" for row in data["results"])
    integrity_failures = sum(row["status"] == "INTEGRITY_FAILURE" for row in data["results"])
    improvements = []
    joint_covered = 0
    interval_sets = 0
    oracle_mismatches = 0
    for row in exact:
        values = [as_fraction(value) for value in row["exact_arm_values"]]
        for arm, value in enumerate(values):
            low, high = row["reward_bounds"][arm]
            oracle_mismatches += not (low <= float(value) <= high)
        for treatment, control in zip(row["treatment"], row["control"]):
            tr = as_fraction(treatment["regret"])
            cr = as_fraction(control["regret"])
            improvements.append(cr - tr)
            covered = all(
                treatment["lower_bounds"][arm] <= float(values[arm])
                <= treatment["upper_bounds"][arm]
                for arm in range(8)
            )
            joint_covered += covered
            interval_sets += 1
    mean = sum(improvements, Fraction()) / len(improvements) if improvements else None
    coverage = joint_covered / interval_sets if interval_sets else None
    synthetic = json.loads(SYNTHETIC_COVERAGE.read_text(encoding="utf-8"))
    if not synthetic.get("pass") or synthetic.get("repetitions") != 5000:
        raise SystemExit("registered synthetic interval coverage gate is missing or failed")
    continue_gate = (
        len(exact) >= 10
        and oracle_mismatches == 0
        and integrity_failures == 0
    )
    payload = {
        "experiment": "M682",
        "status": "FROZEN_BEFORE_HELDOUT",
        "implementation_freeze_sha256": data["implementation_freeze_sha256"],
        "cohort_freeze_sha256": data["cohort_freeze_sha256"],
        "development_result_sha256": digest(RESULT),
        "synthetic_coverage_result_sha256": digest(SYNTHETIC_COVERAGE),
        "exact_roots": len(exact),
        "resource_cap_roots": resource_caps,
        "integrity_failure_roots": integrity_failures,
        "oracle_mismatches": oracle_mismatches,
        "synthetic_joint_interval_coverage": synthetic["joint_coverage"],
        "development_joint_interval_coverage": coverage,
        "development_regret_improvement_mean": (
            {"numerator": mean.numerator, "denominator": mean.denominator}
            if mean is not None else None
        ),
        "continue_to_heldout": continue_gate,
        "heldout_values_opened": False,
    }
    payload["freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
