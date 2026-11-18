"""Frozen synthetic test of pilot-adaptive common-random-number root sampling."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXP = ROOT / "ai-vault-scrabble/AI_Vault/experiments"
SCRIPT = Path(__file__).resolve()
ANALYZER = ROOT / "mitsake/scripts/m636_analyze_paired_world.py"
PREREG = EXP / "M-636_paired_root_world_sampling_preregistration.md"
SLATE = EXP / "M-636_post_M635_research_slate.md"
AMENDMENT = EXP / "M-636_runner_correction_amendment.md"
FREEZE = EXP / "M-636_retry1_implementation_freeze.json"
SUPERSEDED_FREEZE = EXP / "M-636_implementation_freeze.json"
RAW = EXP / "M-636_retry1_paired_world_raw.npz"
META = EXP / "M-636_retry1_simulation_manifest.json"
RESULTS = EXP / "M-636_retry1_paired_world_analysis.json"
REGIMES = ("positive", "zero", "adverse")
GAPS = (0.25, 0.50, 1.00)
REPLICATES = 100_000
CHUNK = 5_000
PILOT_N = 8
TOTAL_N = 64
ARMS = 12
BASE_SEED = 6360010


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_inputs() -> list[dict[str, object]]:
    return [
        {"path": str(path.relative_to(ROOT)), "sha256": sha256(path), "bytes": path.stat().st_size}
        for path in (SCRIPT, ANALYZER, PREREG, SLATE, AMENDMENT)
    ]


def check_freeze() -> dict[str, object]:
    frozen = json.loads(FREEZE.read_text(encoding="utf-8"))
    if frozen.get("inputs") != frozen_inputs():
        raise SystemExit("M636 frozen input hash mismatch")
    if frozen.get("numpy_version") != np.__version__:
        raise SystemExit("M636 NumPy version differs from freeze")
    if frozen.get("python") != sys.executable:
        raise SystemExit("M636 interpreter differs from freeze")
    if frozen.get("python_sha256") != sha256(Path(sys.executable)):
        raise SystemExit("M636 interpreter binary differs from freeze")
    return frozen


def means_for(gap: float) -> np.ndarray:
    means = np.empty(ARMS, dtype=np.float64)
    means[0] = 60.0
    means[1] = 60.0 - gap
    for arm in range(2, ARMS):
        means[arm] = 60.0 - gap - 2.0 * (arm - 1)
    return means


def signs_for(regime: str) -> np.ndarray:
    signs = np.ones(ARMS, dtype=np.float64)
    if regime == "zero":
        signs.fill(0.0)
    elif regime == "adverse":
        signs[1] = -1.0
    return signs


def stable_choice(sample_means: np.ndarray) -> np.ndarray:
    # Stable descending sort makes lowest arm index win every exact tie.
    return np.argsort(-sample_means, axis=1, kind="stable")[:, 0]


def simulate_chunk(rng: np.random.Generator, means: np.ndarray, signs: np.ndarray,
                   count: int) -> dict[str, np.ndarray]:
    # Control: every arm receives 64 independent worlds.
    c_control = rng.integers(0, 2, size=(count, ARMS, TOTAL_N), dtype=np.int8) * 2 - 1
    e_control = rng.integers(0, 2, size=(count, ARMS, TOTAL_N), dtype=np.int8) * 2 - 1
    y_control = (means[None, :, None] + 12.0 * signs[None, :, None] * c_control + 8.0 * e_control)
    if float(y_control.min()) < 0.0 or float(y_control.max()) > 100.0:
        raise RuntimeError("generated control outcome outside frozen [0,100] bounds")
    control_means = y_control.mean(axis=2)
    control_choice = stable_choice(control_means)

    # Treatment: eight shared worlds form a pilot and are included in final means.
    c_pilot = rng.integers(0, 2, size=(count, PILOT_N, 1), dtype=np.int8) * 2 - 1
    e_pilot = rng.integers(0, 2, size=(count, PILOT_N, ARMS), dtype=np.int8) * 2 - 1
    y_pilot = means[None, None, :] + 12.0 * c_pilot * signs[None, None, :] + 8.0 * e_pilot
    if float(y_pilot.min()) < 0.0 or float(y_pilot.max()) > 100.0:
        raise RuntimeError("generated pilot outcome outside frozen [0,100] bounds")
    pilot_means = y_pilot.mean(axis=1)
    order = np.argsort(-pilot_means, axis=1, kind="stable")
    leader = order[:, 0]
    runner = order[:, 1]
    rows = np.arange(count)
    leader_values = y_pilot[rows, :, leader]
    runner_values = y_pilot[rows, :, runner]
    lcenter = leader_values - leader_values.mean(axis=1, keepdims=True)
    rcenter = runner_values - runner_values.mean(axis=1, keepdims=True)
    covariance = np.sum(lcenter * rcenter, axis=1) / (PILOT_N - 1)
    use_shared = covariance > 0.0

    # Remaining 56 observations use shared worlds only when the pilot covariance
    # of its provisional best pair is strictly positive.
    remaining = TOTAL_N - PILOT_N
    c_shared = rng.integers(0, 2, size=(count, remaining, 1), dtype=np.int8) * 2 - 1
    c_independent = rng.integers(0, 2, size=(count, remaining, ARMS), dtype=np.int8) * 2 - 1
    e_remaining = rng.integers(0, 2, size=(count, remaining, ARMS), dtype=np.int8) * 2 - 1
    c_remaining = np.where(use_shared[:, None, None], c_shared, c_independent)
    y_remaining = (means[None, None, :] + 12.0 * signs[None, None, :] * c_remaining
                   + 8.0 * e_remaining)
    if float(y_remaining.min()) < 0.0 or float(y_remaining.max()) > 100.0:
        raise RuntimeError("generated continuation outcome outside frozen [0,100] bounds")
    treatment_means = (y_pilot.sum(axis=1) + y_remaining.sum(axis=1)) / TOTAL_N
    treatment_choice = stable_choice(treatment_means)

    return {
        "control_regret": (means[0] - means[control_choice]).astype(np.float32),
        "treatment_regret": (means[0] - means[treatment_choice]).astype(np.float32),
        "control_correct": (control_choice == 0).astype(np.uint8),
        "treatment_correct": (treatment_choice == 0).astype(np.uint8),
        "paired_selected": use_shared.astype(np.uint8),
        "control_best_runner_diff": (control_means[:, 0] - control_means[:, 1]).astype(np.float32),
        "treatment_best_runner_diff": (treatment_means[:, 0] - treatment_means[:, 1]).astype(np.float32),
        "pilot_covariance": covariance.astype(np.float32),
    }


def freeze() -> None:
    if FREEZE.exists() or RAW.exists() or META.exists() or RESULTS.exists():
        raise SystemExit("refusing to overwrite any M636 freeze or result artifact")
    doc = {
        "experiment_id": "M-636",
        "retry": 1,
        "superseded_freeze_sha256": sha256(SUPERSEDED_FREEZE),
        "inputs": frozen_inputs(),
        "python": sys.executable,
        "python_sha256": sha256(Path(sys.executable)),
        "python_version": sys.version,
        "numpy_version": np.__version__,
        "prng": "NumPy PCG64 via default_rng; per-cell seed 6360010 + regime_index*3 + gap_index",
        "replicates_per_cell": REPLICATES,
        "chunk_size": CHUNK,
        "arms": ARMS,
        "pilot_samples_per_arm": PILOT_N,
        "total_samples_per_arm": TOTAL_N,
        "seed_first": BASE_SEED,
        "seed_last": BASE_SEED + 8,
        "resource_cap_seconds": 900,
        "pre_freeze_implementation_smoke": {
            "seed": 999, "replicates_per_regime": 1000,
            "purpose": "array-shape, bounds, and deterministic branch smoke only; excluded from all M636 inference",
            "observed_paired_selection_rates": {"positive": 0.996, "zero": 0.437, "adverse": 0.398},
        },
        "analytical_checks": {
            "mean_range": [float(min(means_for(g).min() for g in GAPS)),
                           float(max(means_for(g).max() for g in GAPS))],
            "outcome_bounds_for_all_registered_components": [18.0, 68.0],
            "theoretical_world_covariance_formula": "144 * s[a] * s[b]",
            "per_replicate_evaluator_observations_per_arm": TOTAL_N,
            "per_replicate_total_evaluator_observations": TOTAL_N * ARMS,
            "marginal_distribution_equivalence": "Both arms draw the same equiprobable independent Rademacher C and E marginals for every arm; coupling changes only cross-arm covariance.",
        },
    }
    FREEZE.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"freeze": str(FREEZE.relative_to(ROOT)), "sha256": sha256(FREEZE),
                      "inputs": doc["inputs"], "numpy": np.__version__}, indent=2))


def run() -> None:
    check_freeze()
    if any(path.exists() for path in (RAW, META, RESULTS)):
        raise SystemExit("refusing to overwrite M636 simulation outputs")
    started = time.monotonic()
    arrays: dict[str, dict[str, np.ndarray]] = {}
    cell_manifest = []

    def preserve_partial(current_key: str | None = None,
                         current_cells: dict[str, list[np.ndarray]] | None = None,
                         current_done: int = 0) -> None:
        partial = {key: dict(group) for key, group in arrays.items()}
        if current_key is not None and current_cells:
            partial[current_key] = {name: np.concatenate(parts) for name, parts in current_cells.items()}
        flat = {f"{cell}__{name}": values for cell, group in partial.items() for name, values in group.items()}
        if flat:
            np.savez_compressed(RAW, **flat)
        META.write_text(json.dumps({
            "experiment_id": "M-636", "status": "INCOMPLETE", "failure": "900-second cap",
            "elapsed_seconds": time.monotonic() - started, "completed_cells": cell_manifest,
            "partial_cell": {"cell": current_key, "replicates": current_done} if current_key else None,
            "raw": ({"path": str(RAW.relative_to(ROOT)), "sha256": sha256(RAW),
                     "bytes": RAW.stat().st_size} if RAW.exists() else None),
            "freeze_sha256": sha256(FREEZE),
        }, indent=2) + "\n", encoding="utf-8")

    for ri, regime in enumerate(REGIMES):
        signs = signs_for(regime)
        for gi, gap in enumerate(GAPS):
            key = f"{regime}_gap_{gap:.2f}"
            seed = BASE_SEED + ri * 3 + gi
            rng = np.random.default_rng(seed)
            cells: dict[str, list[np.ndarray]] = {}
            done = 0
            while done < REPLICATES:
                if time.monotonic() - started > 900:
                    preserve_partial(key, cells, done)
                    raise SystemExit("M636 900-second cap reached; partial outputs preserved and analysis prohibited")
                n = min(CHUNK, REPLICATES - done)
                chunk = simulate_chunk(rng, means_for(gap), signs, n)
                for metric_name, value in chunk.items():
                    cells.setdefault(metric_name, []).append(value)
                done += n
            arrays[key] = {metric_name: np.concatenate(parts) for metric_name, parts in cells.items()}
            cell_manifest.append({"cell": key, "seed": seed, "replicates": done})
            print(f"completed cell {key}: {done}", flush=True)
    expected_cells = {f"{regime}_gap_{gap:.2f}" for regime in REGIMES for gap in GAPS}
    if set(arrays) != expected_cells or len(cell_manifest) != 9:
        raise RuntimeError("M636 cell aggregation did not produce the exact nine-cell design")
    flat = {f"{cell}__{name}": values for cell, group in arrays.items() for name, values in group.items()}
    np.savez_compressed(RAW, **flat)
    meta = {
        "experiment_id": "M-636", "status": "COMPLETE", "cells": cell_manifest,
        "elapsed_seconds": time.monotonic() - started,
        "raw": {"path": str(RAW.relative_to(ROOT)), "sha256": sha256(RAW), "bytes": RAW.stat().st_size},
        "freeze_sha256": sha256(FREEZE),
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(meta, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("freeze", "run"))
    args = parser.parse_args()
    if args.mode == "freeze":
        freeze()
    else:
        run()


if __name__ == "__main__":
    main()
