"""One-shot M-416 compact spatial occupancy signal check; never reads test data."""
from __future__ import annotations

import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

import torch


ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
SPLITS = {
    "training": ["training-01", "training-02", "training-03", "training-04"],
    "validation": ["validation-01", "validation-02"],
}
EXPECTED_HASHES = {
    "training-01": "48ccd757e6f69b21e3dcac4117f1ea21f1301cd23ba276da84dcdebbf694c093",
    "training-02": "1b0427a5abe900e99e063f43b0f2c72fec316b6308a733235acad5cfcb3df2cf",
    "training-03": "fa8e029214d3b16ac4a6a1f15082b938107adc84e3821b613e42408c0d5a0d49",
    "training-04": "cdfb70c050fe67086b1d4cb61eb78d31614fc8ddec2dbe7b7a1a4e329e68efa4",
    "validation-01": "1e088aa966d026e43c6df97de17c307d53373769b9d0da2c50b5e313eaf17cef",
    "validation-02": "86c68d50ca915e6fd351178d76bbd9a9e085da9d15f91c16fec05cd0a0b62db6",
}


def cells(board):
    if not isinstance(board, list) or len(board) != 15 or any(len(x) != 15 for x in board):
        raise ValueError("unexpected 15x15 board encoding")
    return {(r, c): board[r][c] for r in range(15) for c in range(15)}


def load_split(split):
    rows, game_spreads = [], {}
    for batch in SPLITS[split]:
        manifest_path = VAULT / f"M-300_{batch}_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        trace_path = VAULT / "traces" / f"M-300_{batch}.jsonl"
        raw = trace_path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != EXPECTED_HASHES[batch] or digest != manifest["data_sha256"]:
            raise ValueError(f"frozen trace hash mismatch: {batch}")
        if not all(g.get("complete") for g in manifest["games"]):
            raise ValueError(f"incomplete game in {batch}")
        for g in manifest["games"]:
            game_spreads[(g["seed"], g["game_index"])] = g["score_search"] - g["score_macondo"]
        for line in raw.decode("utf-8").splitlines():
            rows.append(json.loads(line))
    return rows, game_spreads


def make_examples(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["seed"], row["game_index"], row["search_seat"])].append(row)
    examples = []
    skipped_out_of_pool = 0
    bad_alignment = 0
    for (seed, game, _seat), sequence in groups.items():
        sequence.sort(key=lambda x: x["turn_index"])
        for i in range(len(sequence) - 1):
            row, nxt = sequence[i], sequence[i + 1]
            if not row.get("teacher_action_in_pool"):
                skipped_out_of_pool += 1
                continue
            chosen = [c for c in row["candidates"] if c.get("teacher_chosen")]
            if len(chosen) != 1 or chosen[0]["candidate_id"] != row["teacher_action_id"]:
                bad_alignment += 1
                continue
            placements = chosen[0].get("placements", [])
            if not placements:
                continue
            before = cells(row["public_state"]["board"])
            for p in placements:
                key = (p["row"], p["column"])
                if before[key] != ".":
                    raise ValueError("teacher placement overwrites occupied cell")
                before[key] = p["letter"].lower() if p.get("blank") else p["letter"]
            after = cells(nxt["public_state"]["board"])
            if any(before[k] != "." and after[k] != before[k] for k in before):
                raise ValueError("nonmonotone transition")
            y = [float(before[k] == "." and after[k] != ".") for k in before]
            occupied = {k for k, v in before.items() if v != "."}
            row_occ, col_occ = [0] * 15, [0] * 15
            for r, c in occupied:
                row_occ[r] += 1
                col_occ[c] += 1
            features = []
            for r in range(15):
                for c in range(15):
                    neighbors = sum((rr, cc) in occupied for rr in range(max(0, r-1), min(15, r+2))
                                    for cc in range(max(0, c-1), min(15, c+2)) if (rr, cc) != (r, c))
                    nearest = min((abs(r-rr) + abs(c-cc) for rr, cc in occupied), default=30)
                    features.append([
                        r / 14, c / 14, float((r, c) in occupied), neighbors / 8,
                        row_occ[r] / 15, col_occ[c] / 15, min(nearest, 15) / 15,
                        row["public_state"]["bag_count"] / 100,
                        len(occupied) / 225,
                        max(-1.0, min(1.0, (row["public_state"]["scores"][0] - row["public_state"]["scores"][1]) / 1000)),
                    ])
            examples.append({"key": (seed, game), "x": features, "y": y})
    return examples, {"skipped_out_of_pool_transitions": skipped_out_of_pool, "in_pool_alignment_errors": bad_alignment}


def brier_per_game(examples, probs):
    totals = defaultdict(list)
    offset = 0
    for ex in examples:
        pp = probs[offset:offset + 225]
        offset += 225
        loss = sum((p - y) ** 2 for p, y in zip(pp, ex["y"])) / 225
        totals[ex["key"]].append(loss)
    return {k: sum(v) / len(v) for k, v in totals.items()}


def interval(values, seed=4160001, draws=10000):
    rng = random.Random(seed)
    vals = list(values)
    boot = [sum(rng.choices(vals, k=len(vals))) / len(vals) for _ in range(draws)]
    boot.sort()
    return [boot[int(0.025 * draws)], boot[int(0.975 * draws)]]


def main():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    tr_rows, tr_spreads = load_split("training")
    va_rows, va_spreads = load_split("validation")
    tr, tr_audit = make_examples(tr_rows)
    va, va_audit = make_examples(va_rows)
    train_games = {x["key"] for x in tr}
    val_games = {x["key"] for x in va}
    if train_games & val_games:
        raise ValueError("train/validation game leakage")
    if len(tr) < 150 or len(va) < 60 or len(val_games) < 7:
        raise ValueError("preregistered minimum sample gate failed")

    X = torch.tensor([square for ex in tr for square in ex["x"]], dtype=torch.float64)
    Y = torch.tensor([y for ex in tr for y in ex["y"]], dtype=torch.float64).unsqueeze(1)
    prevalence = float(Y.mean())
    model = torch.nn.Linear(X.shape[1], 1, dtype=torch.float64)
    torch.manual_seed(416001)
    with torch.no_grad():
        model.weight.zero_()
        model.bias.fill_(0.0)
    opt = torch.optim.Adam(model.parameters(), lr=0.03, weight_decay=0.001)
    for _ in range(250):
        opt.zero_grad(set_to_none=True)
        loss = torch.nn.functional.binary_cross_entropy_with_logits(model(X), Y)
        loss.backward()
        opt.step()

    VX = torch.tensor([square for ex in va for square in ex["x"]], dtype=torch.float64)
    with torch.no_grad():
        model_probs = torch.sigmoid(model(VX)).flatten().tolist()
    base_probs = [prevalence] * len(model_probs)
    model_game = brier_per_game(va, model_probs)
    base_game = brier_per_game(va, base_probs)
    game_keys = sorted(model_game)
    diffs = [model_game[k] - base_game[k] for k in game_keys]
    mean_diff = sum(diffs) / len(diffs)
    ci = interval(diffs)
    result = {
        "schema_version": 1,
        "experiment_id": "M-416",
        "status": "COMPLETE",
        "protocol": "M-416_spatial_occupancy_signal_preregistration.md",
        "test_data_opened": False,
        "strength_evaluation": False,
        "training_rows": len(tr_rows), "validation_rows": len(va_rows),
        "training_transitions": len(tr), "validation_transitions": len(va),
        "training_game_groups": len(train_games), "validation_game_groups": len(val_games),
        "training_target_prevalence": prevalence,
        "training_integrity": tr_audit, "validation_integrity": va_audit,
        "validation_game_brier": {
            str(k): {"model": model_game[k], "constant": base_game[k], "difference": model_game[k] - base_game[k]}
            for k in game_keys
        },
        "primary_model_minus_constant_game_macro_brier": mean_diff,
        "game_cluster_bootstrap_95": ci,
        "feasibility_signal_gate": bool(mean_diff <= -0.002 and ci[1] < 0),
        "model": {"kind": "shared linear logistic occupancy head", "features": 10, "epochs": 250,
                  "learning_rate": 0.03, "weight_decay": 0.001, "seed": 416001,
                  "dtype": "float64", "torch_version": torch.__version__},
        "limitations": ["Eight validation game groups provide weak uncertainty resolution.",
                        "Spatial targets omit hidden rack/draw identities and are not move value.",
                        "No playing-strength claim; no model deployment."],
    }
    out = VAULT / "M-416_spatial_occupancy_signal_results.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
