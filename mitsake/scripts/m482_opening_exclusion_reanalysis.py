"""Correct M482 grouped-CV eligibility without recomputing frozen values."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m482_decision_leverage_pilot import _cross_validate  # noqa: E402

EXPECTED_ATTEMPT_SHA256 = "5036b42c085782b8976963fbfb31164fbba2ad0fd664ce7af23820900f623428"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(input_path: Path, output_path: Path) -> dict:
    if output_path.exists():
        raise FileExistsError(f"refusing to overwrite corrected M482 result: {output_path}")
    if sha256(input_path) != EXPECTED_ATTEMPT_SHA256:
        raise ValueError("M482 attempt-2 raw JSON checksum mismatch")
    original = json.loads(input_path.read_text(encoding="utf-8"))
    eligible = [row for row in original["states"] if row.get("posterior_updated") is True]
    if len(eligible) != 15 or len({(row["seed"], row["game_index"]) for row in eligible}) != 5:
        raise ValueError("expected 15 posterior-updated states across five game groups")
    cv = _cross_validate(eligible)
    runtime_pass = (
        original["pilot_runtime_median_ms"] < 250.0
        and original["pilot_runtime_p90_ms"] < 500.0
    )
    prediction_pass = (
        cv.get("rmse_skill", -1.0) >= 0.20
        and cv.get("spearman_prediction_vs_reference") is not None
        and cv["spearman_prediction_vs_reference"] >= 0.40
    )
    outcome = "SCREEN_SIGNAL" if runtime_pass and prediction_pass else "SCREEN_GATE_FAIL"
    result = {
        "schema_version": 1,
        "experiment_id": "M-482",
        "attempt": 2,
        "status": "COMPLETE_CORRECTED_CROSS_VALIDATION",
        "supersedes": "M-482_decision_leverage_attempt2_results.json cross_validation only",
        "interpretation_limit": "Five fresh game groups; one-reply model-conditional leverage; no strength claim.",
        "source_attempt_sha256": EXPECTED_ATTEMPT_SHA256,
        "eligible_states": len(eligible),
        "eligible_game_groups": 5,
        "runtime_median_ms": original["pilot_runtime_median_ms"],
        "runtime_p90_ms": original["pilot_runtime_p90_ms"],
        "cross_validation": cv,
        "runtime_gate_pass": runtime_pass,
        "prediction_gate_pass": prediction_pass,
        "hypothesis_outcome": outcome,
        "thresholds_unchanged": True,
        "states": eligible,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.input, args.output)
    cv = result["cross_validation"]
    print(json.dumps({
        key: value for key, value in result.items()
        if key not in ("states", "cross_validation")
    } | {
        "heldout_states": cv.get("heldout_states"),
        "rmse_skill": cv.get("rmse_skill"),
        "spearman": cv.get("spearman_prediction_vs_reference"),
        "folds_beating_baseline": cv.get("folds_beating_baseline"),
    }, indent=2))


if __name__ == "__main__":
    main()
