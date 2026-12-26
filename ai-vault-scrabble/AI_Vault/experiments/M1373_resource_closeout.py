"""Supplemental CPU inference timing for frozen M1373 models.

Uses one state from the already-open validation partition. It does not read
held-out data, mutate model artifacts, or affect the preregistered gate.
"""
from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import torch

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "training"))
import m1243_spatial_value as base  # noqa: E402
from m1373_spatial_outcome import OutcomeSpatialValueNet  # noqa: E402


def main() -> None:
    experiment = Path(__file__).resolve().parent
    fit = json.loads((experiment / "M1373_models" / "fit.json").read_text(encoding="utf-8"))
    with (experiment / "M1373_validation.jsonl").open(encoding="utf-8") as source:
        next(source)
        game = json.loads(next(source))
    row = base.examples_from_game(game)[0]
    batch = base._torch_batch(base._stack([row]), np.asarray([0]))
    torch.set_num_threads(4)

    measurements = {}
    for name, metadata in fit["models"].items():
        model = OutcomeSpatialValueNet().cpu()
        payload = torch.load(metadata["path"], map_location="cpu", weights_only=True)
        model.load_state_dict(payload["state_dict"])
        model.eval()
        with torch.inference_mode():
            for _ in range(5):
                model(batch)
            samples_ms = []
            for _ in range(50):
                start = time.perf_counter_ns()
                model(batch)
                samples_ms.append((time.perf_counter_ns() - start) / 1_000_000)
        measurements[name] = {
            "model_bytes": metadata["bytes"],
            "single_state_batch": 1,
            "threads": 4,
            "warmup_calls": 5,
            "measured_calls": len(samples_ms),
            "median_ms": statistics.median(samples_ms),
            "p95_ms": float(np.percentile(samples_ms, 95)),
            "mean_ms": statistics.mean(samples_ms),
        }

    result = {
        "experiment": "M1373",
        "purpose": "supplemental frozen-model CPU inference latency",
        "data_partition": "first state from M1373 validation; labels unused",
        "model_sha256": {name: metadata["sha256"] for name, metadata in fit["models"].items()},
        "measurements": measurements,
    }
    output = experiment / "M1373_resource_closeout.json"
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
