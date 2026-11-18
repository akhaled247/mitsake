"""Verify M634's registered pre-label phase-coverage stop and frozen inputs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    freeze = json.loads((EXP / "M-634_implementation_freeze.json").read_text(encoding="utf-8"))
    checks = {}
    for item in freeze["frozen_files"]:
        path = Path(item["path"])
        if not path.is_absolute():
            path = ROOT / path
        checks[f"freeze:{item['path']}"] = path.is_file() and digest(path) == item["sha256"]
    manifest = json.loads((EXP / "M-634_collection_manifest.json").read_text(encoding="utf-8"))
    checks["collection_complete_20_games"] = manifest.get("status") == "COMPLETE" and manifest.get("games") == 20
    for label in ("panel", "turns", "log"):
        item = manifest[label]
        path = ROOT / item["path"]
        checks[f"collection_hash:{label}"] = path.is_file() and digest(path) == item["sha256"]
    selection_path = EXP / "M-634_label_blind_predictions.json"
    selection = json.loads(selection_path.read_text(encoding="utf-8"))
    coverage = selection["replay"]["phase_coverage"]
    checks["public_replay_complete"] = (
        selection["replay"]["complete_terminal_replay"]
        and selection["replay"]["games"] == 20
    )
    checks["preregistered_low_phase_gate_failed"] = (
        selection["status"] == "FAIL_PHASE_COVERAGE"
        and selection["metrics_computed"] is False
        and coverage["high"]["games"] == 20 and coverage["high"]["states"] == 20
        and coverage["low"]["games"] == 14 and coverage["low"]["states"] == 14
    )
    checks["no_label_score_or_prediction_freeze"] = not any(
        (EXP / name).exists() for name in (
            "M-634_prediction_freeze.json",
            "M-634_phase_likelihood_rack_posterior_results.json",
        )
    )
    report = {
        "experiment_id": "M-634",
        "integrity": "PASS" if all(checks.values()) else "FAIL",
        "disposition": "COHORT_INFEASIBLE_LABELS_UNOPENED",
        "phase_coverage": coverage,
        "checks": checks,
    }
    output = EXP / "M-634_feasibility_integrity_audit.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"integrity": report["integrity"], "checks": len(checks), "output": str(output)}))
    if report["integrity"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
