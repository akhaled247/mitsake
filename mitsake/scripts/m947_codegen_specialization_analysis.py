#!/usr/bin/env python3
"""Integrity-gated analysis of the preregistered M947 timing panel."""
from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path

from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments/M-947"
EXPECTED = {
    "control": "4e795d377d337361b60801a432cb8469e8ecbd678ba068a9cfb53fea897963e7",
    "treatment": "2615c6f2db9ae0159a31ae355872e23dc5396aae847d11d5cc5171bcece972f9",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    frozen = json.loads((EXP / "source_freeze.json").read_text())
    builds = json.loads((EXP / "build_records.json").read_text())
    control = json.loads((EXP / "control.json").read_text())
    treatment = json.loads((EXP / "treatment.json").read_text())
    position_meta = json.loads((EXP / "positions.meta.json").read_text())
    integrity_errors: list[str] = []
    for arm, row in (("control", control), ("treatment", treatment)):
        if row["extension_sha256"] != EXPECTED[arm] or row["extension_sha256"] != frozen["binary_sha256"]["control_runtime_bool" if arm == "control" else "treatment_const_generic"]:
            integrity_errors.append(f"{arm}: extension hash mismatch")
        if row["position_panel_sha256"] != position_meta["positions_sha256"]:
            integrity_errors.append(f"{arm}: position hash mismatch")
        if row["lexicon_sha256"] != frozen["lexicon_sha256"]:
            integrity_errors.append(f"{arm}: lexicon hash mismatch")
        if len(row["positions"]) != 20:
            integrity_errors.append(f"{arm}: missing positions")
    c_by_seed = {int(row["seed"]): row for row in control["positions"]}
    t_by_seed = {int(row["seed"]): row for row in treatment["positions"]}
    expected_seeds = set(range(9471001, 9471021))
    if set(c_by_seed) != expected_seeds or set(t_by_seed) != expected_seeds:
        integrity_errors.append("seed panel mismatch")
    for arm, variant in (("control", "control_runtime_bool"), ("treatment", "treatment_const_generic")):
        if builds[arm]["source_sha256_before_build"] != frozen["source_sha256"][variant]:
            integrity_errors.append(f"{arm}: build source hash mismatch")
        if builds[arm]["extension_sha256"] != frozen["binary_sha256"][variant]:
            integrity_errors.append(f"{arm}: build extension hash mismatch")
    paired = []
    for seed in sorted(expected_seeds):
        c, t = c_by_seed[seed], t_by_seed[seed]
        for arm, row in (("control", c), ("treatment", t)):
            if len(row["samples_ns"]) != 10 or len(row["moves"]) != 10 or len(row["cap_hits"]) != 10:
                integrity_errors.append(f"{arm} seed {seed}: incomplete repetitions")
            if any(row["cap_hits"]):
                integrity_errors.append(f"{arm} seed {seed}: cap hit")
            if not row["samples_ns"] or any(not math.isfinite(x) or x <= 0 for x in row["samples_ns"]):
                integrity_errors.append(f"{arm} seed {seed}: invalid time")
        if len(set(c["moves"] + t["moves"])) != 1:
            integrity_errors.append(f"seed {seed}: action mismatch")
        c_median = statistics.median(c["samples_ns"])
        t_median = statistics.median(t["samples_ns"])
        paired.append({
            "seed": seed,
            "control_median_ns": c_median,
            "treatment_median_ns": t_median,
            "ratio": t_median / c_median,
            "move": c["moves"][0] if c["moves"] else None,
        })
    logs = [math.log(row["ratio"]) for row in paired]
    mean_log = statistics.mean(logs)
    se = stats.sem(logs)
    critical = stats.t.ppf(0.975, len(logs) - 1)
    lower, upper = math.exp(mean_log - critical * se), math.exp(mean_log + critical * se)
    ratio = math.exp(mean_log)
    passed = (
        not integrity_errors
        and ratio <= 0.98
        and upper < 1.0
    )
    result = {
        "experiment_id": "M-947",
        "status": "ANALYZED",
        "integrity_pass": not integrity_errors,
        "integrity_errors": integrity_errors,
        "runner_source_hash_metadata_note": builds["timing_runner_metadata_note"],
        "position_count": len(paired),
        "repetitions_per_position": 10,
        "primary_treatment_control_geometric_time_ratio": ratio,
        "primary_ratio_95_paired_seed_t_ci": [lower, upper],
        "median_control_ms": statistics.median(row["control_median_ns"] for row in paired) / 1e6,
        "median_treatment_ms": statistics.median(row["treatment_median_ns"] for row in paired) / 1e6,
        "gate": {
            "ratio_at_most_0_98": ratio <= 0.98,
            "upper_ci_below_1": upper < 1.0,
            "all_moves_identical_and_no_caps": not integrity_errors,
            "retain_specialization": passed,
        },
        "paired_positions": paired,
        "control_input_sha256": sha(EXP / "control.json"),
        "treatment_input_sha256": sha(EXP / "treatment.json"),
        "frozen_input_manifest_sha256": sha(EXP / "frozen_inputs.json"),
        "build_records_sha256": sha(EXP / "build_records.json"),
        "protocol_sha256": sha(EXP / "../M-947_codegen_specialization_preregistration.md"),
        "analysis_script_sha256": sha(Path(__file__).resolve()),
    }
    (EXP / "results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: result[k] for k in ("integrity_pass", "integrity_errors", "primary_treatment_control_geometric_time_ratio", "primary_ratio_95_paired_seed_t_ci", "gate")}, indent=2))


if __name__ == "__main__":
    main()
