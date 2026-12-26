"""Outcome-conditioned spatial supervision for a compact Scrabble value net.

This is an independent M1373 development model. It reuses M1243's public
post-action representation and adds square targets conditioned on which side
eventually wins. No Macondo source or model weights are used.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F

import m1243_spatial_value as base


class OutcomeSpatialValueNet(base.SpatialValueNet):
    def __init__(self) -> None:
        super().__init__()
        self.opp_win_square = nn.Linear(64, 1)
        self.self_win_square = nn.Linear(64, 1)

    def forward(self, batch: dict[str, torch.Tensor]) -> tuple[torch.Tensor, ...]:
        board = (self.tile_embedding(batch["tile"])
                 + self.owner_embedding(batch["owner"])
                 + self.premium_embedding(batch["premium"])
                 + self.square_embedding(self.square_ids)[None, :, :])
        tiles = (self.rack_tile_embedding(self.tile_ids)[None, :, :]
                 + self.tile_counts_projection(batch["tile_counts"]))
        state = self.global_projection(batch["globals"])[:, None, :]
        encoded = self.encoder(torch.cat((state, board, tiles), dim=1))
        squares = encoded[:, 1:226]
        return (self.wdl(encoded[:, 0]), self.opp_square(squares).squeeze(-1),
                self.self_square(squares).squeeze(-1),
                self.opp_win_square(squares).squeeze(-1),
                self.self_win_square(squares).squeeze(-1))


def _game_rows(game: dict[str, Any]) -> list[dict[str, Any]]:
    rows = base.examples_from_game(game)
    for row in rows:
        # WDL is actor-relative: 0 means the next opponent won; 2 means this
        # actor won. Conditional heads train only on their corresponding games.
        row["opp_win_mask"] = float(row["wdl"] == 0 and row["opp_mask"] > 0)
        row["self_win_mask"] = float(row["wdl"] == 2 and row["self_mask"] > 0)
    return rows


def _batch(data: dict[str, np.ndarray], indices: np.ndarray | torch.Tensor) -> dict[str, torch.Tensor]:
    return base._torch_batch(data, indices)


def _masked_square_loss(logits: torch.Tensor, target: torch.Tensor,
                        mask: torch.Tensor, indices: torch.Tensor) -> torch.Tensor:
    per_row = F.binary_cross_entropy_with_logits(logits, target[indices], reduction="none").mean(dim=1)
    selected = mask[indices]
    return (per_row * selected).sum() / selected.sum().clamp_min(1.0)


def fit_model(rows: list[dict[str, Any]], *, supervision: str, seed: int,
              epochs: int = 12) -> OutcomeSpatialValueNet:
    if not rows:
        raise ValueError("training rows are empty")
    if supervision not in ("none", "unconditional", "outcome"):
        raise ValueError(f"unknown supervision mode {supervision!r}")
    torch.manual_seed(seed)
    torch.set_num_threads(min(4, max(1, os.cpu_count() or 1)))
    model = OutcomeSpatialValueNet().cpu()
    data = base._stack(rows)
    labels = torch.as_tensor([row["wdl"] for row in rows], dtype=torch.long)
    opp = torch.as_tensor(np.stack([row["next_opp"] for row in rows]), dtype=torch.float32)
    self_ = torch.as_tensor(np.stack([row["next_self"] for row in rows]), dtype=torch.float32)
    masks = {name: torch.as_tensor([row[name] for row in rows], dtype=torch.float32)
             for name in ("opp_mask", "self_mask", "opp_win_mask", "self_win_mask")}
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
    rng = torch.Generator(device="cpu").manual_seed(seed)
    model.train()
    for _ in range(epochs):
        order = torch.randperm(len(rows), generator=rng)
        for start in range(0, len(rows), 128):
            indices = order[start:start + 128]
            outputs = model(_batch(data, indices))
            loss = F.cross_entropy(outputs[0], labels[indices])
            if supervision == "unconditional":
                losses = (
                    _masked_square_loss(outputs[1], opp, masks["opp_mask"], indices),
                    _masked_square_loss(outputs[2], self_, masks["self_mask"], indices),
                )
                loss = loss + 0.15 * sum(losses)
            elif supervision == "outcome":
                # Keep total auxiliary weight equal to M1243's two-head
                # package while giving two outcome-conditioned heads equal say.
                losses = (
                    _masked_square_loss(outputs[1], opp, masks["opp_mask"], indices),
                    _masked_square_loss(outputs[2], self_, masks["self_mask"], indices),
                    _masked_square_loss(outputs[3], opp, masks["opp_win_mask"], indices),
                    _masked_square_loss(outputs[4], self_, masks["self_win_mask"], indices),
                )
                loss = loss + 0.075 * sum(losses)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
    return model.eval()


@torch.inference_mode()
def predict(model: OutcomeSpatialValueNet, rows: list[dict[str, Any]], batch_size: int = 128) -> tuple[np.ndarray, np.ndarray]:
    data = base._stack(rows)
    logits: list[np.ndarray] = []
    for start in range(0, len(rows), batch_size):
        indices = np.arange(start, min(start + batch_size, len(rows)))
        logits.append(model(_batch(data, indices))[0].numpy())
    x = np.concatenate(logits)
    x -= x.max(axis=1, keepdims=True)
    probs = np.exp(x)
    probs /= probs.sum(axis=1, keepdims=True)
    return probs, np.asarray([row["wdl"] for row in rows], dtype=np.int64)


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train", type=Path, required=True)
    parser.add_argument("--validation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=137300001)
    args = parser.parse_args()
    train = base.load_partition(args.train, "train")
    validation = base.load_partition(args.validation, "validation")
    for rows in (train, validation):
        for row in rows:
            row["opp_win_mask"] = float(row["wdl"] == 0 and row["opp_mask"] > 0)
            row["self_win_mask"] = float(row["wdl"] == 2 and row["self_mask"] > 0)
    train_seeds = {row["seed"] for row in train}
    validation_seeds = {row["seed"] for row in validation}
    if train_seeds & validation_seeds:
        raise ValueError("training/validation game seeds overlap")
    models = {
        "wdl_only": fit_model(train, supervision="none", seed=args.seed),
        "unconditional": fit_model(train, supervision="unconditional", seed=args.seed),
        "candidate": fit_model(train, supervision="outcome", seed=args.seed),
    }
    args.output.mkdir(parents=True, exist_ok=False)
    paths = {}
    for name, model in models.items():
        path = args.output / f"{name}.pt"
        torch.save({"state_dict": model.state_dict(), "supervision": name,
                    "model": "M1373_outcome_spatial_2x64x4", "seed": args.seed}, path)
        paths[name] = {"path": str(path), "sha256": _sha(path), "bytes": path.stat().st_size}
    validation_predictions = {name: predict(model, validation) for name, model in models.items()}
    c_labels = validation_predictions["wdl_only"][1]
    if any(not np.array_equal(c_labels, labels) for _, labels in validation_predictions.values()):
        raise ValueError("validation labels differ between arms")
    record = {"experiment": "M1373", "stage": "frozen_models_validation_descriptive",
              "train_games": len(train_seeds), "train_rows": len(train),
              "validation_games": len(validation_seeds), "validation_rows": len(validation),
              "train_seed_set": sorted(train_seeds), "validation_seed_set": sorted(validation_seeds),
              "train_sha256": _sha(args.train), "validation_sha256": _sha(args.validation),
              "seed": args.seed, "epochs": 12, "models": paths,
              "validation_metrics": {name: base.metrics(prediction[0], prediction[1])
                                     for name, prediction in validation_predictions.items()},
              "validation_used_for_stopping_or_tuning": False}
    result_path = args.output / "fit.json"
    result_path.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
