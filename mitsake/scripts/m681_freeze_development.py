"""Freeze the complete M681 development result before heldout values open."""
from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
RESULT = EXP / "M-681_development_exact_results.json"
COHORT_FREEZE = EXP / "M-681_cohort_freeze.json"
OUT = EXP / "M-681_development_analysis_freeze.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frac(atom: dict) -> Fraction:
    return Fraction(atom["numerator"], atom["denominator"])


def main() -> None:
    if OUT.exists():
        raise FileExistsError(f"refusing to overwrite M681 development freeze: {OUT}")
    data = json.loads(RESULT.read_text(encoding="utf-8"))
    if not data.get("complete") or len(data.get("results", [])) != 10:
        raise SystemExit("development result is incomplete")
    mismatch = sum(row["status"] == "ORACLE_MISMATCH" for row in data["results"])
    complete = [row for row in data["results"] if row["status"] == "EXACT"]
    deltas = [frac(row["delta"]) for row in complete]
    mean = sum(deltas, Fraction()) / len(deltas) if deltas else None
    summary = {
        "selected_roots": 10,
        "exact_roots": len(complete),
        "resource_cap_roots": sum(row["status"] == "RESOURCE_CAP" for row in data["results"]),
        "oracle_mismatches": mismatch,
        "mean_delta_exact_roots": ({"numerator": mean.numerator, "denominator": mean.denominator}
                                    if mean is not None else None),
        "positive_roots": sum(value > 0 for value in deltas),
    }
    summary["integrity_pass"] = mismatch == 0
    payload = {
        "experiment": "M681",
        "status": "FROZEN_BEFORE_HELDOUT",
        "implementation_freeze_sha256": data["implementation_freeze_sha256"],
        "cohort_freeze_sha256": data["cohort_freeze_sha256"],
        "cohort_source_sha256": digest(EXP / "M-681_public_cohort.json"),
        "development_result_sha256": digest(RESULT),
        "summary": summary,
        "heldout_values_opened": False,
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["freeze_sha256"] = hashlib.sha256(canonical).hexdigest()
    OUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
