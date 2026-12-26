"""One-shot held-out evaluation for the frozen M1373 model pair."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import torch

import m1243_spatial_value as base
from m1373_spatial_outcome import OutcomeSpatialValueNet, _sha, predict


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--heldout", type=Path, required=True)
    parser.add_argument("--fit-result", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    fit = json.loads(args.fit_result.read_text(encoding="utf-8"))
    if fit.get("experiment") != "M1373" or fit.get("stage") != "frozen_models_validation_descriptive":
        raise ValueError("model pair is not a completed frozen M1373 fit")
    rows = base.load_partition(args.heldout, "heldout")
    heldout_seeds = {row["seed"] for row in rows}
    if len(heldout_seeds) != 1000:
        raise ValueError(f"expected 1000 held-out game seeds, got {len(heldout_seeds)}")
    if heldout_seeds & (set(fit["train_seed_set"]) | set(fit["validation_seed_set"])):
        raise ValueError("held-out game seeds overlap development data")
    models: dict[str, OutcomeSpatialValueNet] = {}
    for name in ("wdl_only", "unconditional", "candidate"):
        path = Path(fit["models"][name]["path"])
        if _sha(path) != fit["models"][name]["sha256"]:
            raise ValueError(f"frozen {name} model hash mismatch")
        model = OutcomeSpatialValueNet()
        model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True)["state_dict"])
        models[name] = model.eval()
    predictions = {name: predict(model, rows) for name, model in models.items()}
    labels = predictions["wdl_only"][1]
    if any(not np.array_equal(labels, found_labels) for _, found_labels in predictions.values()):
        raise ValueError("held-out labels differ between arms")
    per_game = {name: base.per_game_logloss(probs, found_labels, rows)
                for name, (probs, found_labels) in predictions.items()}
    primary = base.compare(per_game["unconditional"], per_game["candidate"],
                           bootstrap_seed=137300002, replicates=20_000)
    wdl_only = base.compare(per_game["wdl_only"], per_game["candidate"],
                            bootstrap_seed=137300003, replicates=20_000)
    gate = primary["relative_improvement"] >= 0.01 and primary["ci95"][0] > 0.0
    result = {"experiment": "M1373", "stage": "heldout_complete",
              "heldout_sha256": _sha(args.heldout), "heldout_games": len(heldout_seeds),
              "heldout_rows": len(rows),
              "metrics": {name: base.metrics(probs, found_labels)
                          for name, (probs, found_labels) in predictions.items()},
              "primary_candidate_minus_unconditional": primary,
              "secondary_candidate_minus_wdl_only": wdl_only,
              "advance_to_action_screen": bool(gate),
              "model_sha256": {name: fit["models"][name]["sha256"] for name in models}}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("control", "candidate")},
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
