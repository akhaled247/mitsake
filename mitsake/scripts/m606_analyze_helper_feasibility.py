"""Audit M606 freezes and summarize the invalid and corrected probe blocks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXP = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUTPUT = EXP / "M-606_bounded_helper_feasibility_results.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_freeze(name: str) -> dict:
    freeze_path = EXP / name
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    checks = []
    for relative, expected in freeze["sha256"].items():
        actual = sha256(REPO / relative)
        checks.append({"path": relative, "expected": expected, "actual": actual, "match": actual == expected})
    helper_path = REPO / ".tools" / "macondo-cgp-bot-v0.13.9-bounded-history.exe"
    expected_helper = freeze.get("helper_sha256")
    if expected_helper:
        actual_helper = sha256(helper_path)
        checks.append({"path": str(helper_path.relative_to(REPO)), "expected": expected_helper,
                       "actual": actual_helper, "match": actual_helper == expected_helper})
    return {"freeze": name, "sha256": sha256(freeze_path), "checks": checks,
            "all_match": all(row["match"] for row in checks)}


def main() -> int:
    invalid = json.loads((EXP / "M-606_bounded_inference_probe.json").read_text(encoding="utf-8"))
    corrected = json.loads((EXP / "M-606_history_bounded_inference_probe.json").read_text(encoding="utf-8"))
    rows = []
    for row in corrected["rows"]:
        telemetry = row.get("telemetry") or {}
        inference = telemetry.get("inference") or {}
        rows.append({
            "budget": row["budget"], "repeat": row["repeat"], "history_parity_pass": row["history_parity_pass"],
            "return_code": row["return_code"], "timed_out": row["timed_out"],
            "process_wall_seconds": row["process_wall_seconds"], "context_error": telemetry.get("context_error"),
            "bestplay_elapsed_seconds": telemetry.get("bestplay_elapsed_ns", 0) / 1e9,
            "infer_elapsed_seconds": inference.get("infer_elapsed_nanos", 0) / 1e9,
            "sim_count": inference.get("sim_count"), "posterior_racks": inference.get("posterior_racks"),
            "posterior_complete": inference.get("posterior_complete"), "play": row["play"],
        })
    result = {
        "experiment_id": "M-606", "classification": "helper feasibility only; no strength inference",
        "original_block": {
            "freeze": "M-606_implementation_freeze.json",
            "raw": "M-606_bounded_inference_probe.json",
            "disposition": "INVALID_FOR_INFERENCE: M531 CGP omitted move history; preserve rows; no pooling",
            "unset_control_pairs": 3, "matching_moves": sum(
                1 for i in range(0, 6, 2)
                if invalid["rows"][i]["play"] == invalid["rows"][i + 1]["play"]
            ),
            "strict_parity_gate_pass": invalid["unset_control_parity"],
            "bounded_calls": 9,
            "nonempty_posteriors": sum(1 for row in invalid["rows"][6:]
                                        if row.get("metrics") and row["metrics"].get("inferred_racks", 0) > 0),
        },
        "corrected_block": {
            "freeze": "M-606_history_implementation_freeze.json",
            "raw": "M-606_history_bounded_inference_probe.json",
            "rows": rows, "history_parity_all": corrected["history_parity_all"],
            "nonempty_posterior_calls": corrected["nonempty_posterior_calls"],
            "completion_gate_pass": corrected["history_parity_all"] and len(rows) == 9
                and corrected["nonempty_posterior_calls"] >= 8 and not corrected["stopped_by_cap"],
            "calls_with_decision_deadline_expiry": sum(1 for row in rows if row["context_error"]),
            "clock_feasible_budget_selected": None,
            "reason_no_budget_selected": "all nine calls expired the registered 3-second decision context; process-returned fallback is not a completed decision",
        },
        "integrity": [audit_freeze("M-606_implementation_freeze.json"),
                      audit_freeze("M-606_history_implementation_freeze.json")],
        "strength_inference": False, "production_default_changed": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUTPUT),
                      "freezes_match": [block["all_match"] for block in result["integrity"]],
                      "history_parity_all": corrected["history_parity_all"],
                      "nonempty_posterior_calls": corrected["nonempty_posterior_calls"],
                      "deadline_expiries": result["corrected_block"]["calls_with_decision_deadline_expiry"],
                      "clock_feasible_budget_selected": None}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
