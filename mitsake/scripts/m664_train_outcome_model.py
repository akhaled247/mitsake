"""Train and validate M664 selected-action terminal W/D/L predictors."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRAIN_PATH = EXPERIMENTS / "M-664_data" / "training.npz"
VALIDATION_PATH = EXPERIMENTS / "M-664_data" / "validation.npz"
RESULT_PATH = EXPERIMENTS / "M-664_training_results.json"
CHECKPOINT_DIR = EXPERIMENTS / "M-664_checkpoints"
CAP_SECONDS = 14_400.0
INIT_SEEDS = (66401, 66402, 66403)
IMPLEMENTATION_FREEZE = EXPERIMENTS / "M-664_data" / "implementation_freeze.json"
INPUT_FREEZE = EXPERIMENTS / "M-664_data" / "training_input_freeze.json"

if str(ROOT) not in __import__("sys").path:
    __import__("sys").path.insert(0, str(ROOT))

from scrabble_engine.factorized_value import FactorizedValueModel


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_dataset(path: Path) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=False) as archive:
        data = {key: archive[key] for key in archive.files}
    needed = {
        "board_planes", "tile_tokens", "scalars", "square_indices", "letter_ids",
        "blank_flags", "action_features", "baseline", "outcome", "game_id", "seed_id",
    }
    if set(data) != needed:
        raise ValueError(f"M664 dataset schema mismatch: {set(data) ^ needed}")
    n = len(data["outcome"])
    if not n or any(len(value) != n for value in data.values()):
        raise ValueError("M664 dataset arrays have inconsistent row counts")
    if data["board_planes"].shape != (n, 225, 85) or data["tile_tokens"].shape != (n, 27, 2):
        raise ValueError("M664 root tensor shapes differ from frozen feature schema")
    if data["scalars"].shape != (n, 72) or data["square_indices"].shape != (n, 7):
        raise ValueError("M664 state/action shapes differ from frozen schema")
    if not set(np.unique(data["outcome"])).issubset({0, 1, 2}):
        raise ValueError("M664 target class outside W/D/L encoding")
    if np.any(~np.isfinite(data["scalars"])) or np.any(~np.isfinite(data["action_features"])):
        raise ValueError("M664 input contains non-finite values")
    return data


def _device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _batch(data: dict[str, np.ndarray], indices: np.ndarray, device: torch.device) -> tuple[torch.Tensor, ...]:
    return (
        torch.as_tensor(data["board_planes"][indices], device=device, dtype=torch.float32),
        torch.as_tensor(data["tile_tokens"][indices], device=device, dtype=torch.float32),
        torch.as_tensor(data["scalars"][indices], device=device, dtype=torch.float32),
        torch.as_tensor(data["square_indices"][indices], device=device, dtype=torch.long),
        torch.as_tensor(data["letter_ids"][indices], device=device, dtype=torch.long),
        torch.as_tensor(data["blank_flags"][indices], device=device, dtype=torch.long),
        torch.as_tensor(data["action_features"][indices], device=device, dtype=torch.float32),
        torch.as_tensor(data["outcome"][indices].astype(np.int64), device=device, dtype=torch.long),
    )


def score_observed_actions(model: FactorizedValueModel, batch: tuple[torch.Tensor, ...]) -> torch.Tensor:
    board, tiles, scalars, squares, letters, blanks, action_features, _ = batch
    root_context, square_context = model.encode_root(board, tiles, scalars)
    batch_size = squares.shape[0]
    row = torch.arange(batch_size, device=squares.device)[:, None]
    indices = squares.clamp_min(0)
    gathered = square_context[row, indices]
    gathered = (gathered * (squares >= 0).unsqueeze(-1)).sum(dim=1)
    active_tiles = (squares != -1).unsqueeze(-1)
    letter_vector = (model.played_tile(letters.clamp_min(0)) * active_tiles).sum(dim=1)
    blank_vector = (model.blank_flag(blanks) * active_tiles).sum(dim=1)
    action = torch.cat((root_context, gathered, letter_vector, blank_vector, action_features), dim=-1)
    return model.action_head(action)


def _group_means(losses: np.ndarray, game_ids: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    unique, inverse = np.unique(game_ids, return_inverse=True)
    sums = np.bincount(inverse, weights=losses, minlength=len(unique))
    counts = np.bincount(inverse, minlength=len(unique))
    return unique, sums / counts


def evaluate_model(model: FactorizedValueModel, data: dict[str, np.ndarray], device: torch.device,
                   batch_size: int = 128, deadline: float | None = None) -> dict[str, Any]:
    model.eval()
    losses = np.empty(len(data["outcome"]), dtype=np.float64)
    correct = np.empty(len(losses), dtype=np.uint8)
    with torch.inference_mode():
        for start in range(0, len(losses), batch_size):
            if deadline is not None and time.monotonic() >= deadline:
                raise TimeoutError("M664 validation evaluation reached the aggregate training cap")
            idx = np.arange(start, min(start + batch_size, len(losses)))
            batch = _batch(data, idx, device)
            logits = score_observed_actions(model, batch)
            row_losses = F.cross_entropy(logits, batch[-1], reduction="none")
            losses[idx] = row_losses.detach().cpu().double().numpy()
            correct[idx] = (logits.argmax(dim=-1) == batch[-1]).byte().cpu().numpy()
    groups, game_losses = _group_means(losses, data["game_id"])
    _, game_correct = _group_means(correct.astype(np.float64), data["game_id"])
    return {
        "nll_game_weighted": float(game_losses.mean()),
        "accuracy_game_weighted": float(game_correct.mean()),
        "games": int(len(groups)),
        "decisions": int(len(losses)),
        "game_ids": groups,
        "game_nll": game_losses,
    }


def evaluate_baseline(model: nn.Module, data: dict[str, np.ndarray]) -> dict[str, Any]:
    x = torch.as_tensor(data["baseline"], dtype=torch.double)
    y = torch.as_tensor(data["outcome"].astype(np.int64), dtype=torch.long)
    with torch.inference_mode():
        logits = model(x)
        losses = F.cross_entropy(logits, y, reduction="none").numpy()
        correct = (logits.argmax(1) == y).numpy().astype(np.float64)
    groups, game_losses = _group_means(losses, data["game_id"])
    _, game_correct = _group_means(correct, data["game_id"])
    return {
        "nll_game_weighted": float(game_losses.mean()),
        "accuracy_game_weighted": float(game_correct.mean()),
        "games": int(len(groups)), "decisions": int(len(losses)),
        "game_ids": groups, "game_nll": game_losses,
    }


def fit_baseline(train: dict[str, np.ndarray]) -> nn.Module:
    model = nn.Linear(4, 3, dtype=torch.double)
    nn.init.zeros_(model.weight)
    nn.init.zeros_(model.bias)
    optimizer = torch.optim.LBFGS(
        model.parameters(), lr=1.0, max_iter=200, line_search_fn="strong_wolfe"
    )
    x = torch.as_tensor(train["baseline"], dtype=torch.double)
    y = torch.as_tensor(train["outcome"].astype(np.int64), dtype=torch.long)

    def closure() -> torch.Tensor:
        optimizer.zero_grad()
        logits = model(x)
        loss = F.cross_entropy(logits, y) + 1e-4 * model.weight.square().sum() / 2
        loss.backward()
        return loss

    optimizer.step(closure)
    model.eval()
    return model


def verify_frozen_training_inputs(train_path: Path, validation_path: Path,
                                 implementation_freeze: Path = IMPLEMENTATION_FREEZE,
                                 input_freeze: Path = INPUT_FREEZE) -> None:
    implementation = json.loads(implementation_freeze.read_text(encoding="utf-8"))
    if implementation.get("status") != "FROZEN_BEFORE_COLLECTION_AND_LABEL_ACCESS":
        raise ValueError("M664 implementation freeze is invalid")
    for item in implementation.get("source_files", []):
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 frozen source changed: {item['path']}")
    frozen_data = json.loads(input_freeze.read_text(encoding="utf-8"))
    if frozen_data.get("status") != "FROZEN_BEFORE_TRAINING_LABEL_ACCESS":
        raise ValueError("M664 training data-input freeze is invalid")
    for item in frozen_data.get("data_files", []):
        path = REPO / item["path"]
        if not path.is_file() or sha256(path) != item["sha256"]:
            raise ValueError(f"M664 frozen raw data changed: {item['path']}")
    for dataset_path in (train_path, validation_path):
        audit_path = dataset_path.with_suffix(".audit.json")
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        if audit.get("status") != "PASS" or audit.get("dataset_sha256") != sha256(dataset_path):
            raise ValueError(f"M664 target dataset audit/hash mismatch: {dataset_path}")


def _train_one(seed: int, train: dict[str, np.ndarray], validation: dict[str, np.ndarray],
               device: torch.device, deadline: float) -> dict[str, Any]:
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)
    model = FactorizedValueModel().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
    best = math.inf
    best_accuracy = None
    best_epoch = None
    best_path = CHECKPOINT_DIR / f"M664_init{seed}_best.pt"
    history = []
    started = time.monotonic()
    n = len(train["outcome"])
    for epoch in range(10):
        model.train()
        permutation = np.arange(n)
        np.random.default_rng(66410 + epoch).shuffle(permutation)
        epoch_loss = []
        for start in range(0, n, 256):
            if time.monotonic() >= deadline:
                return {"seed": seed, "status": "CAP_INCOMPLETE", "history": history,
                        "best_path": str(best_path) if best_path.is_file() else None,
                        "best_validation_nll": best if math.isfinite(best) else None,
                        "elapsed_seconds": time.monotonic() - started}
            indices = permutation[start:start + 256]
            batch = _batch(train, indices, device)
            optimizer.zero_grad(set_to_none=True)
            logits = score_observed_actions(model, batch)
            loss = F.cross_entropy(logits, batch[-1])
            if not torch.isfinite(loss):
                raise FloatingPointError("non-finite M664 training loss")
            loss.backward()
            optimizer.step()
            epoch_loss.append(float(loss.detach().cpu()))
        try:
            validation_score = evaluate_model(model, validation, device, deadline=deadline)
        except TimeoutError:
            return {"seed": seed, "status": "CAP_INCOMPLETE", "history": history,
                    "best_path": str(best_path) if best_path.is_file() else None,
                    "best_validation_nll": best if math.isfinite(best) else None,
                    "elapsed_seconds": time.monotonic() - started}
        history.append({
            "epoch": epoch + 1, "train_nll": float(np.mean(epoch_loss)),
            "validation_game_weighted_nll": validation_score["nll_game_weighted"],
            "validation_accuracy": validation_score["accuracy_game_weighted"],
        })
        if validation_score["nll_game_weighted"] < best:
            best = validation_score["nll_game_weighted"]
            best_accuracy = validation_score["accuracy_game_weighted"]
            best_epoch = epoch + 1
            torch.save({"state_dict": model.state_dict(), "seed": seed,
                        "epoch": epoch + 1, "validation_nll": best,
                        "validation_accuracy": best_accuracy}, best_path)
    return {"seed": seed, "status": "COMPLETE", "best_path": str(best_path),
            "best_validation_nll": best, "best_validation_accuracy": best_accuracy,
            "best_epoch": best_epoch, "history": history,
            "elapsed_seconds": time.monotonic() - started}


def train(train_path: Path = TRAIN_PATH, validation_path: Path = VALIDATION_PATH,
          result_path: Path = RESULT_PATH, cap_seconds: float = CAP_SECONDS,
          implementation_freeze: Path = IMPLEMENTATION_FREEZE,
          input_freeze: Path = INPUT_FREEZE) -> dict[str, Any]:
    if result_path.exists():
        raise FileExistsError(f"refusing to overwrite M664 result: {result_path}")
    verify_frozen_training_inputs(train_path, validation_path, implementation_freeze, input_freeze)
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    device = _device()
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    train_data = load_dataset(train_path)
    validation_data = load_dataset(validation_path)
    baseline = fit_baseline(train_data)
    baseline_path = CHECKPOINT_DIR / "M664_baseline.pt"
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
    torch.save(baseline.state_dict(), baseline_path)
    baseline_validation = evaluate_baseline(baseline, validation_data)
    del baseline_validation["game_ids"], baseline_validation["game_nll"]

    deadline = time.monotonic() + cap_seconds
    runs = []
    for seed in INIT_SEEDS:
        run = _train_one(seed, train_data, validation_data, device, deadline)
        runs.append(run)
        if run["status"] != "COMPLETE":
            break
    complete = len(runs) == len(INIT_SEEDS) and all(run["status"] == "COMPLETE" for run in runs)
    selected = None
    validation_metrics = None
    if complete:
        selected = min(runs, key=lambda row: (row["best_validation_nll"], row["seed"]))
        validation_metrics = {
            "nll_game_weighted": selected["best_validation_nll"],
            "accuracy_game_weighted": selected["best_validation_accuracy"],
            "selected_epoch": selected["best_epoch"],
            "games": int(len(np.unique(validation_data["game_id"]))),
            "decisions": int(len(validation_data["outcome"])),
        }
    result = {
        "experiment_id": "M-664", "status": "COMPLETE" if complete else "INCOMPLETE_CAP",
        "interpretation": "PREDICTION_ADEQUACY_ONLY_NO_STRENGTH_INFERENCE",
        "device": str(device), "cap_seconds": cap_seconds, "runs": runs,
        "selected_seed": selected["seed"] if selected else None,
        "selected_checkpoint": selected["best_path"] if selected else None,
        "training_rows": len(train_data["outcome"]), "training_games": int(len(np.unique(train_data["game_id"]))),
        "validation_rows": len(validation_data["outcome"]), "validation_games": int(len(np.unique(validation_data["game_id"]))),
        "baseline_validation": baseline_validation, "model_validation": validation_metrics,
        "training_data_sha256": sha256(train_path), "validation_data_sha256": sha256(validation_path),
        "baseline_checkpoint_sha256": sha256(baseline_path),
        "peak_cuda_memory_bytes": torch.cuda.max_memory_allocated(device) if device.type == "cuda" else None,
        "elapsed_training_seconds": cap_seconds - max(0.0, deadline - time.monotonic()),
    }
    result_path.parent.mkdir(parents=True, exist_ok=True)
    result_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, default=TRAIN_PATH)
    parser.add_argument("--validation", type=Path, default=VALIDATION_PATH)
    parser.add_argument("--result", type=Path, default=RESULT_PATH)
    parser.add_argument("--cap-seconds", type=float, default=CAP_SECONDS)
    parser.add_argument("--freeze", type=Path, default=IMPLEMENTATION_FREEZE)
    parser.add_argument("--input-freeze", type=Path, default=INPUT_FREEZE)
    args = parser.parse_args()
    print(json.dumps(train(args.train, args.validation, args.result, args.cap_seconds,
                          args.freeze, args.input_freeze), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
