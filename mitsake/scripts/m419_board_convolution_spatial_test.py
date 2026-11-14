"""One-shot M-419 board-convolution spatial test; never reads M-417 validation."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import torch
from torch import nn


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "mitsake"))
from scrabble_engine.board import PREMIUMS  # noqa: E402

VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRAIN_BATCHES = [f"training-{i:02d}" for i in range(1, 13)]
TEST_BATCHES = [f"test-{i:02d}" for i in range(1, 4)]
EXPECTED_TRAIN_HASHES = {
    "training-01": "2ddc4fdb2f9afec4448f2da09f195df7cfea19b7214a5bfddd1aa1e4d53f25d9",
    "training-02": "4584782e66ba6f34476aae452b51fe9c97db9366b9624f7bfe6fb0f7bc7a2b99",
    "training-03": "3be273f9be2509a76578ac8537483c80f09406110c1898104f5435ea55ac4c0b",
    "training-04": "09102e9a80446b6212ca6ae52dff385b6a0fae307a016b2d746e1a4556725010",
    "training-05": "d34e4bf2581f360de8d93f6f5545ef7aa34cac8561ee2fc748bde13da3989823",
    "training-06": "98d65ae1af90da6a7503a2730c38f37d228b2339fb73b35b19d051a37e53251f",
    "training-07": "52eef521f49a11f74371b4a97021b7d15d5d515c9a41c610c36143adec1bd2fd",
    "training-08": "acc093a9a2ab416ca9ee71c2def8cffdc7b333906e0ca9a1648bc7ee1f9ea371",
    "training-09": "33f0cb750528260e1fea6027ca1fe8217b39bf439eb04ef4496ff1c20a4510d1",
    "training-10": "d386f317475c9e0f7a2193fa7e23ba643bff1490c09879392c7364f8cd32dc3f",
    "training-11": "c6eec7c3b8fc10a2376ef8762d94e65281bf8d4f54191c6888a65827b90f3aa3",
    "training-12": "7fda0044ea0842effe7d0d193d0258b4f19bb9ad8c46e581ec0697ee932bb2cf",
}
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
PREMIUM_INDEX = {"DL": 0, "TL": 1, "DW": 2, "TW": 3}


def board_cells(board):
    if not isinstance(board, list) or len(board) != 15 or any(not isinstance(row, str) or len(row) != 15 for row in board):
        raise ValueError("unexpected 15x15 board encoding")
    return {(r, c): board[r][c] for r in range(15) for c in range(15)}


def load_batches(split, batch_ids):
    rows, game_groups, audits = [], set(), []
    for batch in batch_ids:
        manifest_path = VAULT / f"M-417_{batch}_manifest.json"
        trace_path = VAULT / "traces" / f"M-417_{batch}.jsonl"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        raw = trace_path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        expected = EXPECTED_TRAIN_HASHES.get(batch)
        if expected is not None and digest != expected:
            raise ValueError(f"frozen training hash mismatch: {batch}")
        if digest != manifest.get("data_sha256"):
            raise ValueError(f"manifest trace hash mismatch: {batch}")
        if manifest.get("status") != "complete" or manifest.get("abort_reason") is not None:
            raise ValueError(f"incomplete batch: {batch}")
        if manifest.get("split") != split or len(manifest.get("games", [])) != 5:
            raise ValueError(f"batch identity/count mismatch: {batch}")
        expected_seeds = (
            list(range(20267165 + (int(batch[-2:]) - 1) * 5, 20267170 + (int(batch[-2:]) - 1) * 5))
            if split == "training"
            else list(range(20267240 + (int(batch[-2:]) - 1) * 5, 20267245 + (int(batch[-2:]) - 1) * 5))
        )
        if [game["seed"] for game in manifest["games"]] != expected_seeds:
            raise ValueError(f"unexpected seed block: {batch}")
        if not all(game.get("complete") for game in manifest["games"]):
            raise ValueError(f"incomplete game in {batch}")
        for game in manifest["games"]:
            key = (game["seed"], game["game_index"])
            if key in game_groups:
                raise ValueError(f"duplicate game group: {key}")
            game_groups.add(key)
        batch_rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
        if len(batch_rows) != manifest.get("decision_rows"):
            raise ValueError(f"decision row count mismatch: {batch}")
        for row in batch_rows:
            if row.get("collection_id") != "M-417" or row.get("data_split") != split or row.get("batch_id") != batch:
                raise ValueError(f"row source mismatch: {batch}")
            board_cells(row["public_state"]["board"])
        rows.extend(batch_rows)
        audits.append({"batch_id": batch, "rows": len(batch_rows), "trace_sha256": digest})
    return rows, game_groups, audits


def feature_tensor(row, placements):
    state = row["public_state"]
    board = board_cells(state["board"])
    rack = Counter(state["own_rack"])
    for p in placements:
        cell = (p["row"], p["column"])
        if cell not in board or board[cell] != ".":
            raise ValueError("teacher placement overwrites board")
        tile = "?" if p.get("blank") else p["letter"]
        if rack[tile] <= 0:
            raise ValueError("teacher placement exceeds own rack")
        rack[tile] -= 1
        board[cell] = p["letter"].lower() if p.get("blank") else p["letter"]

    x = torch.zeros((91, 15, 15), dtype=torch.float32)
    letter_index = {letter: i for i, letter in enumerate(LETTERS)}
    for (r, c), value in board.items():
        if value != ".":
            x[letter_index["?" if value.islower() else value], r, c] = 1.0
    for r in range(15):
        for c in range(15):
            premium = PREMIUMS[r][c]
            if premium in PREMIUM_INDEX:
                x[27 + PREMIUM_INDEX[premium], r, c] = 1.0
    unseen = state["unseen_counts"]
    own = Counter(state["own_rack"])
    for i, letter in enumerate(LETTERS):
        x[31 + i, :, :] = float(unseen.get(letter, 0)) / 100.0
        x[58 + i, :, :] = float(own.get(letter, 0)) / 7.0
    player = state["player"]
    scores = state["scores"]
    scalars = [
        float(state["bag_count"]) / 100.0,
        float(state["opponent_rack_size"]) / 7.0,
        max(-1.0, min(1.0, (scores[player] - scores[1 - player]) / 1000.0)),
        float(player),
        max(0.0, min(1.0, float(state["consecutive_zeros"]) / 6.0)),
        sum(value != "." for value in board.values()) / 225.0,
    ]
    for j, value in enumerate(scalars):
        x[85 + j, :, :] = value
    return x


def make_examples(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["seed"], row["game_index"], row["search_seat"])].append(row)
    examples, skipped = [], 0
    for group_key, sequence in groups.items():
        sequence.sort(key=lambda row: row["turn_index"])
        for row, nxt in zip(sequence, sequence[1:]):
            if not row["teacher_action_in_pool"]:
                skipped += 1
                continue
            chosen = [c for c in row["candidates"] if c.get("teacher_chosen")]
            if len(chosen) != 1 or chosen[0]["candidate_id"] != row["teacher_action_id"]:
                raise ValueError(f"teacher action alignment failure: {group_key}")
            placements = chosen[0].get("placements", [])
            if not placements:
                continue
            x = feature_tensor(row, placements)
            after = board_cells(nxt["public_state"]["board"])
            before = board_cells(state_after(row["public_state"]["board"], placements))
            if any(before[cell] != "." and after[cell] != before[cell] for cell in before):
                raise ValueError(f"nonmonotone transition: {group_key}")
            y = torch.tensor(
                [[float(before[(r, c)] == "." and after[(r, c)] != ".") for c in range(15)] for r in range(15)],
                dtype=torch.float32,
            )
            examples.append({"key": (row["seed"], row["game_index"]), "x": x, "y": y})
    return examples, {"skipped_out_of_pool_transitions": skipped}


def state_after(board_rows, placements):
    board = board_cells(board_rows)
    for p in placements:
        cell = (p["row"], p["column"])
        if cell not in board or board[cell] != ".":
            raise ValueError("teacher placement overwrites board")
        board[cell] = p["letter"].lower() if p.get("blank") else p["letter"]
    rows = []
    for r in range(15):
        rows.append("".join(board[(r, c)] for c in range(15)))
    return rows


def augment_examples(examples):
    xs, ys, game_keys = [], [], []
    for example in examples:
        x, y = example["x"], example["y"]
        for rotations in range(4):
            xr = torch.rot90(x, rotations, dims=(-2, -1))
            yr = torch.rot90(y, rotations, dims=(-2, -1))
            xs.append(xr)
            ys.append(yr)
            game_keys.append(example["key"])
            xs.append(torch.flip(xr, dims=(-1,)))
            ys.append(torch.flip(yr, dims=(-1,)))
            game_keys.append(example["key"])
    return torch.stack(xs), torch.stack(ys), game_keys


def per_game_brier(examples, probabilities):
    scores = defaultdict(list)
    for example, probs in zip(examples, probabilities):
        scores[example["key"]].append(float(((probs - example["y"]) ** 2).mean()))
    return {key: sum(values) / len(values) for key, values in scores.items()}


def bootstrap_interval(values, seed=4190001, draws=10_000):
    rng = random.Random(seed)
    values = list(values)
    sampled = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(draws))
    return [sampled[int(0.025 * draws)], sampled[int(0.975 * draws)]]


class SpatialCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.body = nn.Sequential(
            nn.Conv2d(91, 16, kernel_size=3, padding=1), nn.ReLU(),
            nn.Conv2d(16, 16, kernel_size=3, padding=1), nn.ReLU(),
            nn.Conv2d(16, 1, kernel_size=1),
        )

    def forward(self, x):
        return self.body(x).squeeze(1)


def main():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(419001)
    train_rows, train_games, train_batches = load_batches("training", TRAIN_BATCHES)
    test_rows, test_games, test_batches = load_batches("test", TEST_BATCHES)
    if train_games & test_games:
        raise ValueError("training/test game leakage")
    train, train_integrity = make_examples(train_rows)
    test, test_integrity = make_examples(test_rows)
    if len(train) < 150 or len(test) < 60 or len({ex["key"] for ex in test}) < 7:
        raise ValueError("preregistered minimum sample gate failed")

    train_x, train_y, _ = augment_examples(train)
    test_x = torch.stack([ex["x"] for ex in test])
    test_y = torch.stack([ex["y"] for ex in test])
    prevalence = float(train_y.mean())
    model = SpatialCNN()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001, weight_decay=0.001)
    generator = torch.Generator().manual_seed(419001)
    for _epoch in range(50):
        order = torch.randperm(len(train_y), generator=generator)
        model.train()
        for start in range(0, len(order), 64):
            indices = order[start:start + 64]
            logits = model(train_x[indices])
            loss = nn.functional.binary_cross_entropy_with_logits(logits, train_y[indices])
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()

    model.eval()
    with torch.no_grad():
        test_probs = torch.sigmoid(model(test_x))
    model_game = per_game_brier(test, list(test_probs))
    baseline_game = per_game_brier(test, [torch.full_like(ex["y"], prevalence) for ex in test])
    keys = sorted(model_game)
    differences = [model_game[key] - baseline_game[key] for key in keys]
    mean_difference = sum(differences) / len(differences)
    interval = bootstrap_interval(differences)
    parameter_count = sum(parameter.numel() for parameter in model.parameters())
    result = {
        "schema_version": 1,
        "experiment_id": "M-419",
        "status": "COMPLETE",
        "protocol": "M-419_board_convolution_spatial_test_preregistration.md",
        "validation_data_opened": False,
        "test_data_opened": True,
        "strength_evaluation": False,
        "training_rows": len(train_rows),
        "test_rows": len(test_rows),
        "training_transitions": len(train),
        "test_transitions": len(test),
        "training_game_groups": len(train_games),
        "test_game_groups": len({ex["key"] for ex in test}),
        "training_target_prevalence": prevalence,
        "training_integrity": train_integrity,
        "test_integrity": test_integrity,
        "batch_hashes": {"training": train_batches, "test": test_batches},
        "test_game_brier": {
            str(key): {"model": model_game[key], "constant": baseline_game[key], "difference": model_game[key] - baseline_game[key]}
            for key in keys
        },
        "primary_model_minus_constant_game_macro_brier": mean_difference,
        "game_cluster_bootstrap_95": interval,
        "feasibility_signal_gate": bool(mean_difference <= -0.002 and interval[1] < 0),
        "model": {
            "kind": "two-layer 16-channel spatial CNN with per-square logits",
            "parameters": parameter_count,
            "input_planes": 91,
            "d4_augmentations": 8,
            "epochs": 50,
            "batch_size": 64,
            "optimizer": "Adam",
            "learning_rate": 0.001,
            "weight_decay": 0.001,
            "seed": 419001,
            "bootstrap_seed": 4190001,
            "bootstrap_draws": 10_000,
            "dtype": "float32",
            "device": "cpu",
            "torch_version": torch.__version__,
        },
        "limitations": [
            "Only 15 independent test game groups.",
            "The CNN is trained on Mitsake's 60-game teacher corpus, far smaller than the external transformer corpus.",
            "Spatial predictability is not move value or playing strength.",
            "M-417 test is retired after this one evaluation.",
        ],
    }
    out = VAULT / "M-419_board_convolution_spatial_test_results.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
