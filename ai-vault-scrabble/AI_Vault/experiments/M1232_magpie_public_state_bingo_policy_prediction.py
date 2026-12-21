"""M1232: cluster-held-out prediction of MAGPIE bingo selection."""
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
PREREG = EXP / "M1232_magpie_public_state_bingo_policy_prediction_preregistration.md"
OUTPUT = EXP / "M1232_magpie_public_state_bingo_policy_prediction_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.tiles import Tile

FEATURE_NAMES = (
    "mid_phase", "bag_count_over_100", "magpie_score_margin_over_200",
    "board_occupied_over_100", "consecutive_zeros_over_6",
    "mitsake_rack_vowels_over_7", "mitsake_rack_blanks",
    "mitsake_rack_face_value_over_40",
)
L2 = 1.0
MAX_ITERATIONS = 50
TOLERANCE = 1e-8
FOLDS = 5
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_320_001


def board_from(raw: list) -> Board:
    if len(raw) != 15 or any(len(row) != 15 for row in raw):
        raise ValueError("invalid public board dimensions")
    board = Board()
    for r, row in enumerate(raw):
        for c, token in enumerate(row):
            if token is not None:
                token = str(token)
                board.grid[r][c] = Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
    board.sync_placed_count()
    return board


def rack_features(tokens: list[str]) -> tuple[float, float, float]:
    if len(tokens) != 7:
        raise ValueError(f"expected Mitsake rack of seven tiles, got {len(tokens)}")
    tiles = [Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower()) for token in tokens]
    vowels = sum(not tile.is_blank and tile.letter in "AEIOU" for tile in tiles)
    blanks = sum(tile.is_blank for tile in tiles)
    points = sum(tile.value for tile in tiles)
    return vowels / 7.0, float(blanks), points / 40.0


def extract_rows(events: list[dict], lexicon) -> tuple[list[dict], set[int]]:
    turns = [row for row in events if row.get("event_type") == "completed_decision"]
    ends = [row for row in events if row.get("event_type") == "game_end"]
    end_keys = {(int(row["source_seed"]), int(row["magpie_seat"])) for row in ends}
    seeds = sorted({seed for seed, _ in end_keys})
    if len(end_keys) != 80 or len(seeds) != 40:
        raise ValueError("M1232 expected 80 games in 40 seat-swapped clusters")
    rows = []
    excluded_missing_own_view = 0
    for index, turn in enumerate(turns):
        if turn.get("actor") != "MAGPIE" or int(turn["public_view_before"]["bag_count"]) <= 20:
            continue
        key = (int(turn["source_seed"]), int(turn["magpie_seat"]))
        if key not in end_keys:
            raise ValueError("MAGPIE decision missing compound-key game end")
        nxt = turns[index + 1] if index + 1 < len(turns) else None
        if (nxt is None or int(nxt["source_seed"]) != key[0]
                or int(nxt["magpie_seat"]) != key[1] or nxt.get("actor") != "Mitsake champion"
                or int(nxt["player"]) != 1 - key[1]):
            excluded_missing_own_view += 1
            continue

        raw = turn["public_view_before"]
        board = board_from(raw["board"])
        label = 0
        if turn["move_kind"] == "play":
            parsed = parse_macondo_play_line(board, turn["move"], lexicon)
            label = int(len(parsed.placements) == 7)
        own_rack = nxt["public_view_before"]["rack"]
        vowels, blanks, points = rack_features(own_rack)
        seat = key[1]
        bag = int(raw["bag_count"])
        margin = int(raw["scores"][seat]) - int(raw["scores"][1 - seat])
        occupied = sum(token is not None for row in raw["board"] for token in row)
        seed = key[0]
        row_hash = hashlib.sha256(f"M1232|{seed}|{seat}|{turn['turn_index']}".encode()).hexdigest()
        cluster_hash = hashlib.sha256(f"M1232-cluster|{seed}".encode()).hexdigest()
        rows.append({
            "row_hash": row_hash,
            "cluster_hash": cluster_hash,
            "seed_for_fold": seed,
            "phase": "middle" if bag <= 45 else "early",
            "label": label,
            "features": [
                float(bag <= 45), bag / 100.0, margin / 200.0,
                occupied / 100.0, int(raw["consecutive_zeros"]) / 6.0,
                vowels, blanks, points,
            ],
        })
    if excluded_missing_own_view:
        raise ValueError(f"M1232 excluded {excluded_missing_own_view} rows without next own view; prereg cohort says zero")
    if len(rows) != 651 or len({row["seed_for_fold"] for row in rows}) != 40:
        raise ValueError(f"M1232 cohort mismatch: rows={len(rows)} clusters={len({r['seed_for_fold'] for r in rows})}")
    if (sum(row["label"] for row in rows) != 118
            or sum(row["label"] for row in rows if row["phase"] == "early") != 87
            or sum(row["label"] for row in rows if row["phase"] == "middle") != 31):
        raise ValueError("M1232 selected-bingo label counts disagree with the frozen M1229 totals")
    return rows, set(seeds)


def standardize(train: list[dict], columns: tuple[int, ...]) -> tuple[list[list[float]], list[float], list[float]]:
    means, scales = [], []
    for column in columns:
        values = [row["features"][column] for row in train]
        mean = sum(values) / len(values)
        scale = math.sqrt(sum((value - mean) ** 2 for value in values) / len(values))
        means.append(mean)
        scales.append(scale if scale > 1e-12 else 1.0)
    matrix = [[1.0] + [(row["features"][column] - mean) / scale
                       for column, mean, scale in zip(columns, means, scales)] for row in train]
    return matrix, means, scales


def solve_linear(matrix: list[list[float]], vector: list[float]) -> list[float]:
    a = [row[:] + [value] for row, value in zip(matrix, vector)]
    n = len(vector)
    for column in range(n):
        pivot = max(range(column, n), key=lambda row: abs(a[row][column]))
        if abs(a[pivot][column]) < 1e-14:
            raise ArithmeticError("singular logistic Hessian")
        a[column], a[pivot] = a[pivot], a[column]
        divisor = a[column][column]
        for j in range(column, n + 1):
            a[column][j] /= divisor
        for row in range(n):
            if row == column:
                continue
            factor = a[row][column]
            if factor:
                for j in range(column, n + 1):
                    a[row][j] -= factor * a[column][j]
    return [a[i][n] for i in range(n)]


def sigmoid(value: float) -> float:
    if value >= 0:
        expv = math.exp(-min(value, 40.0))
        return 1.0 / (1.0 + expv)
    expv = math.exp(max(value, -40.0))
    return expv / (1.0 + expv)


def fit_logistic(train: list[dict], columns: tuple[int, ...]) -> tuple[list[float], list[float], list[float], bool, int]:
    x, means, scales = standardize(train, columns)
    y = [float(row["label"]) for row in train]
    beta = [0.0] * len(x[0])
    beta[0] = math.log((sum(y) + 0.5) / (len(y) - sum(y) + 0.5))
    converged = False
    iterations = 0
    for iteration in range(1, MAX_ITERATIONS + 1):
        probabilities = [sigmoid(sum(a * b for a, b in zip(row, beta))) for row in x]
        gradient = [sum(row[j] * (target - p) for row, target, p in zip(x, y, probabilities))
                    - (0.0 if j == 0 else L2 * beta[j]) for j in range(len(beta))]
        hessian = [[sum((p * (1.0 - p)) * row[j] * row[k]
                        for row, p in zip(x, probabilities))
                    + (0.0 if j == 0 or j != k else L2)
                    for k in range(len(beta))] for j in range(len(beta))]
        step = solve_linear(hessian, gradient)
        beta = [value + delta for value, delta in zip(beta, step)]
        iterations = iteration
        if max(abs(delta) for delta in step) < TOLERANCE:
            converged = True
            break
    return beta, means, scales, converged, iterations


def predict(row: dict, beta: list[float], means: list[float], scales: list[float], columns: tuple[int, ...]) -> float:
    value = beta[0] + sum(beta[index + 1] * ((row["features"][column] - means[index]) / scales[index])
                         for index, column in enumerate(columns))
    return min(1.0 - 1e-12, max(1e-12, sigmoid(value)))


def logloss(label: int, probability: float) -> float:
    return -(label * math.log(probability) + (1 - label) * math.log1p(-probability))


def cluster_delta_ci(records: list[dict], metric: str, phase: str | None = None) -> tuple[float, list[float], dict[str, float]]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for row in records:
        if phase is not None and row["phase"] != phase:
            continue
        grouped[row["cluster_hash"]].append(float(row[metric]))
    cluster_means = {key: sum(values) / len(values) for key, values in grouped.items()}
    ids = sorted(cluster_means)
    mean = sum(cluster_means.values()) / len(cluster_means)
    rng = random.Random(BOOTSTRAP_SEED + sum(map(ord, metric + (phase or "all"))))
    draws = []
    for _ in range(BOOTSTRAP_REPLICATES):
        sample = [cluster_means[rng.choice(ids)] for _ in ids]
        draws.append(sum(sample) / len(sample))
    draws.sort()
    return mean, [draws[int(0.025 * len(draws))], draws[min(len(draws) - 1, int(0.975 * len(draws))) ]], cluster_means


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    started = time.perf_counter()
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    lexicon_path = Path(default_lexicon_path())
    lexicon_hash = hashlib.sha256(lexicon_path.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    lexicon = get_cached_lexicon(str(lexicon_path))
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    rows, all_seeds = extract_rows(events, lexicon)
    seeds = sorted(all_seeds)
    fold_for_seed = {seed: index // (len(seeds) // FOLDS) for index, seed in enumerate(seeds)}
    if set(fold_for_seed.values()) != set(range(FOLDS)):
        raise ValueError("M1232 grouped fold assignment is unbalanced")

    predictions = []
    fold_info = []
    for fold in range(FOLDS):
        train = [row for row in rows if fold_for_seed[row["seed_for_fold"]] != fold]
        test = [row for row in rows if fold_for_seed[row["seed_for_fold"]] == fold]
        models = {}
        for name, columns in (("phase_baseline", (0,)), ("public_state", tuple(range(len(FEATURE_NAMES))))):
            beta, means, scales, converged, iterations = fit_logistic(train, columns)
            if not converged:
                raise RuntimeError(f"M1232 {name} failed to converge in fold {fold}")
            models[name] = {"beta": beta, "means": means, "scales": scales,
                            "columns": columns, "iterations": iterations}
        fold_info.append({
            "fold": fold,
            "heldout_cluster_hashes": sorted({row["cluster_hash"] for row in test}),
            "train_rows": len(train), "test_rows": len(test),
            "models": {name: {"columns": list(item["columns"]), "coefficients": item["beta"],
                              "training_means": item["means"], "training_scales": item["scales"],
                              "converged": True, "iterations": item["iterations"]}
                       for name, item in models.items()},
        })
        for row in test:
            baseline_model = models["phase_baseline"]
            candidate_model = models["public_state"]
            baseline = predict(row, baseline_model["beta"], baseline_model["means"],
                               baseline_model["scales"], baseline_model["columns"])
            candidate = predict(row, candidate_model["beta"], candidate_model["means"],
                                candidate_model["scales"], candidate_model["columns"])
            predictions.append({
                "row_hash": row["row_hash"], "cluster_hash": row["cluster_hash"],
                "fold": fold, "phase": row["phase"], "label": row["label"],
                "baseline_probability": baseline, "candidate_probability": candidate,
                "logloss_reduction": logloss(row["label"], baseline) - logloss(row["label"], candidate),
                "brier_reduction": (baseline - row["label"]) ** 2 - (candidate - row["label"]) ** 2,
            })
    if len(predictions) != 651 or len({row["row_hash"] for row in predictions}) != 651:
        raise ValueError("M1232 did not produce exactly one held-out prediction per cohort row")

    logloss_gain, logloss_ci, cluster_logloss = cluster_delta_ci(predictions, "logloss_reduction")
    brier_gain, brier_ci, cluster_brier = cluster_delta_ci(predictions, "brier_reduction")
    phase_results = {}
    for phase in ("early", "middle"):
        phase_logloss, phase_ci, _ = cluster_delta_ci(predictions, "logloss_reduction", phase)
        phase_brier, phase_brier_ci, _ = cluster_delta_ci(predictions, "brier_reduction", phase)
        phase_results[phase] = {"rows": sum(row["phase"] == phase for row in predictions),
                                "logloss_reduction": phase_logloss,
                                "logloss_reduction_cluster_bootstrap_95": phase_ci,
                                "brier_reduction": phase_brier,
                                "brier_reduction_cluster_bootstrap_95": phase_brier_ci}
    result = {
        "experiment": "M1232",
        "status": "CLUSTER_HELDOUT_PUBLIC_STATE_POLICY_PREDICTION",
        "trace": TRACE.name,
        "trace_sha256": trace_hash,
        "lexicon": {"filename": lexicon_path.name, "sha256": lexicon_hash},
        "preregistration_sha256": prereg_hash,
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "rows": len(rows), "clusters": len(all_seeds), "missing_next_own_view": 0,
        "positive_labels": sum(row["label"] for row in rows),
        "folds": FOLDS, "fold_assignment": fold_info,
        "features": list(FEATURE_NAMES), "baseline_features": [FEATURE_NAMES[0]],
        "l2": L2, "bootstrap_replicates": BOOTSTRAP_REPLICATES,
        "mean_logloss_reduction_baseline_minus_candidate": logloss_gain,
        "logloss_reduction_cluster_bootstrap_95": logloss_ci,
        "mean_brier_reduction_baseline_minus_candidate": brier_gain,
        "brier_reduction_cluster_bootstrap_95": brier_ci,
        "phase_results": phase_results,
        "per_cluster_mean_reductions": {key: {"logloss": cluster_logloss[key], "brier": cluster_brier[key]}
                                        for key in sorted(cluster_logloss)},
        "heldout_predictions": predictions,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "limitations": [
            "this predicts observed bingo selection, not whether a bingo was available or whether a move was good",
            "Mitsake's own rack is available to the acting engine; MAGPIE's rack and perspective-specific unseen tiles are excluded",
            "the test is retrospective cross-validation on one pinned MAGPIE profile, not an online opponent-adaptation evaluation",
            "prediction gain does not establish root transfer, game strength, or champion improvement",
        ],
    }
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(rows), "positive_labels": result["positive_labels"],
                      "logloss_gain": logloss_gain, "logloss_ci": logloss_ci,
                      "brier_gain": brier_gain, "brier_ci": brier_ci,
                      "phase_results": phase_results}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
