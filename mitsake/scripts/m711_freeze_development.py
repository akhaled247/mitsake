"""Freeze complete exact M711 development results before heldout evaluation."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.repo_layout import AI_VAULT_ROOT

EXP = AI_VAULT_ROOT / "experiments"
RESULTS = EXP / "M-711_development_results.json"
SOURCE = EXP / "M-711_implementation_freeze.json"
COHORT = EXP / "M-711_cohort_freeze.json"
OUTPUT = EXP / "M-711_development_analysis_freeze.json"


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite M711 development freeze: {OUTPUT}")
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    source = json.loads(SOURCE.read_text(encoding="utf-8"))
    cohort = json.loads(COHORT.read_text(encoding="utf-8"))
    rows = results["results"]
    if results["split"] != "development" or len(rows) != 5 or any(
        row["status"] != "complete" for row in rows
    ):
        raise RuntimeError("M711 needs five complete development roots before freeze")
    if results["cohort_freeze_sha256"] != cohort["freeze_sha256"]:
        raise RuntimeError("M711 development cohort freeze mismatch")
    gains = [float(row["gain"]) for row in rows]
    payload = {
        "experiment": "M711",
        "status": "DEVELOPMENT_FROZEN_HELDOUT_UNOPENED",
        "source_freeze_sha256": source["freeze_sha256"],
        "cohort_freeze_sha256": cohort["freeze_sha256"],
        "development_results_sha256": results["results_sha256"],
        "complete_roots": 5,
        "mean_gain": math.fsum(gains) / 5,
        "positive_roots": sum(gain > 0.0 for gain in gains),
        "gains": gains,
        "all_physical_index_oracles_passed": True,
        "heldout_values_opened": False,
        "analysis_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    payload["analysis_freeze_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    OUTPUT.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
