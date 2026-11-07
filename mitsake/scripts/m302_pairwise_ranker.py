"""Fit/evaluate the preregistered M-302 pairwise teacher-action ranker.

This offline script hardcodes only the M-299/M-300 training and M-300
validation cohorts. It refuses test-named inputs and never opens M-301 data.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.m299_teacher_data_pilot import validate_decision_record

EXPERIMENTS = REPO / "ai-vault-scrabble" / "AI_Vault" / "experiments"
TRAIN_PATHS = (
    EXPERIMENTS / "traces" / "M-299_teacher_pilot_labeled_20265916.jsonl",
    EXPERIMENTS / "traces" / "M-300_training-01.jsonl",
    EXPERIMENTS / "traces" / "M-300_training-02.jsonl",
    EXPERIMENTS / "traces" / "M-300_training-03.jsonl",
    EXPERIMENTS / "traces" / "M-300_training-04.jsonl",
)
VALIDATION_PATHS = (
    EXPERIMENTS / "traces" / "M-300_validation-01.jsonl",
    EXPERIMENTS / "traces" / "M-300_validation-02.jsonl",
)
OUTPUT_MODEL = EXPERIMENTS / "M-302_pairwise_ranker_model.json"
OUTPUT_RESULTS = EXPERIMENTS / "M-302_pairwise_ranker_validation.json"
EPOCHS = 200
LEARNING_RATE = 0.1
L2 = 0.01


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _tile_counts(tiles: Iterable[str]) -> dict[str, int]:
    counts = {letter: 0 for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
    counts["?"] = 0
    for token in tiles:
        token = str(token).upper()
        counts[token if token == "?" else token[:1]] = counts.get(
            token if token == "?" else token[:1], 0
        ) + 1
    return counts


def _board_context(state: dict[str, Any]) -> tuple[dict[str, float], dict[str, float]]:
    board = state["board"]
    occupied = [(r, c, tile) for r, row in enumerate(board)
                for c, tile in enumerate(row) if tile != "."]
    occupied_fraction = len(occupied) / 225.0
    own_counts = _tile_counts(state.get("own_rack", []))
    scores = state.get("scores", [0, 0])
    player = int(state.get("player", 0))
    lead = max(-1.0, min(1.0, (float(scores[player]) - float(scores[1-player])) / 300.0))
    bag_fraction = max(0.0, min(1.0, float(state.get("bag_count", 0)) / 100.0))
    unseen = state.get("unseen_counts", {})
    unseen_vowels = sum(float(unseen.get(letter, 0)) for letter in "AEIOU")
    unseen_total = max(1.0, sum(float(value) for value in unseen.values()))
    contexts = {
        "ctx_bag_fraction": bag_fraction,
        "ctx_board_occupancy": occupied_fraction,
        "ctx_score_lead": lead,
        "ctx_score_behind": float(lead < -0.03),
        "ctx_score_ahead": float(lead > 0.03),
        "ctx_board_open": float(occupied_fraction < 0.25),
        "ctx_bag_endgame": float(state.get("bag_count", 0) <= 14),
    }
    state_features = {
        "state_bag_fraction": bag_fraction,
        "state_board_occupancy": occupied_fraction,
        "state_score_lead": lead,
        "state_opponent_rack_fraction": float(state.get("opponent_rack_size", 0)) / 7.0,
        "state_own_rack_vowels": sum(own_counts[x] for x in "AEIOU") / 7.0,
        "state_own_rack_blanks": own_counts["?"] / 2.0,
        "state_unseen_vowel_fraction": unseen_vowels / unseen_total,
        "state_board_blank_fraction": sum(tile.islower() for _, _, tile in occupied) / max(1, len(occupied)),
        "state_turn_progress": min(1.0, len(occupied) / 120.0),
    }
    return contexts, state_features


def _candidate_base(candidate: dict[str, Any]) -> dict[str, float]:
    leave = _tile_counts(candidate.get("leave", []))
    placements = candidate.get("placements", [])
    row = candidate.get("row")
    col = candidate.get("column")
    row_value = float(row) / 14.0 if row is not None else 0.5
    col_value = float(col) / 14.0 if col is not None else 0.5
    center = math.sqrt((row_value - 0.5) ** 2 + (col_value - 0.5) ** 2) / math.sqrt(0.5)
    score = float(candidate.get("score", 0))
    equity = float(candidate.get("static_equity", score))
    base = {
        "move_score": score / 100.0,
        "move_static_equity": equity / 100.0,
        "move_leave_value": float(candidate.get("leave_value", 0.0)) / 30.0,
        "move_exposure": float(candidate.get("exposure_penalty", 0.0)) / 30.0,
        "move_tiles_used": float(candidate.get("tiles_used", len(placements))) / 7.0,
        "move_bingo": float(bool(candidate.get("bingo", False))),
        "move_word_length": float(candidate.get("main_word_length", 0)) / 15.0,
        "move_row": row_value,
        "move_column": col_value,
        "move_center_distance": center,
        "move_vertical": float(candidate.get("direction") == "V"),
        "move_placements": len(placements) / 7.0,
        "move_leave_size": len(candidate.get("leave", [])) / 7.0,
        "move_leave_vowels": sum(leave[x] for x in "AEIOU") / 7.0,
        "move_leave_consonants": sum(leave[x] for x in "BCDFGHJKLMNPQRSTVWXYZ") / 7.0,
        "move_leave_blanks": leave["?"] / 2.0,
        "move_leave_s": leave["S"] / 2.0,
        "move_leave_q": leave["Q"],
        "move_leave_z": leave["Z"],
        "move_leave_j": leave["J"],
        "move_leave_x": leave["X"],
        "move_equity_minus_score": (equity - score) / 100.0,
    }
    return base


def feature_map(row: dict[str, Any], candidate: dict[str, Any]) -> dict[str, float]:
    contexts, state = _board_context(row["public_state"])
    base = _candidate_base(candidate)
    features = dict(base)
    features.update(state)
    features.update(contexts)
    for base_name, base_value in base.items():
        for context_name, context_value in contexts.items():
            features[f"{base_name}*{context_name}"] = base_value * context_value
    return features


def load_rows(paths: Iterable[Path], expected_split: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    group_sources: dict[tuple[int, int], str] = {}
    for path in paths:
        if "test" in path.name.lower():
            raise ValueError(f"refusing test-named input: {path.name}")
        if not path.is_file():
            raise FileNotFoundError(path)
        with path.open("r", encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                row = json.loads(line)
                validate_decision_record(row)
                if row.get("collection_id") == "M-300" and row.get("data_split") != expected_split:
                    raise ValueError(f"{path}:{line_number}: expected {expected_split} split")
                if row.get("collection_id") == "M-299" and expected_split != "training":
                    raise ValueError("M-299 pilot rows are training-only")
                candidates = row.get("candidates", [])
                chosen_count = sum(bool(c.get("teacher_chosen")) for c in candidates)
                expected_count = int(bool(row.get("teacher_action_in_pool")))
                if chosen_count != expected_count:
                    raise ValueError(f"{path}:{line_number}: teacher label mismatch")
                key = (int(row["seed"]), int(row["game_index"]))
                previous_source = group_sources.setdefault(key, str(path))
                if previous_source != str(path):
                    raise ValueError(f"game group {key} appears in multiple files")
                row["_source_path"] = str(path)
                rows.append(row)
    return rows


def _eligible_rows(rows: Iterable[dict[str, Any]], names: list[str]):
    result = []
    for row in rows:
        candidates = row.get("candidates", [])
        chosen = [i for i, candidate in enumerate(candidates) if candidate.get("teacher_chosen")]
        if len(chosen) != 1:
            continue
        vectors = [feature_map(row, candidate) for candidate in candidates]
        result.append({"row": row, "candidates": candidates, "vectors": [
            [vector[name] for name in names] for vector in vectors
        ], "chosen": chosen[0]})
    return result


def _normalizer(rows: list[dict[str, Any]], names: list[str]):
    total = 0
    sums = [0.0] * len(names)
    squares = [0.0] * len(names)
    for row in rows:
        if not row.get("teacher_action_in_pool"):
            continue
        for candidate in row.get("candidates", []):
            values = feature_map(row, candidate)
            total += 1
            for j, name in enumerate(names):
                value = values[name]
                sums[j] += value
                squares[j] += value * value
    means = [value / max(1, total) for value in sums]
    scales = []
    for j in range(len(names)):
        variance = max(0.0, squares[j] / max(1, total) - means[j] * means[j])
        scales.append(math.sqrt(variance) or 1.0)
    return means, scales


def _standardize(rows: list[dict[str, Any]], names: list[str], means: list[float], scales: list[float]):
    out = []
    for row in rows:
        vectors = []
        for candidate in row.get("candidates", []):
            values = feature_map(row, candidate)
            vectors.append([(values[name] - means[j]) / scales[j] for j, name in enumerate(names)])
        chosen = next((i for i, candidate in enumerate(row.get("candidates", [])) if candidate.get("teacher_chosen")), None)
        if chosen is not None:
            out.append({"row": row, "candidates": row["candidates"], "vectors": vectors, "chosen": chosen})
    return out


def _dot(left: list[float], right: list[float]) -> float:
    return sum(a * b for a, b in zip(left, right))


def _softplus(value: float) -> float:
    return max(value, 0.0) + math.log1p(math.exp(-abs(value)))


def _sigmoid_negative(value: float) -> float:
    if value >= 0:
        exp_value = math.exp(-value)
        return exp_value / (1.0 + exp_value)
    return 1.0 / (1.0 + math.exp(value))


def evaluate(rows: list[dict[str, Any]], weights: list[float] | None, names: list[str], means=None, scales=None):
    eligible = _standardize(rows, names, means, scales) if weights is not None else _eligible_rows(rows, names)
    per_decision = []
    for item in eligible:
        chosen = item["chosen"]
        vectors = item["vectors"]
        candidates = item["candidates"]
        if weights is None:
            # Ten equity points is the frozen logistic temperature for reporting
            # baseline pairwise log loss; it does not affect baseline ordering.
            scores = [float(c.get("static_equity", c.get("score", 0))) / 10.0 for c in candidates]
        else:
            scores = [_dot(vector, weights) for vector in vectors]
        chosen_score = scores[chosen]
        margins = [chosen_score - score for i, score in enumerate(scores) if i != chosen]
        if not margins:
            continue
        accuracy = sum(1.0 if m > 1e-12 else 0.5 if abs(m) <= 1e-12 else 0.0 for m in margins) / len(margins)
        log_loss = sum(_softplus(-m) for m in margins) / len(margins)
        order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
        reciprocal_rank = 1.0 / (order.index(chosen) + 1)
        per_decision.append({"seed": item["row"]["seed"], "accuracy": accuracy,
                             "log_loss": log_loss, "reciprocal_rank": reciprocal_rank,
                             "top1": float(order[0] == chosen), "pairs": len(margins)})
    if not per_decision:
        raise ValueError("no eligible in-pool teacher choices")
    metrics = {key: sum(item[key] for item in per_decision) / len(per_decision)
               for key in ("accuracy", "log_loss", "reciprocal_rank", "top1")}
    metrics.update({"eligible_decisions": len(per_decision),
                    "pair_count": sum(item["pairs"] for item in per_decision),
                    "seed_metrics": {str(seed): {
                        key: sum(item[key] for item in per_decision if item["seed"] == seed) /
                             sum(1 for item in per_decision if item["seed"] == seed)
                        for key in ("accuracy", "log_loss", "reciprocal_rank", "top1")
                    } for seed in sorted({item["seed"] for item in per_decision})}})
    return metrics


def fit_ranker(training_rows: list[dict[str, Any]], validation_rows: list[dict[str, Any]]):
    feature_names = sorted(feature_map(training_rows[0], training_rows[0]["candidates"][0]))
    means, scales = _normalizer(training_rows, feature_names)
    train = _standardize(training_rows, feature_names, means, scales)
    validation = _standardize(validation_rows, feature_names, means, scales)
    weights = [0.0] * len(feature_names)
    best_weights = weights.copy()
    best_epoch = 0
    best_loss = math.inf
    eligible_decisions = sum(len(item["vectors"]) > 1 for item in train)
    loss_curve = []
    for epoch in range(1, EPOCHS + 1):
        gradients = [L2 * weight for weight in weights]
        training_loss = 0.0
        for item in train:
            chosen_vector = item["vectors"][item["chosen"]]
            alternatives = [v for i, v in enumerate(item["vectors"]) if i != item["chosen"]]
            if not alternatives:
                continue
            pair_weight = 1.0 / (eligible_decisions * len(alternatives))
            chosen_score = _dot(chosen_vector, weights)
            decision_loss = 0.0
            for alternative in alternatives:
                difference = [a - b for a, b in zip(chosen_vector, alternative)]
                margin = chosen_score - _dot(alternative, weights)
                decision_loss += _softplus(-margin)
                multiplier = -_sigmoid_negative(margin) * pair_weight
                for j, value in enumerate(difference):
                    gradients[j] += multiplier * value
            training_loss += decision_loss / (eligible_decisions * len(alternatives))
        weights = [weight - LEARNING_RATE * gradient for weight, gradient in zip(weights, gradients)]
        validation_metrics = evaluate(validation_rows, weights, feature_names, means, scales)
        loss = validation_metrics["log_loss"]
        loss_curve.append({"epoch": epoch, "training_pairwise_log_loss": training_loss,
                           "validation_pairwise_log_loss": loss})
        if loss < best_loss - 1e-12:
            best_loss = loss
            best_epoch = epoch
            best_weights = weights.copy()
    baseline = evaluate(validation_rows, None, feature_names)
    model_metrics = evaluate(validation_rows, best_weights, feature_names, means, scales)
    return {
        "feature_names": feature_names,
        "means": means,
        "scales": scales,
        "weights": best_weights,
        "selected_epoch": best_epoch,
        "baseline": baseline,
        "ranker": model_metrics,
        "loss_curve": loss_curve,
        "gate_pass": (model_metrics["accuracy"] >= baseline["accuracy"] + 0.03 and
                      model_metrics["reciprocal_rank"] >= baseline["reciprocal_rank"]),
    }


def run_experiment() -> dict[str, Any]:
    if any("test" in path.name.lower() for path in (*TRAIN_PATHS, *VALIDATION_PATHS)):
        raise ValueError("M-302 input list includes a test path")
    training_rows = load_rows(TRAIN_PATHS, "training")
    validation_rows = load_rows(VALIDATION_PATHS, "validation")
    expected_training_seeds = set(range(20265916, 20265940))
    expected_validation_seeds = set(range(20265940, 20265948))
    if {int(row["seed"]) for row in training_rows} != expected_training_seeds:
        raise ValueError("training inputs do not match the frozen seed groups")
    if {int(row["seed"]) for row in validation_rows} != expected_validation_seeds:
        raise ValueError("validation inputs do not match the frozen seed groups")
    train_groups = {(int(row["seed"]), int(row["game_index"])) for row in training_rows}
    validation_groups = {(int(row["seed"]), int(row["game_index"])) for row in validation_rows}
    if train_groups & validation_groups:
        raise ValueError("training and validation game groups overlap")
    fitted = fit_ranker(training_rows, validation_rows)
    data_hashes = {str(path.name): sha256_file(path) for path in (*TRAIN_PATHS, *VALIDATION_PATHS)}
    model = {
        "experiment_id": "M-302",
        "algorithm": "linear_pairwise_logistic_full_batch_gd",
        "epochs": EPOCHS,
        "learning_rate": LEARNING_RATE,
        "l2": L2,
        "loss_curve": fitted["loss_curve"],
        "selected_epoch": fitted["selected_epoch"],
        "loss_curve": fitted["loss_curve"],
        "feature_names": fitted["feature_names"],
        "means": fitted["means"],
        "scales": fitted["scales"],
        "weights": fitted["weights"],
        "data_hashes": data_hashes,
        "training_groups": len(train_groups),
        "validation_groups": len(validation_groups),
        "replacement_test_opened": False,
    }
    OUTPUT_MODEL.write_text(json.dumps(model, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    result = {
        "experiment_id": "M-302",
        "status": "pass" if fitted["gate_pass"] else "not_demonstrated",
        "train_rows": len(training_rows),
        "validation_rows": len(validation_rows),
        "training_groups": len(train_groups),
        "validation_groups": len(validation_groups),
        "model_hash": sha256_file(OUTPUT_MODEL),
        "data_hashes": data_hashes,
        "selected_epoch": fitted["selected_epoch"],
        "validation_static_equity": fitted["baseline"],
        "validation_pairwise_ranker": fitted["ranker"],
        "gate": "pairwise_accuracy >= baseline + 0.03 and reciprocal_rank >= baseline",
        "gate_pass": fitted["gate_pass"],
        "replacement_test_opened": False,
        "strength_inference": "none; offline teacher-action ranking only",
    }
    OUTPUT_RESULTS.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), sort_keys=True))
