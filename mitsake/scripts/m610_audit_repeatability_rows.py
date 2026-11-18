"""Corrected offline analysis of frozen M609/M610 repeatability raw rows."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
INPUTS = {
    "M609": EXP / "M-609_repeatability_rows.json",
    "M610": EXP / "M-610_complex_repeatability_rows.json",
}
OUTPUT = EXP / "M-610_repeatability_corrected_audit.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inference_summary(metrics):
    value = (metrics or {}).get("inference") or {}
    return {key: item for key, item in value.items() if key != "infer_elapsed_nanos"}


def main() -> None:
    combined = {}
    for experiment, path in INPUTS.items():
        rows = json.loads(path.read_text(encoding="utf-8"))["rows"]
        experiment_summary = {}
        for seed in sorted({row["seed"] for row in rows}):
            modes = {}
            for labelled in (False, True):
                group = [row for row in rows if row["seed"] == seed and row["labelled"] is labelled]
                reference = group[0]
                ref_metrics = reference.get("metrics") or {}
                modes[str(labelled).lower()] = {
                    "calls": len(group),
                    "inference_summary_matches": sum(inference_summary(row.get("metrics")) == inference_summary(ref_metrics) for row in group),
                    "inferred_racks_matches": sum((row.get("metrics") or {}).get("inferred_racks") == ref_metrics.get("inferred_racks") for row in group),
                    "move_matches": sum(row.get("play") == reference.get("play") for row in group),
                    "details_matches": sum((row.get("metrics") or {}).get("details") == ref_metrics.get("details") for row in group),
                    "true_leave_score_matches": (sum((row.get("metrics") or {}).get("true_leave_score") == ref_metrics.get("true_leave_score") for row in group) if labelled else None),
                    "moves": [row.get("play") for row in group],
                }
            paired = []
            for repeat in range(3):
                plain = next(row for row in rows if row["seed"] == seed and not row["labelled"] and row["repeat"] == repeat)
                scored = next(row for row in rows if row["seed"] == seed and row["labelled"] and row["repeat"] == repeat)
                paired.append(inference_summary(plain.get("metrics")) == inference_summary(scored.get("metrics")))
            modes["label_hook_paired_inference_matches"] = sum(paired)
            experiment_summary[str(seed)] = modes
        combined[experiment] = {"raw_sha256": digest(path), "fixtures": experiment_summary}
    result = {
        "classification": "corrected_descriptive_repeatability_audit",
        "analysis_bug": "Original summaries read play from metrics although raw rows store it at the top level; original move-match counts are invalid.",
        "corrected_analysis_script_sha256": digest(Path(__file__)),
        "experiments": combined,
        "predictive_or_strength_inference": False,
    }
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
