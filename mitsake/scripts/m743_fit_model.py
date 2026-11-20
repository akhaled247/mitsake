"""Fit M743's single preregistered probit surface from train clusters only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scrabble_engine.m743_calibration_data import _read_jsonl, _sha256
from scrabble_engine.winprob_calibration import fit_surface


def main(dataset_dir: Path) -> None:
    train_path = dataset_dir / "M743_train.jsonl"
    model_path = dataset_dir / "M743_fitted_surface.json"
    freeze_path = dataset_dir / "M743_fitted_surface_freeze.json"
    if model_path.exists() or freeze_path.exists():
        raise FileExistsError("refusing to overwrite the M743 fitted model")
    manifest = json.loads((dataset_dir / "M743_dataset_manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "PUBLIC_FEATURE_DATASET_PREPARED":
        raise ValueError("M743 dataset manifest is not prepared")
    rows = [row for _, row in _read_jsonl(train_path)]
    model = fit_surface(rows)
    payload = {
        "experiment_id": "M-743",
        "status": "FROZEN_FIT_PRE_SEALED_TEST",
        "tau": model.tau,
        "alpha": model.alpha,
        "beta": model.beta,
        "train_row_count": len(rows),
        "train_seed_clusters": manifest["seed_cluster_counts"]["train"],
        "train_data_sha256": _sha256(train_path),
        "formula": "Phi((margin-tau)/(alpha+beta*sqrt(tiles_unseen)))",
        "test_or_validation_opened": False,
    }
    model_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    freeze = {
        "experiment_id": "M-743",
        "status": "MODEL_FROZEN_BEFORE_TEST_SCORING",
        "model_file": model_path.name,
        "model_sha256": _sha256(model_path),
        "train_data_sha256": _sha256(train_path),
        "fitter_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "validation_or_test_labels_opened": False,
    }
    freeze_path.write_text(json.dumps(freeze, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(freeze, indent=2))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("dataset_dir", type=Path)
    main(parser.parse_args().dataset_dir)
