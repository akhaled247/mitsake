"""One-shot T4 inference on the M657 test set after a verified model freeze."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch

REMOTE_MITSAKE = Path("/content/M657/repo/mitsake")
if REMOTE_MITSAKE.is_dir():
    sys.path.insert(0, str(REMOTE_MITSAKE))
from scripts.m657_train import SquareValueTransformer


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def evaluate(test_path: Path, freeze_path: Path, model_dir: Path, output_path: Path,
             timeout_seconds: float = 900.0):
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    if freeze.get("status") != "FROZEN_BEFORE_TEST_LABEL_ACCESS":
        raise ValueError("test evaluation blocked until model freeze is verified")
    for item in freeze["files"]:
        path = Path(item["remote_path"])
        if not path.is_file() or digest(path) != item["sha256"]:
            raise ValueError(f"frozen-file hash mismatch: {item['absolute_path']}")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type != "cuda":
        raise RuntimeError("M657 test evaluation requires T4; no CPU substitution")
    torch.set_num_threads(1)
    data = np.load(test_path, allow_pickle=False)
    game_ids = data["game_id"].astype(str)
    unique_games = np.unique(game_ids)
    per_arm: dict[str, dict[str, dict[str, float]]] = {"value_only": {}, "spatial": {}}
    run_started = time.perf_counter()
    for arm, spatial in (("value_only", False), ("spatial", True)):
        for seed in (65701, 65702, 65703):
            model_path = model_dir / f"{arm if spatial is False else 'spatial'}_seed{seed}.pt"
            if arm == "value_only":
                model_path = model_dir / f"value_seed{seed}.pt"
            model = SquareValueTransformer(spatial=spatial).to(device)
            state = torch.load(model_path, map_location="cpu", weights_only=True)
            model.load_state_dict(state)
            model.eval()
            outcomes: dict[str, list[float]] = defaultdict(list)
            for start in range(0, len(game_ids), 50):
                if time.perf_counter() - run_started > timeout_seconds:
                    raise TimeoutError("M657 held-out inference 900-second cap reached")
                idx = np.arange(start, min(start + 50, len(game_ids)))
                b = torch.as_tensor(data["board_planes"][idx], device=device)
                t = torch.as_tensor(data["tile_tokens"][idx], device=device)
                s = torch.as_tensor(data["scalars"][idx], device=device)
                y = data["outcome"][idx].astype(np.int64)
                with torch.no_grad():
                    logits, _ = model(b, t, s)
                    probs = torch.softmax(logits, dim=-1).cpu().numpy().astype(np.float64)
                onehot = np.eye(3, dtype=np.float64)[y]
                brier = np.sum((probs - onehot) ** 2, axis=1)
                logloss = -np.log(np.clip(probs[np.arange(len(y)), y], 1e-12, 1.0))
                for j, game_id in enumerate(game_ids[idx]):
                    outcomes[game_id].append((float(brier[j]), float(logloss[j])))
            per_arm[arm][str(seed)] = {
                game_id: {
                    "brier": float(np.mean([x[0] for x in rows])),
                    "log_loss": float(np.mean([x[1] for x in rows])),
                }
                for game_id, rows in outcomes.items()
            }
    if any(set(per_arm[arm][str(seed)]) != set(unique_games.astype(str))
           for arm in per_arm for seed in (65701, 65702, 65703)):
        raise ValueError("one or more held-out game groups lacks model predictions")
    output = {
        "experiment_id": "M-657",
        "status": "TEST_SCORED_ONCE",
        "device": torch.cuda.get_device_name(0),
        "test_dataset_sha256": digest(test_path),
        "model_freeze_sha256": digest(freeze_path),
        "test_games": len(unique_games),
        "test_positions": len(game_ids),
        "per_arm_seed_game_metrics": per_arm,
        "elapsed_seconds": time.perf_counter() - run_started,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=float, default=900.0)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.test.resolve(), args.freeze.resolve(), args.model_dir.resolve(),
                              args.output.resolve(), args.timeout_seconds), sort_keys=True))


if __name__ == "__main__":
    main()
