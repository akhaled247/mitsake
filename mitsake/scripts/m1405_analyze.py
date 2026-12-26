"""Post-run independent audit and timing summary for M1405 preserved rows."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
PROGRESS = EXP / "M1405_progress.jsonl"
FREEZE = EXP / "M1405_source_freeze.json"
PREREG = EXP / "M1405_high_rack_endgame_preregistration.md"
SMOKE = EXP / "M1405_smoke.json"
OUTPUT = EXP / "M1405_analysis.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def describe(rows: list[dict], method: str) -> dict:
    calls = [row[method] for row in rows if row.get("eligible")]
    complete = [call for call in calls if call["complete"]]
    times = [call["elapsed_ms"] for call in calls]
    completed_times = [call["elapsed_ms"] for call in complete]
    return {"eligible": len(calls), "completed": len(complete),
        "completion_rate": len(complete) / len(calls) if calls else None,
        "all_call_median_ms": float(np.median(times)) if times else None,
        "all_call_p95_ms": float(np.percentile(times, 95)) if times else None,
        "completed_median_ms": float(np.median(completed_times)) if completed_times else None,
        "completed_p95_ms": float(np.percentile(completed_times, 95)) if completed_times else None,
        "median_nodes_completed": float(np.median([call["nodes"] for call in complete])) if complete else None}


def main() -> None:
    rows = [json.loads(line) for line in PROGRESS.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    expected = list(range(140510001, 140510301))
    seeds = [int(row["seed"]) for row in rows]
    if seeds != expected:
        raise RuntimeError("M1405 progress has missing, duplicate, or out-of-order seeds")
    high = [row for row in rows if row.get("eligible") and 11 <= row["rack_tiles"] <= 14]
    low = [row for row in rows if row.get("eligible") and row["rack_tiles"] <= 10]
    shared = [row for row in high if row["ab"]["complete"] and row["dfpn"]["complete"]]
    disagreements = sum(row["ab"]["category"] != row["dfpn"]["category"] for row in shared)
    all_eligible = [row for row in rows if row.get("eligible")]
    result = {"experiment": "M1405", "stage": "independent_progress_audit_complete",
        "games": len(rows), "high_rack_11_14": len(high), "low_rack_1_10": len(low),
        "over_14_or_no_bagless_state": len(rows) - len(high) - len(low),
        "high_rack": {method: describe(high, method) for method in ("ab", "dfpn")},
        "low_rack": {method: describe(low, method) for method in ("ab", "dfpn")},
        "high_rack_completion_delta_dfpn_minus_ab": (
            describe(high, "dfpn")["completion_rate"] - describe(high, "ab")["completion_rate"]
            if high else None),
        "high_rack_shared_complete": len(shared), "high_rack_category_disagreements": disagreements,
        "high_rack_cap_violations": sum(call["elapsed_ms"] > 110.0 for row in high for call in (row["ab"], row["dfpn"])),
        "all_eligible_cap_violations": sum(call["elapsed_ms"] > 110.0 for row in all_eligible for call in (row["ab"], row["dfpn"])),
        "advance_gate": bool(len(high) >= 20 and sum(describe(high, method)["completed"] for method in ("ab", "dfpn")) >= 20 and disagreements == 0),
        "progress_sha256": sha(PROGRESS), "source_freeze_sha256": sha(FREEZE),
        "preregistration_sha256": sha(PREREG), "smoke_sha256": sha(SMOKE),
        "analyzer_sha256": sha(Path(__file__))}
    OUTPUT.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
