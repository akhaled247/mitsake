"""One-shot M-418 expanded-corpus replication; never opens sealed test data."""
from __future__ import annotations

import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

import torch


ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SPLITS = {
    "training": [f"training-{i:02d}" for i in range(1, 13)],
    "validation": [f"validation-{i:02d}" for i in range(1, 4)],
}
EXPECTED_HASHES = {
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
    "validation-01": "59fd7a166f9d0272f0c6cc39caec15355289a3bef80f3ef2430958447a6bc87f",
    "validation-02": "732850ada4f48b58d6ee14dd3b1fed76f2948e0f89b9adafce1b148d3b454594",
    "validation-03": "cdb0236ea235b593ffb675e15004634f0a9e34f85ec0b16093ed17e80437fe57",
}
EXPECTED_TEACHER = {
    "engine": "rust", "search_candidate_pool": "equity_score_union", "search_candidates": 12,
    "search_cooperative_movegen_deadline": True, "search_decision_deadline_reserve_ms": 250.0,
    "search_depth2_objective": "spread", "search_exact_endgame": True,
    "search_exact_endgame_tile_threshold": 6, "search_opponent_rack_model": "uniform",
    "search_reply_eval": "max_score", "search_rollout_depth": 2,
    "search_rollout_depth_ms_cap": 5750.0, "search_rollout_utility": "legacy",
    "search_total_decision_deadline_ms": 6000.0, "search_trials": 8,
}


def board_cells(board):
    if not isinstance(board, list) or len(board) != 15 or any(not isinstance(row, str) or len(row) != 15 for row in board):
        raise ValueError("unexpected 15x15 board encoding")
    return {(r, c): board[r][c] for r in range(15) for c in range(15)}


def load_split(split):
    rows = []
    game_keys = set()
    batch_audits = []
    for batch in SPLITS[split]:
        manifest_path = VAULT / f"M-417_{batch}_manifest.json"
        trace_path = VAULT / "traces" / f"M-417_{batch}.jsonl"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        raw = trace_path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != EXPECTED_HASHES[batch] or digest != manifest.get("data_sha256"):
            raise ValueError(f"frozen trace hash mismatch: {batch}")
        if manifest.get("status") != "complete" or manifest.get("abort_reason") is not None:
            raise ValueError(f"incomplete batch: {batch}")
        if manifest.get("split") != split or manifest.get("teacher_config") != EXPECTED_TEACHER:
            raise ValueError(f"split or teacher configuration mismatch: {batch}")
        if len(manifest["games"]) != 5 or not all(game.get("complete") for game in manifest["games"]):
            raise ValueError(f"incomplete game group: {batch}")
        batch_seeds = {game["seed"] for game in manifest["games"]}
        for game in manifest["games"]:
            key = (game["seed"], game["game_index"])
            if key in game_keys:
                raise ValueError(f"duplicate game key: {key}")
            game_keys.add(key)
        batch_rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
        if len(batch_rows) != manifest["decision_rows"]:
            raise ValueError(f"row count mismatch: {batch}")
        for row in batch_rows:
            if row.get("collection_id") != "M-417" or row.get("data_split") != split or row.get("batch_id") != batch:
                raise ValueError(f"row provenance mismatch: {batch}")
            if row.get("seed") not in batch_seeds or row.get("teacher_config") != EXPECTED_TEACHER:
                raise ValueError(f"row seed/config mismatch: {batch}")
            if len(board_cells(row["public_state"]["board"])) != 225:
                raise ValueError(f"bad board: {batch}")
        rows.extend(batch_rows)
        batch_audits.append({"batch_id": batch, "rows": len(batch_rows), "trace_sha256": digest})
    return rows, game_keys, batch_audits


def make_examples(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["seed"], row["game_index"], row["search_seat"])].append(row)
    examples = []
    skipped_out_of_pool = 0
    for key, sequence in groups.items():
        sequence.sort(key=lambda row: row["turn_index"])
        if len({row["turn_index"] for row in sequence}) != len(sequence):
            raise ValueError(f"duplicate turn index in group {key}")
        for row, nxt in zip(sequence, sequence[1:]):
            if not row["teacher_action_in_pool"]:
                skipped_out_of_pool += 1
                continue
            chosen = [c for c in row["candidates"] if c.get("teacher_chosen")]
            if len(chosen) != 1 or chosen[0]["candidate_id"] != row["teacher_action_id"]:
                raise ValueError(f"teacher action alignment failure in {key}")
            placements = chosen[0].get("placements", [])
            if not placements:
                continue
            before = board_cells(row["public_state"]["board"])
            rack = Counter(row["public_state"]["own_rack"])
            for placement in placements:
                cell = (placement["row"], placement["column"])
                if cell not in before or before[cell] != ".":
                    raise ValueError(f"teacher move overwrites board in {key}")
                letter = placement["letter"]
                tile = "?" if placement.get("blank") else letter
                if rack[tile] <= 0:
                    raise ValueError(f"teacher move exceeds own rack in {key}")
                rack[tile] -= 1
                before[cell] = letter.lower() if placement.get("blank") else letter
            after = board_cells(nxt["public_state"]["board"])
            if any(before[cell] != "." and after[cell] != before[cell] for cell in before):
                raise ValueError(f"nonmonotone board transition in {key}")
            target = [float(before[cell] == "." and after[cell] != ".") for cell in before]
            occupied = {cell for cell, value in before.items() if value != "."}
            row_occ, col_occ = [0] * 15, [0] * 15
            for r, c in occupied:
                row_occ[r] += 1
                col_occ[c] += 1
            features = []
            for r in range(15):
                for c in range(15):
                    neighbors = sum(
                        (rr, cc) in occupied
                        for rr in range(max(0, r - 1), min(15, r + 2))
                        for cc in range(max(0, c - 1), min(15, c + 2))
                        if (rr, cc) != (r, c)
                    )
                    nearest = min((abs(r - rr) + abs(c - cc) for rr, cc in occupied), default=30)
                    features.append([
                        r / 14, c / 14, float((r, c) in occupied), neighbors / 8,
                        row_occ[r] / 15, col_occ[c] / 15, min(nearest, 15) / 15,
                        row["public_state"]["bag_count"] / 100,
                        len(occupied) / 225,
                        max(-1.0, min(1.0, (row["public_state"]["scores"][0] - row["public_state"]["scores"][1]) / 1000)),
                    ])
            examples.append({"key": (row["seed"], row["game_index"]), "x": features, "y": target})
    return examples, {"skipped_out_of_pool_transitions": skipped_out_of_pool}


def brier_per_game(examples, probabilities):
    totals = defaultdict(list)
    offset = 0
    for example in examples:
        pred = probabilities[offset:offset + 225]
        offset += 225
        totals[example["key"]].append(sum((p - y) ** 2 for p, y in zip(pred, example["y"])) / 225)
    return {key: sum(values) / len(values) for key, values in totals.items()}


def bootstrap_interval(values, seed=4180001, draws=10_000):
    rng = random.Random(seed)
    values = list(values)
    samples = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(draws))
    return [samples[int(0.025 * draws)], samples[int(0.975 * draws)]]


def main():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    train_rows, train_games, train_batches = load_split("training")
    val_rows, val_games_from_manifest, val_batches = load_split("validation")
    train, train_audit = make_examples(train_rows)
    val, val_audit = make_examples(val_rows)
    train_example_games = {item["key"] for item in train}
    val_example_games = {item["key"] for item in val}
    if train_games & val_games_from_manifest:
        raise ValueError("training/validation game leakage")
    if not train_example_games <= train_games or not val_example_games <= val_games_from_manifest:
        raise ValueError("example game missing from collection manifest")
    if len(train) < 150 or len(val) < 60 or len(val_example_games) < 7:
        raise ValueError("preregistered minimum example gate failed")

    X = torch.tensor([square for ex in train for square in ex["x"]], dtype=torch.float64)
    Y = torch.tensor([target for ex in train for target in ex["y"]], dtype=torch.float64).unsqueeze(1)
    prevalence = float(Y.mean())
    model = torch.nn.Linear(X.shape[1], 1, dtype=torch.float64)
    torch.manual_seed(418001)
    with torch.no_grad():
        model.weight.zero_()
        model.bias.zero_()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.03, weight_decay=0.001)
    for _ in range(250):
        optimizer.zero_grad(set_to_none=True)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(model(X), Y)
        loss.backward()
        optimizer.step()

    VX = torch.tensor([square for ex in val for square in ex["x"]], dtype=torch.float64)
    with torch.no_grad():
        model_probs = torch.sigmoid(model(VX)).flatten().tolist()
    baseline_probs = [prevalence] * len(model_probs)
    model_game = brier_per_game(val, model_probs)
    baseline_game = brier_per_game(val, baseline_probs)
    game_keys = sorted(model_game)
    differences = [model_game[key] - baseline_game[key] for key in game_keys]
    mean_difference = sum(differences) / len(differences)
    interval = bootstrap_interval(differences)
    result = {
        "schema_version": 1,
        "experiment_id": "M-418",
        "status": "COMPLETE",
        "protocol": "M-418_expanded_spatial_signal_preregistration.md",
        "test_data_opened": False,
        "strength_evaluation": False,
        "training_rows": len(train_rows),
        "validation_rows": len(val_rows),
        "training_transitions": len(train),
        "validation_transitions": len(val),
        "training_game_groups": len(train_example_games),
        "validation_game_groups": len(val_example_games),
        "training_manifest_game_groups": len(train_games),
        "validation_manifest_game_groups": len(val_games_from_manifest),
        "training_target_prevalence": prevalence,
        "training_integrity": train_audit,
        "validation_integrity": val_audit,
        "batch_hashes": {"training": train_batches, "validation": val_batches},
        "validation_game_brier": {
            str(key): {
                "model": model_game[key], "constant": baseline_game[key],
                "difference": model_game[key] - baseline_game[key],
            }
            for key in game_keys
        },
        "primary_model_minus_constant_game_macro_brier": mean_difference,
        "game_cluster_bootstrap_95": interval,
        "feasibility_signal_gate": bool(mean_difference <= -0.002 and interval[1] < 0),
        "model": {
            "kind": "shared linear logistic occupancy head", "features": 10, "epochs": 250,
            "learning_rate": 0.03, "weight_decay": 0.001, "seed": 418001,
            "bootstrap_seed": 4180001, "bootstrap_draws": 10_000,
            "dtype": "float64", "torch_version": torch.__version__,
        },
        "limitations": [
            "Validation contains only 15 game clusters.",
            "This compact predictor is unlike the reported transformer with four auxiliary heads.",
            "Spatial targets omit hidden rack/draw identities and are not move value.",
            "No playing-strength claim; no deployment.",
        ],
    }
    out = VAULT / "M-418_expanded_spatial_signal_results.json"
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
