"""Compact CPU transformer with auxiliary next-action square supervision."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.board import PREMIUMS
from scrabble_engine.tiles import DISTRIBUTION

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
PREMIUM_ID = {"": 0, "DL": 1, "TL": 2, "DW": 3, "TW": 4}
PREMIUMS_FLAT = np.asarray([PREMIUM_ID[x] for row in PREMIUMS for x in row], dtype=np.int64)
TOTAL_TILES = np.asarray([DISTRIBUTION[x] for x in LETTERS], dtype=np.int16)
SEQUENCE = 1 + 225 + 27


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def added_squares(before: str, after: str) -> np.ndarray:
    if len(before) != 225 or len(after) != 225:
        raise ValueError("board must contain 225 cells")
    result = np.zeros(225, dtype=np.float32)
    for i, (old, new) in enumerate(zip(before, after)):
        if old == "." and new != ".":
            result[i] = 1.0
        elif old != new:
            raise ValueError(f"board removed or changed an existing tile at square {i}")
    return result


def _board_ids(board: str) -> np.ndarray:
    ids = np.zeros(225, dtype=np.int64)
    for i, char in enumerate(board):
        if char == ".":
            continue
        letter = char.upper()
        if letter not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            raise ValueError(f"invalid board tile {char!r}")
        ids[i] = 27 if char.islower() else 1 + ord(letter) - ord("A")
    return ids


def _rack_and_unseen(board: str, rack: list[str]) -> tuple[np.ndarray, np.ndarray]:
    rack_counts = Counter(str(tile).upper() for tile in rack)
    if len(rack) > 7 or any(tile not in LETTERS for tile in rack_counts):
        raise ValueError("invalid actor rack")
    board_counts = Counter("?" if char.islower() else char for char in board if char != ".")
    counts = np.asarray([rack_counts[x] for x in LETTERS], dtype=np.float32)
    unseen = TOTAL_TILES.astype(np.int16) - np.asarray([board_counts[x] for x in LETTERS], dtype=np.int16) - counts.astype(np.int16)
    if (unseen < 0).any():
        raise ValueError("public board/rack exceed the standard tile distribution")
    return counts / 7.0, unseen.astype(np.float32) / 100.0


def examples_from_game(game: dict[str, Any]) -> list[dict[str, Any]]:
    rows = game["rows"]
    examples: list[dict[str, Any]] = []
    owners = np.zeros(225, dtype=np.int8)
    prior_board = "." * 225
    boards: list[str] = []
    owners_by_row: list[np.ndarray] = []
    for row in rows:
        board = row["board"]
        new = added_squares(prior_board, board)
        owners[new.astype(bool)] = int(row["actor"]) + 1
        boards.append(board)
        owners_by_row.append(owners.copy())
        prior_board = board

    for i, row in enumerate(rows):
        actor = int(row["actor"])
        board = boards[i]
        if len(board) != 225 or len(row["rack"]) > 7:
            raise ValueError("invalid M1243 row shape")
        owner_abs = owners_by_row[i]
        owner_rel = np.where(owner_abs == actor + 1, 1,
                             np.where(owner_abs == (1 - actor) + 1, 2, 0)).astype(np.int64)
        next_opp = np.zeros(225, dtype=np.float32)
        next_self = np.zeros(225, dtype=np.float32)
        opp_mask = 0.0
        self_mask = 0.0
        if i + 1 < len(rows):
            if int(rows[i + 1]["actor"]) != 1 - actor:
                raise ValueError("unexpected actor sequence in generated game")
            next_opp = added_squares(board, boards[i + 1])
            opp_mask = 1.0
        if i + 2 < len(rows):
            if int(rows[i + 2]["actor"]) == actor:
                next_self = added_squares(boards[i + 1], boards[i + 2])
                self_mask = 1.0
        rack_counts, unseen_counts = _rack_and_unseen(board, row["rack"])
        scores = row["scores"]
        score_me, score_opp = int(scores[actor]), int(scores[1 - actor])
        rack_chars = [str(t).upper() for t in row["rack"]]
        kind = str(row.get("kind", "play"))
        globals_ = np.asarray([
            (score_me - score_opp) / 500.0,
            score_me / 500.0,
            score_opp / 500.0,
            int(row["bag"]) / 100.0,
            board.count(".") / 225.0,
            int(row.get("ply", i)) / 180.0,
            len(rack_chars) / 7.0,
            sum(t in "AEIOU" for t in rack_chars) / 7.0,
            rack_chars.count("S") / 2.0,
            rack_chars.count("?") / 2.0,
            float(kind == "play"), float(kind == "exchange"), float(kind == "pass"),
        ], dtype=np.float32)
        wdl = int(row["wdl"])
        examples.append({
            "seed": int(game["seed"]),
            "tile": _board_ids(board),
            "owner": owner_rel,
            "premium": PREMIUMS_FLAT.copy(),
            "tile_counts": np.stack((rack_counts, unseen_counts), axis=1),
            "globals": globals_,
            "wdl": {-1: 0, 0: 1, 1: 2}[wdl],
            "next_opp": next_opp,
            "next_self": next_self,
            "opp_mask": opp_mask,
            "self_mask": self_mask,
        })
    return examples


def load_partition(path: Path, expected_split: str) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    seen: set[int] = set()
    completed_games = 0
    with path.open(encoding="utf-8") as f:
        header = json.loads(next(f))["header"]
        if header.get("experiment") != "M1243" or header.get("split") != expected_split:
            raise ValueError(f"unexpected partition header in {path}")
        expected_games = int(header["games"])
        for line in f:
            if not line.strip():
                continue
            game = json.loads(line)
            if (game.get("split") != expected_split or not game.get("rows")
                    or game.get("seed") is None or game.get("plies", 0) < 1):
                raise ValueError("partition contains wrong-split or empty game")
            seed = int(game["seed"])
            if seed in seen:
                raise ValueError("duplicate game seed inside partition")
            seen.add(seed)
            completed_games += 1
            result.extend(examples_from_game(game))
    if not result or completed_games != expected_games:
        raise ValueError(f"incomplete partition: expected {expected_games} games, got {completed_games}")
    return result


def _stack(rows: list[dict[str, Any]]) -> dict[str, np.ndarray]:
    return {key: np.stack([row[key] for row in rows]) for key in
            ("tile", "owner", "premium", "tile_counts", "globals", "next_opp", "next_self")}
    # Scalar fields are intentionally kept separate from tensor inputs.


class SpatialValueNet(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        width = 64
        self.tile_embedding = nn.Embedding(28, width)
        self.owner_embedding = nn.Embedding(3, width)
        self.premium_embedding = nn.Embedding(5, width)
        self.square_embedding = nn.Embedding(225, width)
        self.rack_tile_embedding = nn.Embedding(27, width)
        self.tile_counts_projection = nn.Linear(2, width)
        self.global_projection = nn.Linear(13, width)
        block = nn.TransformerEncoderLayer(
            d_model=width, nhead=4, dim_feedforward=128, dropout=0.1,
            activation="gelu", batch_first=True, norm_first=True,
        )
        self.encoder = nn.TransformerEncoder(block, num_layers=2, enable_nested_tensor=False)
        self.wdl = nn.Sequential(nn.LayerNorm(width), nn.Linear(width, 3))
        self.opp_square = nn.Linear(width, 1)
        self.self_square = nn.Linear(width, 1)
        self.register_buffer("square_ids", torch.arange(225, dtype=torch.long), persistent=False)
        self.register_buffer("tile_ids", torch.arange(27, dtype=torch.long), persistent=False)

    def forward(self, batch: dict[str, torch.Tensor]) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        board = (self.tile_embedding(batch["tile"])
                 + self.owner_embedding(batch["owner"])
                 + self.premium_embedding(batch["premium"])
                 + self.square_embedding(self.square_ids)[None, :, :])
        tiles = (self.rack_tile_embedding(self.tile_ids)[None, :, :]
                 + self.tile_counts_projection(batch["tile_counts"]))
        state = self.global_projection(batch["globals"])[:, None, :]
        encoded = self.encoder(torch.cat((state, board, tiles), dim=1))
        return self.wdl(encoded[:, 0]), self.opp_square(encoded[:, 1:226]).squeeze(-1), self.self_square(encoded[:, 1:226]).squeeze(-1)


def _torch_batch(data: dict[str, np.ndarray], indices: np.ndarray | torch.Tensor) -> dict[str, torch.Tensor]:
    return {key: torch.as_tensor(value[indices], dtype=torch.long if key in ("tile", "owner", "premium") else torch.float32)
            for key, value in data.items()}


def fit_model(rows: list[dict[str, Any]], *, auxiliary: bool, seed: int, epochs: int = 12) -> SpatialValueNet:
    torch.manual_seed(seed)
    torch.set_num_threads(min(4, max(1, os.cpu_count() or 1)))
    model = SpatialValueNet().cpu()
    data = _stack(rows)
    labels = torch.as_tensor([row["wdl"] for row in rows], dtype=torch.long)
    opp = torch.as_tensor(np.stack([row["next_opp"] for row in rows]), dtype=torch.float32)
    self_ = torch.as_tensor(np.stack([row["next_self"] for row in rows]), dtype=torch.float32)
    opp_mask = torch.as_tensor([row["opp_mask"] for row in rows], dtype=torch.float32)
    self_mask = torch.as_tensor([row["self_mask"] for row in rows], dtype=torch.float32)
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
    rng = torch.Generator(device="cpu").manual_seed(seed)
    model.train()
    for _ in range(epochs):
        order = torch.randperm(len(rows), generator=rng)
        for start in range(0, len(rows), 128):
            indices = order[start:start + 128]
            batch = _torch_batch(data, indices)
            wdl_logits, opp_logits, self_logits = model(batch)
            loss = F.cross_entropy(wdl_logits, labels[indices])
            if auxiliary:
                op_loss = F.binary_cross_entropy_with_logits(opp_logits, opp[indices], reduction="none").mean(dim=1)
                me_loss = F.binary_cross_entropy_with_logits(self_logits, self_[indices], reduction="none").mean(dim=1)
                op_den = opp_mask[indices].sum().clamp_min(1.0)
                me_den = self_mask[indices].sum().clamp_min(1.0)
                loss = loss + 0.15 * ((op_loss * opp_mask[indices]).sum() / op_den
                                      + (me_loss * self_mask[indices]).sum() / me_den)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
    return model.eval()


@torch.inference_mode()
def predict(model: SpatialValueNet, rows: list[dict[str, Any]], batch_size: int = 128) -> tuple[np.ndarray, np.ndarray]:
    data = _stack(rows)
    logits: list[np.ndarray] = []
    for start in range(0, len(rows), batch_size):
        indices = np.arange(start, min(start + batch_size, len(rows)))
        wdl, _, _ = model(_torch_batch(data, indices))
        logits.append(wdl.numpy())
    x = np.concatenate(logits)
    x -= x.max(axis=1, keepdims=True)
    probs = np.exp(x)
    probs /= probs.sum(axis=1, keepdims=True)
    labels = np.asarray([row["wdl"] for row in rows], dtype=np.int64)
    return probs, labels


def per_game_logloss(probs: np.ndarray, labels: np.ndarray, rows: list[dict[str, Any]]) -> dict[int, float]:
    losses = -np.log(np.clip(probs[np.arange(len(labels)), labels], 1e-8, 1.0))
    grouped: dict[int, list[float]] = {}
    for row, value in zip(rows, losses):
        grouped.setdefault(int(row["seed"]), []).append(float(value))
    return {seed: float(np.mean(values)) for seed, values in grouped.items()}


def metrics(probs: np.ndarray, labels: np.ndarray) -> dict[str, Any]:
    losses = -np.log(np.clip(probs[np.arange(len(labels)), labels], 1e-8, 1.0))
    return {"rows": int(len(labels)), "mean_wdl_logloss": float(losses.mean()),
            "wdl_accuracy": float(np.mean(np.argmax(probs, axis=1) == labels)),
            "class_counts_loss_draw_win": np.bincount(labels, minlength=3).tolist()}


def latency_ms(model: SpatialValueNet, rows: list[dict[str, Any]], batch_size: int) -> float:
    sample = _stack(rows[:batch_size])
    batch = _torch_batch(sample, np.arange(len(rows[:batch_size])))
    with torch.inference_mode():
        for _ in range(10):
            model(batch)
        started = time.perf_counter()
        for _ in range(50):
            model(batch)
        elapsed = time.perf_counter() - started
    return elapsed * 1000.0 / 50.0


def compare(control: dict[int, float], candidate: dict[int, float], *, bootstrap_seed: int = 124303001,
            replicates: int = 20_000) -> dict[str, Any]:
    seeds = sorted(set(control) & set(candidate))
    if len(seeds) != len(control) or len(seeds) != len(candidate):
        raise ValueError("control/candidate game seed sets differ")
    delta = np.asarray([control[s] - candidate[s] for s in seeds], dtype=np.float64)
    rng = np.random.default_rng(bootstrap_seed)
    indices = rng.integers(0, len(seeds), size=(replicates, len(seeds)))
    samples = delta[indices].mean(axis=1)
    return {"games": len(seeds), "mean_logloss_improvement": float(delta.mean()),
            "relative_improvement": float(delta.mean() / np.mean([control[s] for s in seeds])),
            "ci95": np.quantile(samples, [0.025, 0.975]).tolist(),
            "per_game": {str(s): float(d) for s, d in zip(seeds, delta)}}


def save_model(path: Path, model: SpatialValueNet, auxiliary: bool) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "auxiliary": auxiliary,
                "model": "M1243_square_tile_transformer_2x64x4", "seed": 124300001}, path)
    return sha(path)


def fit_command(args: argparse.Namespace) -> None:
    train = load_partition(args.train, "train")
    val = load_partition(args.validation, "validation")
    train_seeds = {row["seed"] for row in train}
    val_seeds = {row["seed"] for row in val}
    if train_seeds & val_seeds:
        raise ValueError("train/validation game seeds overlap")
    control = fit_model(train, auxiliary=False, seed=124300001)
    candidate = fit_model(train, auxiliary=True, seed=124300001)
    control_hash = save_model(args.output / "control.pt", control, False)
    candidate_hash = save_model(args.output / "candidate.pt", candidate, True)
    c_probs, c_labels = predict(control, val)
    a_probs, a_labels = predict(candidate, val)
    if not np.array_equal(c_labels, a_labels):
        raise ValueError("validation label mismatch")
    c_ll = per_game_logloss(c_probs, c_labels, val)
    a_ll = per_game_logloss(a_probs, a_labels, val)
    record = {"experiment": "M1243", "stage": "models_frozen_validation_descriptive",
              "train_games": len(train_seeds), "train_rows": len(train),
              "validation_games": len(val_seeds), "validation_rows": len(val),
              "train_seed_set": sorted(train_seeds), "validation_seed_set": sorted(val_seeds),
              "control_sha256": control_hash, "candidate_sha256": candidate_hash,
              "train_sha256": sha(args.train), "validation_sha256": sha(args.validation),
              "validation_logloss_control": float(np.mean(list(c_ll.values())),),
              "validation_logloss_candidate": float(np.mean(list(a_ll.values())),),
              "validation_games_used_for_stopping_or_tuning": False}
    args.output.mkdir(parents=True, exist_ok=True)
    args.result.parent.mkdir(parents=True, exist_ok=True)
    with args.result.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps(record, indent=2, allow_nan=False))


def evaluate_command(args: argparse.Namespace) -> None:
    fit_result = json.loads(args.fit_result.read_text(encoding="utf-8"))
    if fit_result.get("stage") != "models_frozen_validation_descriptive":
        raise ValueError("models were not frozen by the registered fit procedure")
    control_path, candidate_path = args.model_dir / "control.pt", args.model_dir / "candidate.pt"
    if sha(control_path) != fit_result.get("control_sha256") or sha(candidate_path) != fit_result.get("candidate_sha256"):
        raise ValueError("model hash differs from frozen fit record")
    control = SpatialValueNet(); candidate = SpatialValueNet()
    control.load_state_dict(torch.load(control_path, map_location="cpu", weights_only=True)["state_dict"])
    candidate.load_state_dict(torch.load(candidate_path, map_location="cpu", weights_only=True)["state_dict"])
    control.eval(); candidate.eval()
    rows = load_partition(args.heldout, "heldout")
    heldout_seeds = {row["seed"] for row in rows}
    if heldout_seeds & (set(fit_result["train_seed_set"]) | set(fit_result["validation_seed_set"])):
        raise ValueError("held-out game seed overlaps development data")
    if len(heldout_seeds) != 400:
        raise ValueError(f"registered held-out game count is 400, got {len(heldout_seeds)}")
    c_probs, c_labels = predict(control, rows); a_probs, a_labels = predict(candidate, rows)
    if not np.array_equal(c_labels, a_labels):
        raise ValueError("held-out label mismatch")
    c_game = per_game_logloss(c_probs, c_labels, rows)
    a_game = per_game_logloss(a_probs, a_labels, rows)
    result = {"experiment": "M1243", "stage": "heldout_complete",
              "heldout_sha256": sha(args.heldout), "rows": len(rows),
              "control": metrics(c_probs, c_labels),
              "candidate": metrics(a_probs, a_labels),
              "control_per_game_logloss": c_game,
              "candidate_per_game_logloss": a_game,
              "cpu_latency_ms_single_control": latency_ms(control, rows, 1),
              "cpu_latency_ms_single_candidate": latency_ms(candidate, rows, 1),
              "cpu_latency_ms_batch12_control": latency_ms(control, rows, 12),
              "cpu_latency_ms_batch12_candidate": latency_ms(candidate, rows, 12),
              "model_parameters": sum(p.numel() for p in candidate.parameters()),
              "model_bytes_each": {"control": control_path.stat().st_size,
                                   "candidate": candidate_path.stat().st_size}}
    result["comparison"] = compare(c_game, a_game)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "control" and k != "candidate"},
                     indent=2, allow_nan=False))


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    fit = sub.add_parser("fit")
    fit.add_argument("--train", type=Path, required=True)
    fit.add_argument("--validation", type=Path, required=True)
    fit.add_argument("--output", type=Path, required=True)
    fit.add_argument("--result", type=Path, required=True)
    fit.set_defaults(func=fit_command)
    ev = sub.add_parser("evaluate")
    ev.add_argument("--heldout", type=Path, required=True)
    ev.add_argument("--model-dir", type=Path, required=True)
    ev.add_argument("--fit-result", type=Path, required=True)
    ev.add_argument("--output", type=Path, required=True)
    ev.set_defaults(func=evaluate_command)
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
