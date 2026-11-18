"""Train paired M657 value-only and spatial-auxiliary transformers.

This runner opens only training.npz and validation.npz. It has no test path.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


class SquareValueTransformer(nn.Module):
    def __init__(self, spatial: bool):
        super().__init__()
        self.spatial = spatial
        self.board_projection = nn.Linear(85, 192)
        self.tile_letter = nn.Embedding(27, 24)
        self.tile_projection = nn.Linear(26, 192)
        self.game_projection = nn.Linear(72, 192)
        self.cls = nn.Parameter(torch.zeros(1, 1, 192))
        self.position = nn.Parameter(torch.zeros(1, 254, 192))
        layer = nn.TransformerEncoderLayer(
            d_model=192, nhead=6, dim_feedforward=768, dropout=0.0,
            activation="gelu", batch_first=True, norm_first=True,
        )
        self.trunk = nn.TransformerEncoder(layer, num_layers=8, enable_nested_tensor=False)
        self.value_head = nn.Linear(192, 3)
        self.spatial_heads = nn.ModuleList([nn.Linear(192, 1) for _ in range(4)]) if spatial else None
        nn.init.normal_(self.position, mean=0.0, std=0.02)
        nn.init.normal_(self.cls, mean=0.0, std=0.02)

    def forward(self, board: torch.Tensor, tiles: torch.Tensor, scalars: torch.Tensor):
        # The 27×2 tile-count values are appended to a 24-wide learned tile ID.
        ids = torch.arange(27, device=board.device).unsqueeze(0).expand(board.shape[0], -1)
        tile_features = torch.cat((self.tile_letter(ids), tiles.float()), dim=-1)
        tile_tokens = self.tile_projection(tile_features)
        board_tokens = self.board_projection(board.float())
        game_token = self.game_projection(scalars).unsqueeze(1)
        cls = self.cls.expand(board.shape[0], -1, -1)
        tokens = torch.cat((cls, board_tokens, tile_tokens, game_token), dim=1)
        tokens = self.trunk(tokens + self.position)
        value = self.value_head(tokens[:, 0])
        spatial = None
        if self.spatial:
            square_tokens = tokens[:, 1:226]
            spatial = torch.cat([head(square_tokens).squeeze(-1).unsqueeze(1)
                                 for head in self.spatial_heads], dim=1)
        return value, spatial


def _load(path: Path):
    archive = np.load(path, allow_pickle=False)
    return {key: archive[key] for key in archive.files}


def _groups(game_ids: np.ndarray):
    result = defaultdict(list)
    for i, game_id in enumerate(game_ids.astype(str)):
        result[game_id].append(i)
    return result


def _sample_indices(groups, rng: np.random.Generator, per_game: int = 6):
    selected = []
    for key in sorted(groups):
        rows = np.asarray(groups[key], dtype=np.int64)
        selected.extend(rng.choice(rows, size=min(per_game, len(rows)), replace=False).tolist())
    rng.shuffle(selected)
    return np.asarray(selected, dtype=np.int64)


def _batch(data, indices, device):
    return (
        torch.as_tensor(data["board_planes"][indices], device=device),
        torch.as_tensor(data["tile_tokens"][indices], device=device),
        torch.as_tensor(data["scalars"][indices], device=device),
    )


@torch.no_grad()
def _evaluate(model, data, device, batch_size=50):
    model.eval()
    probs_by_game = defaultdict(list)
    targets_by_game = defaultdict(list)
    groups = _groups(data["game_id"])
    for game_id in sorted(groups):
        rows = np.asarray(groups[game_id], dtype=np.int64)
        for start in range(0, len(rows), batch_size):
            idx = rows[start:start + batch_size]
            b, t, s = _batch(data, idx, device)
            logits, _ = model(b, t, s)
            probs_by_game[game_id].extend(torch.softmax(logits, dim=-1).cpu().numpy())
            targets_by_game[game_id].extend(data["outcome"][idx].astype(np.int64))
    scores = {}
    for game_id, probs in probs_by_game.items():
        p = np.asarray(probs, dtype=np.float64)
        y = np.asarray(targets_by_game[game_id], dtype=np.int64)
        one_hot = np.eye(3, dtype=np.float64)[y]
        scores[game_id] = float(np.mean(np.sum((p - one_hot) ** 2, axis=1)))
    return float(np.mean(list(scores.values()))), scores


def _loss(model, batch, labels, device, treatment: bool):
    b, t, s = batch
    y, placement, masks = labels
    value_logits, spatial_logits = model(b, t, s)
    value_loss = F.cross_entropy(value_logits, y.long())
    if not treatment:
        return value_loss
    bce = F.binary_cross_entropy_with_logits(spatial_logits, placement.float(), reduction="none").mean(dim=-1)
    per_head = []
    for head in range(4):
        head_mask = masks[:, head].float()
        per_head.append((bce[:, head] * head_mask).sum() / head_mask.sum().clamp_min(1.0))
    return value_loss + 0.15 * torch.stack(per_head).sum()


def _train_one(train, val, *, treatment: bool, init_seed: int, output: Path, device):
    torch.manual_seed(init_seed)
    random.seed(init_seed)
    np.random.seed(init_seed)
    model = SquareValueTransformer(spatial=treatment).to(device)
    parameter_count = sum(p.numel() for p in model.parameters())
    if parameter_count > 4_000_000:
        raise ValueError(f"model parameter cap exceeded: {parameter_count}")
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4, weight_decay=0.01)
    train_groups = _groups(train["game_id"])
    val_groups = _groups(val["game_id"])
    validation_epochs = {5, 10, 15, 20}
    best_brier = math.inf
    best_epoch = None
    best_state = None
    curve = []
    example_count = 0
    train_elapsed = 0.0
    for epoch in range(1, 21):
        rng = np.random.default_rng(65_700_000 + init_seed * 100 + epoch)
        indices = _sample_indices(train_groups, rng)
        model.train()
        epoch_loss = 0.0
        epoch_started = time.perf_counter()
        for start in range(0, len(indices), 32):
            idx = indices[start:start + 32]
            batch = _batch(train, idx, device)
            labels = (
                torch.as_tensor(train["outcome"][idx], device=device),
                torch.as_tensor(train["placement"][idx], device=device),
                torch.as_tensor(train["placement_mask"][idx], device=device),
            )
            optimizer.zero_grad(set_to_none=True)
            loss = _loss(model, batch, labels, device, treatment)
            if not torch.isfinite(loss):
                raise FloatingPointError("nonfinite training loss")
            loss.backward()
            if any(p.grad is not None and not torch.isfinite(p.grad).all() for p in model.parameters()):
                raise FloatingPointError("nonfinite gradient")
            optimizer.step()
            epoch_loss += float(loss.detach().cpu()) * len(idx)
        train_elapsed += time.perf_counter() - epoch_started
        example_count += len(indices)
        if epoch in validation_epochs:
            val_brier, _ = _evaluate(model, val, device)
            curve.append({"epoch": epoch, "train_loss": epoch_loss / len(indices), "validation_brier": val_brier})
            if val_brier < best_brier:
                best_brier = val_brier
                best_epoch = epoch
                best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if best_state is None:
        raise RuntimeError("no validation checkpoint selected")
    model.load_state_dict(best_state)
    model.eval()
    model_path = output / f"{'spatial' if treatment else 'value'}_seed{init_seed}.pt"
    torch.save(best_state, model_path)
    val_brier, val_by_game = _evaluate(model, val, device)
    return {
        "arm": "spatial" if treatment else "value_only",
        "init_seed": init_seed,
        "parameter_count": parameter_count,
        "selected_epoch": best_epoch,
        "validation_brier": val_brier,
        "validation_game_brier": val_by_game,
        "validation_curve": curve,
        "training_examples": example_count,
        "training_seconds": train_elapsed,
        "training_examples_per_second": example_count / max(1e-9, train_elapsed),
        "checkpoint": str(model_path),
    }, model


def _inference_timing(model, data, device):
    idx = np.arange(min(50, len(data["outcome"])))
    if len(idx) != 50:
        raise ValueError("inference timing requires at least 50 validation positions")
    batch = _batch(data, idx, device)
    with torch.no_grad():
        for _ in range(20):
            model(*batch)
        if device.type == "cuda":
            torch.cuda.synchronize()
        times = []
        for _ in range(100):
            start = time.perf_counter()
            model(*batch)
            if device.type == "cuda":
                torch.cuda.synchronize()
            times.append((time.perf_counter() - start) * 1000.0)
    return {"batch_size": 50, "p50_ms": float(np.percentile(times, 50)),
            "p95_ms": float(np.percentile(times, 95)), "samples": times}


def train(data_dir: Path, output: Path, timeout_seconds: float = 3600.0):
    started = time.perf_counter()
    output.mkdir(parents=True, exist_ok=False)
    train_path, val_path = data_dir / "training.npz", data_dir / "validation.npz"
    train_data, val_data = _load(train_path), _load(val_path)
    if set(np.unique(train_data["game_id"])) & set(np.unique(val_data["game_id"])):
        raise ValueError("training/validation game leakage")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type != "cuda":
        raise RuntimeError("M657 requires its preregistered Colab T4; no CPU substitution")
    torch.set_num_threads(1)
    torch.cuda.reset_peak_memory_stats()
    results = []
    treatment_models = []
    for seed in (65701, 65702, 65703):
        for treatment in (False, True):
            if time.perf_counter() - started >= timeout_seconds:
                raise TimeoutError("M657 3,600-second training cap reached")
            result, model = _train_one(
                train_data, val_data, treatment=treatment, init_seed=seed,
                output=output, device=device,
            )
            if treatment:
                result["inference_timing"] = _inference_timing(model, val_data, device)
                treatment_models.append(result)
            results.append(result)
    peak_bytes = int(torch.cuda.max_memory_allocated())
    value_examples = sum(x["training_examples"] for x in results if x["arm"] == "value_only")
    spatial_examples = sum(x["training_examples"] for x in results if x["arm"] == "spatial")
    value_seconds = sum(x["training_seconds"] for x in results if x["arm"] == "value_only")
    spatial_seconds = sum(x["training_seconds"] for x in results if x["arm"] == "spatial")
    timings = [x["inference_timing"]["samples"] for x in treatment_models]
    flat_timings = [t for group in timings for t in group]
    summary = {
        "experiment_id": "M-657",
        "status": "TRAINED_TEST_SEALED",
        "device": torch.cuda.get_device_name(0),
        "torch_version": torch.__version__,
        "train_games": len(np.unique(train_data["game_id"])),
        "validation_games": len(np.unique(val_data["game_id"])),
        "train_positions": len(train_data["outcome"]),
        "validation_positions": len(val_data["outcome"]),
        "results": results,
        "resource_summary": {
            "value_only_examples_per_second": value_examples / max(value_seconds, 1e-9),
            "spatial_examples_per_second": spatial_examples / max(spatial_seconds, 1e-9),
            "spatial_to_control_throughput_ratio": (spatial_examples / max(spatial_seconds, 1e-9)) / (value_examples / max(value_seconds, 1e-9)),
            "inference_batch50_p95_ms": float(np.percentile(flat_timings, 95)),
            "peak_gpu_bytes": peak_bytes,
            "elapsed_seconds": time.perf_counter() - started,
            "gates": {
                "spatial_examples_per_second_ge_500": spatial_examples / max(spatial_seconds, 1e-9) >= 500,
                "spatial_control_ratio_ge_0_80": (spatial_examples / max(spatial_seconds, 1e-9)) / (value_examples / max(value_seconds, 1e-9)) >= 0.80,
                "batch50_p95_le_100ms": float(np.percentile(flat_timings, 95)) <= 100,
                "peak_memory_lt_14gib": peak_bytes < 14 * 1024 ** 3,
            },
        },
        "training_file_sha256": __import__("hashlib").sha256(train_path.read_bytes()).hexdigest(),
        "validation_file_sha256": __import__("hashlib").sha256(val_path.read_bytes()).hexdigest(),
    }
    summary["resource_summary"]["all_resource_gates_pass"] = all(summary["resource_summary"]["gates"].values())
    result_path = output / "training_results.json"
    result_path.write_text(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=float, default=3600.0)
    args = parser.parse_args()
    print(json.dumps(train(args.data_dir.resolve(), args.output_dir.resolve(), args.timeout_seconds), sort_keys=True))


if __name__ == "__main__":
    main()
