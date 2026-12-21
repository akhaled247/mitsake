"""M1233: grouped-CV prediction of MAGPIE bingo conversion given its rack."""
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
PREREG = EXP / "M1233_magpie_sampled_rack_policy_prediction_preregistration.md"
OUTPUT = EXP / "M1233_magpie_sampled_rack_policy_prediction_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.moves import generate_plays
from scrabble_engine.tiles import Tile

BASE_FEATURES = (
    "mid_phase", "bag_count_over_100", "magpie_score_margin_over_200",
    "board_occupied_over_100", "consecutive_zeros_over_6",
    "mitsake_rack_vowels_over_7", "mitsake_rack_blanks",
    "mitsake_rack_face_value_over_40",
)
RACK_FEATURES = (
    "magpie_rack_vowels_over_7", "magpie_rack_blanks",
    "magpie_rack_face_value_over_40", "log1p_bingo_count",
    "best_bingo_score_over_100", "best_nonbingo_score_over_100",
    "bingo_minus_nonbingo_score_over_100",
)
FEATURE_NAMES = BASE_FEATURES + RACK_FEATURES
L2 = 1.0
MAX_ITERATIONS = 50
TOLERANCE = 1e-8
FOLDS = 5
BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_330_001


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


def rack_stats(tokens: list[str]) -> tuple[float, float, float]:
    tiles = [Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower()) for token in tokens]
    return (sum(not t.is_blank and t.letter in "AEIOU" for t in tiles) / 7.0,
            float(sum(t.is_blank for t in tiles)), sum(t.value for t in tiles) / 40.0)


def extract_rows(events: list[dict], lexicon) -> tuple[list[dict], list[int]]:
    turns = [row for row in events if row.get("event_type") == "completed_decision"]
    ends = [row for row in events if row.get("event_type") == "game_end"]
    end_keys = {(int(row["source_seed"]), int(row["magpie_seat"])) for row in ends}
    seeds = sorted({seed for seed, _ in end_keys})
    if len(end_keys) != 80 or len(seeds) != 40:
        raise ValueError("M1233 requires all 40 complete seat-swapped clusters")
    rows = []
    for index, turn in enumerate(turns):
        if turn.get("actor") != "MAGPIE" or int(turn["public_view_before"]["bag_count"]) <= 20:
            continue
        next_turn = turns[index + 1] if index + 1 < len(turns) else None
        seat = int(turn["magpie_seat"])
        if (next_turn is None or int(next_turn["source_seed"]) != int(turn["source_seed"])
                or int(next_turn["magpie_seat"]) != seat or next_turn.get("actor") != "Mitsake champion"
                or int(next_turn["player"]) != 1 - seat):
            raise ValueError("missing immediately following same-game Mitsake view")
        raw = turn["public_view_before"]
        board = board_from(raw["board"])
        rack_tokens = list(raw["rack"])
        if len(rack_tokens) != 7:
            raise ValueError("MAGPIE rack must contain seven tiles in the early/middle cohort")
        moves = generate_plays(board, [Tile("?", True) if token == "?" else Tile(str(token).upper(), str(token).islower()) for token in rack_tokens], lexicon)
        bingos = [move for move in moves if len(move.placements) == 7]
        if not bingos:
            continue
        nonbingos = [move for move in moves if len(move.placements) != 7]
        if not nonbingos:
            raise ValueError("available bingo position has no non-bingo legal alternative")
        label = 0
        if turn["move_kind"] == "play":
            parsed = parse_macondo_play_line(board, turn["move"], lexicon)
            chosen = next((move for move in moves if move.placement_key() == parsed.placement_key()), None)
            if chosen is None:
                raise ValueError("recorded MAGPIE action is absent from its exact legal set")
            label = int(len(chosen.placements) == 7)
        next_rack = list(next_turn["public_view_before"]["rack"])
        if len(next_rack) != 7:
            raise ValueError("Mitsake own rack must contain seven tiles in the early/middle cohort")
        own_vowels, own_blanks, own_points = rack_stats(next_rack)
        opp_vowels, opp_blanks, opp_points = rack_stats(rack_tokens)
        best_bingo = max(move.score for move in bingos)
        best_nonbingo = max(move.score for move in nonbingos)
        bag = int(raw["bag_count"])
        margin = int(raw["scores"][seat]) - int(raw["scores"][1 - seat])
        occupied = sum(token is not None for row in raw["board"] for token in row)
        seed = int(turn["source_seed"])
        rows.append({
            "seed_for_fold": seed,
            "cluster_hash": hashlib.sha256(f"M1233-cluster|{seed}".encode()).hexdigest(),
            "row_hash": hashlib.sha256(f"M1233|{seed}|{seat}|{turn['turn_index']}".encode()).hexdigest(),
            "phase": "middle" if bag <= 45 else "early",
            "label": label,
            "features": [
                float(bag <= 45), bag / 100.0, margin / 200.0, occupied / 100.0,
                int(raw["consecutive_zeros"]) / 6.0, own_vowels, own_blanks, own_points,
                opp_vowels, opp_blanks, opp_points, math.log1p(len(bingos)),
                best_bingo / 100.0, best_nonbingo / 100.0, (best_bingo - best_nonbingo) / 100.0,
            ],
        })
    if len(rows) != 159 or sum(row["label"] for row in rows) != 118:
        raise ValueError(f"frozen M1233 cohort mismatch: rows={len(rows)} positives={sum(r['label'] for r in rows)}")
    if (sum(row["phase"] == "early" for row in rows) != 108
            or sum(row["phase"] == "middle" for row in rows) != 51
            or sum(row["label"] for row in rows if row["phase"] == "early") != 87
            or sum(row["label"] for row in rows if row["phase"] == "middle") != 31):
        raise ValueError("frozen M1233 phase/label counts disagree with M1229")
    return rows, seeds


def standardize(rows: list[dict], columns: tuple[int, ...]):
    means, scales = [], []
    for col in columns:
        values = [row["features"][col] for row in rows]
        mean = sum(values) / len(values)
        scale = math.sqrt(sum((value - mean) ** 2 for value in values) / len(values))
        means.append(mean)
        scales.append(scale if scale > 1e-12 else 1.0)
    x = [[1.0] + [(row["features"][col] - mean) / scale
                   for col, mean, scale in zip(columns, means, scales)] for row in rows]
    return x, means, scales


def solve(matrix: list[list[float]], vector: list[float]) -> list[float]:
    a = [r[:] + [v] for r, v in zip(matrix, vector)]
    n = len(vector)
    for col in range(n):
        pivot = max(range(col, n), key=lambda row: abs(a[row][col]))
        if abs(a[pivot][col]) < 1e-14:
            raise ArithmeticError("singular logistic Hessian")
        a[col], a[pivot] = a[pivot], a[col]
        divisor = a[col][col]
        for j in range(col, n + 1):
            a[col][j] /= divisor
        for row in range(n):
            if row == col:
                continue
            factor = a[row][col]
            for j in range(col, n + 1):
                a[row][j] -= factor * a[col][j]
    return [a[i][n] for i in range(n)]


def sigmoid(z: float) -> float:
    if z >= 0:
        e = math.exp(-min(z, 40.0))
        return 1.0 / (1.0 + e)
    e = math.exp(max(z, -40.0))
    return e / (1.0 + e)


def fit(rows: list[dict], columns: tuple[int, ...]):
    x, means, scales = standardize(rows, columns)
    y = [float(row["label"]) for row in rows]
    beta = [0.0] * len(x[0])
    beta[0] = math.log((sum(y) + 0.5) / (len(y) - sum(y) + 0.5))
    converged = False
    for iteration in range(1, 51):
        ps = [sigmoid(sum(a*b for a,b in zip(row,beta))) for row in x]
        grad = [sum(row[j]*(target-p) for row,target,p in zip(x,y,ps))
                - (0 if j==0 else L2*beta[j]) for j in range(len(beta))]
        hess = [[sum(p*(1-p)*row[j]*row[k] for row,p in zip(x,ps))
                 + (L2 if j==k and j>0 else 0.0) for k in range(len(beta))]
                for j in range(len(beta))]
        delta = solve(hess, grad)
        beta = [b+d for b,d in zip(beta,delta)]
        if max(map(abs,delta)) < TOLERANCE:
            converged = True
            break
    return beta, means, scales, converged, iteration


def predict(row: dict, model: dict) -> float:
    z = model["beta"][0] + sum(model["beta"][i+1] * ((row["features"][col]-model["means"][i])/model["scales"][i])
                               for i,col in enumerate(model["columns"]))
    return min(1-1e-12,max(1e-12,sigmoid(z)))


def logloss(y: int, p: float) -> float:
    return -(y*math.log(p)+(1-y)*math.log1p(-p))


def clustered_metrics(predictions: list[dict], all_seeds: list[int], metric: str, phase: str | None = None):
    by = defaultdict(list)
    for row in predictions:
        if phase is None or row["phase"] == phase:
            by[row["cluster_hash"]].append(float(row[metric]))
    values = [v for group in by.values() for v in group]
    mean = sum(values) / len(values)
    cluster_hashes = sorted({hashlib.sha256(f"M1233-cluster|{seed}".encode()).hexdigest()
                             for seed in all_seeds})
    rng = random.Random(BOOTSTRAP_SEED + sum(map(ord, metric + (phase or "all"))))
    draws = []
    for _ in range(BOOTSTRAP_REPLICATES):
        sampled = [rng.choice(cluster_hashes) for _ in all_seeds]
        draw = [x for cluster in sampled for x in by.get(cluster, [])]
        if draw:
            draws.append(sum(draw) / len(draw))
    draws.sort()
    return mean, [draws[int(.025*len(draws))],draws[min(len(draws)-1,int(.975*len(draws))) ]], len(cluster_hashes)


def main() -> int:
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    started = time.perf_counter()
    lex_path = Path(default_lexicon_path())
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    lex_hash = hashlib.sha256(lex_path.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    lexicon = get_cached_lexicon(str(lex_path))
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines()]
    rows, seeds = extract_rows(events, lexicon)
    fold = {seed: index // 8 for index, seed in enumerate(sorted(seeds))}
    predictions = []
    fold_info = []
    for heldout in range(FOLDS):
        train = [row for row in rows if fold[row["seed_for_fold"]] != heldout]
        test = [row for row in rows if fold[row["seed_for_fold"]] == heldout]
        models = {}
        for name, columns in (("phase_baseline", (0,)), ("rack_conditioned", tuple(range(len(FEATURE_NAMES))))):
            beta, means, scales, converged, iterations = fit(train, columns)
            if not converged:
                raise RuntimeError(f"M1233 {name} failed to converge in fold {heldout}")
            models[name] = {"beta":beta,"means":means,"scales":scales,"columns":columns,"iterations":iterations}
        fold_info.append({"fold":heldout,"heldout_cluster_hashes":sorted({r["cluster_hash"] for r in test}),
                          "training_rows":len(train),"heldout_rows":len(test),
                          "models":{name:{"columns":list(model["columns"]),"coefficients":model["beta"],
                                          "training_means":model["means"],"training_scales":model["scales"],
                                          "iterations":model["iterations"],"converged":True}
                                    for name,model in models.items()}})
        for row in test:
            p0=predict(row,models["phase_baseline"]); p1=predict(row,models["rack_conditioned"])
            predictions.append({"row_hash":row["row_hash"],"cluster_hash":row["cluster_hash"],
                                "fold":heldout,"phase":row["phase"],"label":row["label"],
                                "baseline_probability":p0,"candidate_probability":p1,
                                "logloss_reduction":logloss(row["label"],p0)-logloss(row["label"],p1),
                                "brier_reduction":(p0-row["label"])**2-(p1-row["label"])**2})
    if len(predictions)!=159 or len({r["row_hash"] for r in predictions})!=159:
        raise ValueError("M1233 did not produce exactly one held-out prediction per fixed available-bingo row")
    ll,llci,_=clustered_metrics(predictions,seeds,"logloss_reduction")
    br,brci,_=clustered_metrics(predictions,seeds,"brier_reduction")
    phases={}
    for phase_name in ("early","middle"):
        pll,plci,_=clustered_metrics(predictions,seeds,"logloss_reduction",phase_name)
        pbr,pbci,_=clustered_metrics(predictions,seeds,"brier_reduction",phase_name)
        phases[phase_name]={"rows":sum(r["phase"]==phase_name for r in predictions),
                            "logloss_reduction":pll,"logloss_reduction_cluster_bootstrap_95":plci,
                            "brier_reduction":pbr,"brier_reduction_cluster_bootstrap_95":pbci}
    result={"experiment":"M1233","status":"CLUSTER_HELDOUT_SAMPLED_RACK_POLICY_PREDICTION",
            "trace":TRACE.name,"trace_sha256":trace_hash,
            "lexicon":{"filename":lex_path.name,"sha256":lex_hash},"preregistration_sha256":prereg_hash,
            "runner_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "rows":len(rows),"available_bingo_rows":159,"positive_labels":118,"clusters":40,
            "folds":FOLDS,"fold_assignment":fold_info,"features":list(FEATURE_NAMES),
            "baseline_features":[FEATURE_NAMES[0]],"l2":L2,"bootstrap_replicates":BOOTSTRAP_REPLICATES,
            "mean_logloss_reduction_baseline_minus_candidate":ll,"logloss_reduction_cluster_bootstrap_95":llci,
            "mean_brier_reduction_baseline_minus_candidate":br,"brier_reduction_cluster_bootstrap_95":brci,
            "phase_results":phases,"heldout_predictions":predictions,
            "elapsed_seconds":round(time.perf_counter()-started,3),
            "limitations":["heldout examples use the actual MAGPIE rack; runtime features must come only from sampled racks",
                           "conditional on bingo availability and only 159 decisions; not end-to-end calibration",
                           "prediction gain is not root transfer or playing strength",
                           "public reply utility and longer continuation are not evaluated"]}
    OUTPUT.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({"rows":159,"logloss_gain":ll,"logloss_ci":llci,
                      "brier_gain":br,"brier_ci":brci,"phases":phases},indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
