"""Reproducibly summarize frozen M1404 per-game solver records."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PROGRESS = EXP / "M1404_main_progress.jsonl"
FREEZE = EXP / "M1404_source_freeze03.json"
PREREG = EXP / "M1404_dfpn_endgame_completion_preregistration.md"
RESULT = EXP / "M1404_results.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    seeds = [int(row["seed"]) for row in rows]
    expected = list(range(140410001, 140410301))
    if seeds != expected:
        raise RuntimeError("M1404 progress is incomplete, duplicated, or out of registered order")
    eligible = [row for row in rows if row.get("eligible")]
    complete = {method: [row[method] for row in eligible if row[method]["complete"]]
                for method in ("ab", "dfpn")}
    both = [row for row in eligible if row["ab"]["complete"] and row["dfpn"]["complete"]]
    disagreements = sum(row["ab"]["category"] != row["dfpn"]["category"] for row in both)
    n = len(eligible)
    rates = {method: len(values) / n if n else 0.0 for method, values in complete.items()}
    delta = rates["dfpn"] - rates["ab"]
    result = {
        "experiment": "M1404", "stage": "paired_completion_screen_complete",
        "eligible": n,
        "states_over_rack_limit": sum(bool(row.get("has_bag_empty_state")) and not row.get("eligible") for row in rows),
        "completed": {method: len(values) for method, values in complete.items()},
        "completion_rate": rates,
        "paired_completion_delta_dfpn_minus_ab": delta,
        "both_complete": len(both), "category_disagreements": disagreements,
        "median_native_ms": {method: float(np.median([row["elapsed_ms"] for row in values])) if values else None
                              for method, values in complete.items()},
        "p95_native_ms": {method: float(np.percentile([row["elapsed_ms"] for row in values], 95)) if values else None
                          for method, values in complete.items()},
        "median_nodes": {method: float(np.median([row["nodes"] for row in values])) if values else None
                         for method, values in complete.items()},
        "native_cap_violations": sum(row[method]["elapsed_ms"] > 110.0 for row in eligible
                                      for method in ("ab", "dfpn")),
        "advance": bool(n >= 20 and delta >= 0.15 and disagreements == 0),
        "seed_start": 140410001, "games": len(rows),
        "progress_sha256": sha(PROGRESS), "source_freeze_sha256": sha(FREEZE),
        "preregistration_sha256": sha(PREREG), "analyzer_sha256": sha(Path(__file__)),
    }
    RESULT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
