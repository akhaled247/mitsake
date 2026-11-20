"""Analyze a complete, hashed M738 exact-regret result artifact."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
RESULTS = EXP / "M-738_exact_results.json"
OUT = EXP / "M-738_analysis.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _sha(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                  ensure_ascii=True).encode("ascii")).hexdigest()


def _ratio(value: list[int]) -> float:
    numerator, denominator = map(int, value)
    if denominator <= 0:
        raise ValueError("invalid exact rational denominator")
    return numerator / denominator


def analyze() -> dict:
    if OUT.exists():
        raise FileExistsError("M738 analysis artifact exists; no rerun or replacement")
    payload = json.loads(RESULTS.read_text(encoding="utf-8"))
    claimed = payload.get("results_sha256")
    body = {key: value for key, value in payload.items() if key != "results_sha256"}
    if payload.get("status") != "EXACT_VALUES_COMPLETE" or claimed != _sha(body):
        raise ValueError("M738 result status/hash verification failed")
    rows = payload.get("pairs", [])
    if not 16 <= len(rows) <= 24:
        raise ValueError("M738 complete paired result count outside 16..24")
    elite, control = [], []
    for row in rows:
        a, b = row["elite"], row["control"]
        if a["root_id"] == b["root_id"] or a["regret"] is None or b["regret"] is None:
            raise ValueError("invalid M738 paired exact results")
        elite.append(_ratio(a["regret"]))
        control.append(_ratio(b["regret"]))
    from scrabble_engine.m738_analysis import paired_cell_bootstrap
    interval = paired_cell_bootstrap(elite, control)
    positive = interval["mean_delta"] >= 0.50 and interval["ci95_low"] > 0.0
    evidence_against = interval["ci95_high"] <= 0.0
    report = {
        "experiment": "M738", "status": "ANALYZED_DIAGNOSTIC_ONLY",
        "result_sha256": claimed, "pair_count": len(rows),
        "elite_mean_exact_regret": sum(elite) / len(elite),
        "control_mean_exact_regret": sum(control) / len(control),
        "paired_cell_bootstrap": interval,
        "criterion": "ADVANCE_DIAGNOSTIC" if positive else (
            "EVIDENCE_AGAINST" if evidence_against else "INCONCLUSIVE"),
        "strength_claim": False,
    }
    report["analysis_sha256"] = _sha(report)
    OUT.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
