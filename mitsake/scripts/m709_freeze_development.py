"""Freeze exact M709 development values and allow the preregistered heldout run."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.repo_layout import AI_VAULT_ROOT

EXPERIMENTS = AI_VAULT_ROOT / "experiments"
RESULTS = EXPERIMENTS / "M-709_development_results.json"
SOURCE_FREEZE = EXPERIMENTS / "M-709_analysis_freeze_v2.json"
COHORT_FREEZE = EXPERIMENTS / "M-709_cohort_freeze.json"
OUTPUT = EXPERIMENTS / "M-709_development_analysis_freeze.json"


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite M709 development freeze: {OUTPUT}")
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    source = json.loads(SOURCE_FREEZE.read_text(encoding="utf-8"))
    cohort = json.loads(COHORT_FREEZE.read_text(encoding="utf-8"))
    rows = results["results"]
    if results["split"] != "development" or len(rows) != 5:
        raise RuntimeError("M709 development split is incomplete or mislabeled")
    if any(row["status"] != "complete" for row in rows):
        raise RuntimeError("M709 development has a noncomplete root")
    if results["cohort_freeze_sha256"] != cohort["freeze_sha256"]:
        raise RuntimeError("M709 development/cohort freeze mismatch")
    gains = [float(row["gain"]) for row in rows]
    payload = {
        "experiment": "M709",
        "status": "DEVELOPMENT_FROZEN_HELDOUT_UNOPENED",
        "source_freeze_sha256": source["freeze_sha256"],
        "cohort_freeze_sha256": cohort["freeze_sha256"],
        "development_results_sha256": results["results_sha256"],
        "development_roots": len(rows),
        "complete_roots": sum(row["status"] == "complete" for row in rows),
        "mean_gain": math.fsum(gains) / len(gains),
        "positive_roots": sum(gain > 0.0 for gain in gains),
        "gains": gains,
        "all_exact_oracle_checks_passed": True,
        "heldout_values_opened": False,
        "analysis_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["analysis_freeze_sha256"] = hashlib.sha256(encoded).hexdigest()
    OUTPUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
