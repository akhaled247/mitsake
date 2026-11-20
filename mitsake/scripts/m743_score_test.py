"""Open and score M743's sealed test once after model freeze."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from scrabble_engine.m743_calibration_data import _read_jsonl, _sha256
from scrabble_engine.winprob_calibration import (
    CURRENT_SURFACE,
    ProbitSurface,
    cluster_metrics,
    paired_cluster_bootstrap,
)


def _band_rows(rows, low: int, high: int | None):
    return [row for row in rows if int(row["tiles_unseen"]) >= low
            and (high is None or int(row["tiles_unseen"]) <= high)]


def main(dataset_dir: Path) -> None:
    out = dataset_dir / "M743_sealed_test_results.json"
    if out.exists():
        raise FileExistsError("sealed M743 test has already been scored")
    freeze_path = dataset_dir / "M743_fitted_surface_freeze.json"
    model_path = dataset_dir / "M743_fitted_surface.json"
    test_path = dataset_dir / "M743_sealed_test.jsonl"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if freeze.get("status") != "MODEL_FROZEN_BEFORE_TEST_SCORING":
        raise ValueError("M743 model was not frozen before test scoring")
    if _sha256(model_path) != freeze["model_sha256"]:
        raise ValueError("M743 model hash differs from pre-test freeze")
    model_data = json.loads(model_path.read_text(encoding="utf-8"))
    candidate_model = ProbitSurface(float(model_data["tau"]), float(model_data["alpha"]),
                                    float(model_data["beta"]))
    rows = [row for _, row in _read_jsonl(test_path)]
    candidate = cluster_metrics(rows, candidate_model)
    baseline = cluster_metrics(rows, CURRENT_SURFACE)
    log_loss = paired_cluster_bootstrap(candidate, baseline, metric_index=0,
                                        resamples=10_000, seed=743)
    brier = paired_cluster_bootstrap(candidate, baseline, metric_index=1,
                                     resamples=10_000, seed=743)
    bands = []
    for label, low, high in (("0-10", 1, 10), ("11-25", 11, 25),
                             ("26-45", 26, 45), ("46+", 46, None)):
        band = _band_rows(rows, low, high)
        if band:
            c = cluster_metrics(band, candidate_model, require_both_games=False)
            b = cluster_metrics(band, CURRENT_SURFACE, require_both_games=False)
            bands.append({
                "tiles_unseen": label,
                "state_count": len(band),
                "seed_cluster_count": len(set(int(row["seed"]) for row in band)),
                "log_loss_delta": paired_cluster_bootstrap(
                    c, b, metric_index=0, resamples=10_000, seed=743)["mean_delta"],
                "brier_delta": paired_cluster_bootstrap(
                    c, b, metric_index=1, resamples=10_000, seed=743)["mean_delta"],
            })
    support_pass = all(np.isfinite(float(row["label"]))
                       and 0.0 <= candidate_model.probability(
                           float(row["margin"]), int(row["tiles_unseen"])) <= 1.0
                       for row in rows)
    calibration = []
    for lower in np.linspace(0.0, 0.9, 10):
        upper = lower + 0.1
        selected = []
        for row in rows:
            predicted = candidate_model.probability(
                float(row["margin"]), int(row["tiles_unseen"]))
            if lower <= predicted < upper or (upper == 1.0 and predicted == 1.0):
                selected.append((predicted, float(row["label"])))
        calibration.append({
            "probability_bin": [float(lower), float(upper)],
            "state_count": len(selected),
            "mean_predicted_probability": (float(np.mean([p for p, _ in selected]))
                                           if selected else None),
            "observed_win_rate": (float(np.mean([y for _, y in selected]))
                                  if selected else None),
        })
    supported = (log_loss["ci95"][1] < 0.0 and brier["ci95"][1] <= 0.005
                 and support_pass)
    evidence_against = log_loss["ci95"][0] >= 0.0 or brier["ci95"][0] > 0.005
    status = "SUPPORTS_PREDICTIVE_CALIBRATION" if supported else (
        "EVIDENCE_AGAINST_CALIBRATION" if evidence_against else "INCONCLUSIVE")
    result = {
        "experiment_id": "M-743",
        "status": status,
        "primary_log_loss_candidate_minus_baseline": log_loss,
        "brier_guard_candidate_minus_baseline": brier,
        "seed_cluster_count": len(candidate),
        "state_count": len(rows),
        "prediction_support_pass": support_pass,
        "test_prediction_range": [
            min(candidate_model.probability(float(row["margin"]), int(row["tiles_unseen"]))
                for row in rows),
            max(candidate_model.probability(float(row["margin"]), int(row["tiles_unseen"]))
                for row in rows),
        ],
        "calibration_reliability_bins_descriptive": calibration,
        "tile_count_bands_descriptive": bands,
        "model_sha256": freeze["model_sha256"],
        "test_data_sha256": _sha256(test_path),
        "bootstrap": "10,000 PCG64 seed-cluster resamples; seed 743",
        "strength_inference": "none; model development seed block is not a competitive test",
    }
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset_dir", type=Path)
    main(parser.parse_args().dataset_dir)
