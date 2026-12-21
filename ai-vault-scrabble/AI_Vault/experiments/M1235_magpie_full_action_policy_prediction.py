"""M1235: grouped cross-validation of a full MAGPIE legal-play choice model."""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
TRACE = EXP / "M1089_magpie_progress.jsonl"
PREREG = EXP / "M1235_magpie_full_action_policy_prediction_preregistration.md"
OUTPUT = EXP / "M1235_magpie_full_action_policy_prediction_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.evaluate import leave_value, remaining_letters
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays, tie_key
from scrabble_engine.tiles import Tile

L2 = 1.0
FOLDS = 5
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_350_001


def board_from(rows):
    board = Board()
    for r, row in enumerate(rows):
        for c, token in enumerate(row):
            if token is None:
                continue
            board.grid[r][c] = (Tile("?", True) if token == "?" else
                                Tile(str(token).upper(), str(token).islower()))
    board.sync_placed_count()
    return board


def tile(token):
    return Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower())


def action_features(rack, move, lexicon_name):
    leave = remaining_letters(rack, move.placements)
    return [move.score / 100.0,
            leave_value(leave, lexicon_name=lexicon_name) / 20.0,
            len(move.placements) / 7.0,
            float(len(move.placements) == 7)]


def extract(events, lexicon):
    turns = [x for x in events if x.get("event_type") == "completed_decision"]
    seeds = sorted({int(x["source_seed"]) for x in turns if x.get("actor") == "MAGPIE"})
    if len(seeds) != 40:
        raise ValueError(f"M1235 expected 40 source-seed clusters, got {len(seeds)}")
    rows = []
    for turn in turns:
        if turn.get("actor") != "MAGPIE" or int(turn["public_view_before"]["bag_count"]) <= 20:
            continue
        if turn.get("move_kind") != "play":
            continue
        raw = turn["public_view_before"]
        rack_tokens = list(raw["rack"])
        if len(rack_tokens) != 7:
            raise ValueError("M1235 MAGPIE actor rack is not seven tiles")
        rack = [tile(t) for t in rack_tokens]
        board = board_from(raw["board"])
        moves = generate_plays(board, rack, lexicon)
        parsed = parse_macondo_play_line(board, turn["move"], lexicon)
        match = next((i for i, move in enumerate(moves)
                      if move.placement_key() == parsed.placement_key()), None)
        if match is None or not moves:
            raise ValueError("M1235 logged MAGPIE play absent from exact legal set")
        features = [action_features(rack, move, lexicon.name) for move in moves]
        seed = int(turn["source_seed"])
        rows.append({
            "seed": seed,
            "cluster_hash": hashlib.sha256(f"M1233-cluster|{seed}".encode()).hexdigest(),
            "row_hash": hashlib.sha256(f"M1235|{seed}|{turn['magpie_seat']}|{turn['turn_index']}".encode()).hexdigest(),
            "phase": "middle" if int(raw["bag_count"]) <= 45 else "early",
            "features": features,
            "chosen_index": match,
        })
    if not rows:
        raise ValueError("M1235 exact legal-play cohort is empty")
    return rows, seeds


def scales_for(rows, columns):
    values = [action[ci] for row in rows for action in row["features"] for ci in columns]
    d = len(columns)
    means, scales = [], []
    for j in range(d):
        col = [row["features"][i][columns[j]] for row in rows for i in range(len(row["features"]))]
        mu = sum(col) / len(col)
        sd = math.sqrt(sum((x - mu) ** 2 for x in col) / len(col))
        means.append(mu); scales.append(sd if sd > 1e-10 else 1.0)
    return means, scales


def transformed(rows, columns, means, scales):
    return [[[(action[c] - means[j]) / scales[j] for j, c in enumerate(columns)]
             for action in row["features"]] for row in rows]


def solve_linear(matrix, vector):
    a = [list(row) + [vector[i]] for i, row in enumerate(matrix)]
    n = len(vector)
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-12:
            raise ArithmeticError("M1235 singular Newton Hessian")
        a[col], a[pivot] = a[pivot], a[col]
        div = a[col][col]
        a[col] = [x / div for x in a[col]]
        for r in range(n):
            if r == col:
                continue
            factor = a[r][col]
            a[r] = [x - factor * y for x, y in zip(a[r], a[col])]
    return [a[i][-1] for i in range(n)]


def objective(rows, xs, beta):
    loss = 0.5 * L2 * sum(x * x for x in beta)
    grad = [L2 * x for x in beta]
    d = len(beta)
    hess = [[L2 if i == j else 0.0 for j in range(d)] for i in range(d)]
    for row, actions in zip(rows, xs):
        logits = [sum(b * x for b, x in zip(beta, action)) for action in actions]
        top = max(logits)
        expv = [math.exp(z - top) for z in logits]
        denom = sum(expv)
        probs = [v / denom for v in expv]
        loss += top + math.log(denom) - logits[row["chosen_index"]]
        mean = [sum(p * action[j] for p, action in zip(probs, actions)) for j in range(d)]
        for j in range(d):
            grad[j] += mean[j] - actions[row["chosen_index"]][j]
            for k in range(d):
                hess[j][k] += sum(p * (action[j] - mean[j]) * (action[k] - mean[k])
                                  for p, action in zip(probs, actions))
    return loss, grad, hess


def fit(rows, columns):
    means, scales = scales_for(rows, columns)
    xs = transformed(rows, columns, means, scales)
    beta = [0.0] * len(columns)
    converged = False
    for iteration in range(1, 61):
        loss, grad, hess = objective(rows, xs, beta)
        delta = solve_linear(hess, grad)
        rate = 1.0
        while rate > 1e-8:
            candidate = [b - rate * d for b, d in zip(beta, delta)]
            new_loss, _, _ = objective(rows, xs, candidate)
            if new_loss <= loss:
                beta = candidate
                break
            rate *= 0.5
        if max(map(abs, delta)) * rate < 1e-8:
            converged = True
            break
    if not converged:
        raise RuntimeError("M1235 conditional-logit fit did not converge")
    return {"coefficients": beta, "means": means, "scales": scales, "columns": list(columns),
            "iterations": iteration, "converged": True}


def predict_probs(features, model):
    columns = model["columns"]
    logits = [sum(model["coefficients"][j] *
                  ((action[c] - model["means"][j]) / model["scales"][j])
                  for j, c in enumerate(columns)) for action in features]
    top = max(logits)
    weights = [math.exp(z - top) for z in logits]
    total = sum(weights)
    return [x / total for x in weights]


def bootstrap(rows):
    by = defaultdict(list)
    for row in rows:
        by[row["cluster_hash"]].append(row["nll_reduction"])
    clusters = sorted(by)
    rng = random.Random(BOOTSTRAP_SEED)
    means = []
    for _ in range(BOOTSTRAP_REPLICATES):
        sample = [rng.choice(clusters) for _ in clusters]
        values = [x for cluster in sample for x in by[cluster]]
        means.append(sum(values) / len(values))
    means.sort()
    return [means[int(0.025 * len(means))], means[min(len(means) - 1, int(0.975 * len(means)))]]


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    started = time.perf_counter()
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    lexpath = Path(default_lexicon_path())
    lexhash = hashlib.sha256(lexpath.read_bytes()).hexdigest()
    lexicon = get_cached_lexicon(str(lexpath))
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    rows, seeds = extract(events, lexicon)
    fold_for = {seed: index // 8 for index, seed in enumerate(sorted(seeds))}
    predictions, folds = [], []
    for fold in range(FOLDS):
        train = [r for r in rows if fold_for[r["seed"]] != fold]
        test = [r for r in rows if fold_for[r["seed"]] == fold]
        baseline = fit(train, (0,))
        candidate = fit(train, (0, 1, 2, 3))
        folds.append({"fold": fold, "heldout_cluster_hashes": sorted({r["cluster_hash"] for r in test}),
                      "training_decisions": len(train), "heldout_decisions": len(test),
                      "baseline": baseline, "candidate": candidate})
        for row in test:
            p0 = predict_probs(row["features"], baseline)
            p1 = predict_probs(row["features"], candidate)
            chosen = row["chosen_index"]
            predictions.append({"row_hash": row["row_hash"], "cluster_hash": row["cluster_hash"],
                                "phase": row["phase"], "fold": fold,
                                "baseline_nll": -math.log(max(p0[chosen], 1e-300)),
                                "candidate_nll": -math.log(max(p1[chosen], 1e-300)),
                                "nll_reduction": math.log(max(p1[chosen], 1e-300) /
                                                           max(p0[chosen], 1e-300)),
                                "baseline_top1": int(max(range(len(p0)), key=lambda i: p0[i]) == chosen),
                                "candidate_top1": int(max(range(len(p1)), key=lambda i: p1[i]) == chosen)})
    interval = bootstrap(predictions)
    mean_gain = sum(r["nll_reduction"] for r in predictions) / len(predictions)
    phases = {}
    for phase in ("early", "middle"):
        subset = [r for r in predictions if r["phase"] == phase]
        phases[phase] = {"decisions": len(subset),
                         "mean_nll_reduction": sum(r["nll_reduction"] for r in subset) / len(subset),
                         "baseline_top1": sum(r["baseline_top1"] for r in subset) / len(subset),
                         "candidate_top1": sum(r["candidate_top1"] for r in subset) / len(subset)}
    result = {"experiment": "M1235", "status": "CLUSTER_HELDOUT_FULL_ACTION_POLICY_PREDICTION",
              "trace_sha256": trace_hash, "preregistration_sha256": prereg_hash,
              "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "lexicon": {"filename": lexpath.name, "sha256": lexhash},
              "decisions": len(predictions), "clusters": len(seeds), "folds": folds,
              "mean_nll_reduction": mean_gain, "cluster_bootstrap_95": interval,
              "baseline_top1": sum(r["baseline_top1"] for r in predictions) / len(predictions),
              "candidate_top1": sum(r["candidate_top1"] for r in predictions) / len(predictions),
              "phase_results": phases, "heldout_predictions": predictions,
              "bootstrap_replicates": BOOTSTRAP_REPLICATES, "bootstrap_seed": BOOTSTRAP_SEED,
              "elapsed_seconds": round(time.perf_counter() - started, 3)}
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("decisions", "clusters", "mean_nll_reduction",
                                             "cluster_bootstrap_95", "baseline_top1", "candidate_top1",
                                             "phase_results", "elapsed_seconds")}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
