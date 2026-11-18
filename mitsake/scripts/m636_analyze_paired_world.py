"""Independent frozen analysis for M636 paired-world simulation outputs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
FREEZE = EXP / "M-636_retry1_implementation_freeze.json"
RAW = EXP / "M-636_retry1_paired_world_raw.npz"
META = EXP / "M-636_retry1_simulation_manifest.json"
OUT = EXP / "M-636_retry1_paired_world_analysis.json"
REGIMES = ("positive", "zero", "adverse")
GAPS = (0.25, 0.50, 1.00)
Z99 = 2.5758293035489004


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if OUT.exists():
        raise SystemExit("refusing to overwrite M636 analysis")
    freeze = json.loads(FREEZE.read_text(encoding="utf-8"))
    meta = json.loads(META.read_text(encoding="utf-8"))
    frozen_analyzer = next((x for x in freeze["inputs"] if x["path"].endswith("m636_analyze_paired_world.py")), None)
    if frozen_analyzer is None or frozen_analyzer["sha256"] != sha(Path(__file__).resolve()):
        raise SystemExit("M636 analyzer does not match implementation freeze")
    frozen_sim = next((x for x in freeze["inputs"] if x["path"].endswith("m636_paired_world_sim.py")), None)
    if frozen_sim is None or frozen_sim["sha256"] != sha(ROOT / "mitsake/scripts/m636_paired_world_sim.py"):
        raise SystemExit("M636 simulator does not match implementation freeze")
    if meta.get("status") != "COMPLETE" or meta.get("freeze_sha256") != sha(FREEZE):
        raise SystemExit("M636 simulation is incomplete or freeze mismatch")
    expected_cells = [f"{regime}_gap_{gap:.2f}" for regime in REGIMES for gap in GAPS]
    if [cell["cell"] for cell in meta.get("cells", [])] != expected_cells:
        raise SystemExit("M636 manifest does not contain the exact nine-cell design")
    if any(cell.get("replicates") != 100_000 for cell in meta["cells"]):
        raise SystemExit("M636 manifest has incomplete replicate count")
    if meta["raw"]["sha256"] != sha(RAW):
        raise SystemExit("M636 raw results hash mismatch")
    output_cells = []
    positives = []
    safety = []
    with np.load(RAW, allow_pickle=False) as data:
        expected_arrays = {
            f"{regime}_gap_{gap:.2f}__{name}"
            for regime in REGIMES for gap in GAPS
            for name in ("control_regret", "treatment_regret", "control_correct",
                         "treatment_correct", "paired_selected", "control_best_runner_diff",
                         "treatment_best_runner_diff", "pilot_covariance")
        }
        if set(data.files) != expected_arrays:
            raise SystemExit("M636 raw archive has missing or unexpected cell metrics")
        for regime in REGIMES:
            for gap in GAPS:
                key = f"{regime}_gap_{gap:.2f}"
                ctl = data[f"{key}__control_regret"].astype(np.float64)
                trt = data[f"{key}__treatment_regret"].astype(np.float64)
                cc = data[f"{key}__control_correct"].astype(np.float64)
                tc = data[f"{key}__treatment_correct"].astype(np.float64)
                selected = data[f"{key}__paired_selected"].astype(np.float64)
                cov = data[f"{key}__pilot_covariance"].astype(np.float64)
                if any(arr.size != 100_000 for arr in (ctl, trt, cc, tc, selected, cov)):
                    raise SystemExit(f"M636 raw replicate count mismatch in {key}")
                if np.any(ctl < 0.0) or np.any(trt < 0.0) or np.any(selected > 1.0):
                    raise SystemExit(f"M636 raw metric bounds failed in {key}")
                control_diff = data[f"{key}__control_best_runner_diff"].astype(np.float64)
                treatment_diff = data[f"{key}__treatment_best_runner_diff"].astype(np.float64)
                delta = trt - ctl
                mean_delta = float(delta.mean())
                se_delta = float(delta.std(ddof=1) / np.sqrt(delta.size))
                lo, hi = mean_delta - Z99 * se_delta, mean_delta + Z99 * se_delta
                control_regret = float(ctl.mean())
                treatment_regret = float(trt.mean())
                reduction = (control_regret - treatment_regret) / control_regret if control_regret else None
                row = {
                    "regime": regime, "gap": gap, "n": int(delta.size),
                    "control_mean_regret": control_regret,
                    "treatment_mean_regret": treatment_regret,
                    "treatment_minus_control_regret": mean_delta,
                    "paired_mc_99_ci": [float(lo), float(hi)],
                    "relative_regret_reduction": reduction,
                    "control_best_action_error_rate": float(1.0 - cc.mean()),
                    "treatment_best_action_error_rate": float(1.0 - tc.mean()),
                    "pilot_selected_paired_rate": float(selected.mean()),
                    "mean_pilot_covariance": float(cov.mean()),
                    "control_estimator_diff_variance": float(control_diff.var(ddof=1)),
                    "treatment_estimator_diff_variance": float(treatment_diff.var(ddof=1)),
                }
                output_cells.append(row)
                if regime == "positive" and reduction is not None:
                    positives.append(bool(reduction >= 0.10 and hi < 0.0))
                if regime in ("zero", "adverse"):
                    safety.append(bool(hi <= 0.05))

    positive_gate = sum(positives) >= 2
    safety_gate = all(safety)
    result = {
        "experiment_id": "M-636",
        "freeze_sha256": sha(FREEZE),
        "raw_sha256": sha(RAW),
        "analysis_script_sha256": sha(Path(__file__).resolve()),
        "numpy_version": np.__version__,
        "cells": output_cells,
        "positive_regime_gate": positive_gate,
        "zero_and_adverse_safety_gate": safety_gate,
        "overall_synthetic_mechanism_gate": positive_gate and safety_gate,
        "interpretation_limit": "Synthetic known-mean mechanism diagnostic only; no Scrabble strength inference.",
    }
    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"analysis": str(OUT.relative_to(ROOT)), "sha256": sha(OUT),
                      "positive_gate": positive_gate, "safety_gate": safety_gate,
                      "overall_gate": result["overall_synthetic_mechanism_gate"]}, indent=2))


if __name__ == "__main__":
    main()
