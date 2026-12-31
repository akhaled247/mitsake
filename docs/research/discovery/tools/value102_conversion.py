"""VALUE-102 development screen: post-reply conversion probability.

Stages:
  train   -- generate fresh randomized guarded-policy games, fit joint 3-class
             multinomial-logistic conversion model, freeze weights.
  holdout -- score frozen model vs margin+bag baseline on fresh static-equity
             post-reply states and fresh within-root selection/evaluation
             worlds.
All seeds are fresh local nonofficial bands declared in the preregistration.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.evaluate import leave_value  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_best_play,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)
from scrabble_engine.value_conversion_model import (  # noqa: E402
    BASE_FEATURE_NAMES,
    CANDIDATE_FEATURE_NAMES,
    CLASSES,
    post_reply_features,
    softmax_probs,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
TOOLS = DISCOVERY / "tools"
FREEZE_PATH = DISCOVERY / "VALUE102_MODEL_FREEZE_2026-12-28.json"
TRAIN_EVIDENCE = DISCOVERY / "VALUE102_TRAINING_EVIDENCE_2026-12-28.json"
TRAIN_ROWS_PATH = DISCOVERY / "VALUE102_TRAINING_ROWS_2026-12-28.jsonl.gz"
TRAIN_DECISIONS_PATH = DISCOVERY / "VALUE102_TRAINING_DECISIONS_2026-12-28.jsonl.gz"
HOLDOUT_PATH = DISCOVERY / "VALUE102_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "value102_conversion_weights.json"
MODEL_SOURCE_PATH = ROOT / "mitsake" / "scrabble_engine" / "value_conversion_model.py"

TRAIN_GAME_START = 9110000001
TRAIN_GAME_MAX = 9110000400
TRAIN_GAMES_TARGET = 320
HOLDOUT_BRIER_GAME_START = 9110100001
HOLDOUT_BRIER_GAMES = 120
HOLDOUT_ROOT_START = 9110200001
HOLDOUT_ROOT_MAX = 9110200160
HOLDOUT_ROOTS = 80
SELECTION_WORLD_START = 9110300001
EVALUATION_WORLD_START = 9110400001
HOLDOUT_AGENT_START = 9110500001
BOOTSTRAP_SEED = 9110600001
PANEL_SEED_START = 9110700001

PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
SELECTION_WORLDS = 12
EVALUATION_WORLDS = 16
L2_REG = 1.0
MIN_STATE_BAG = 8
MIN_STATE_HISTORY = 2


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _champion(seed: int) -> SearchAgent:
    return SearchAgent(
        seed=seed,
        candidates=6,
        trials=4,
        rollout_depth=1,
        rollout_depth_ms_cap=2500.0,
        exact_endgame=True,
        exact_endgame_tile_threshold=6,
        candidate_pool="equity",
        reply_eval="max_score",
        rollout_utility="legacy",
        reject_score_sacrifice_override=True,
        total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    )


def _move_key(move) -> tuple:
    return (
        move.kind,
        tuple(
            sorted(
                (int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank))
                for p in move.placements
            )
        ),
        tuple(sorted(move.exchange)),
    )


def _mp_from_spread(spread: float) -> float:
    return 1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)


def _outcome_label(actor_score: int, opponent_score: int) -> int:
    if actor_score > opponent_score:
        return 2
    if actor_score == opponent_score:
        return 1
    return 0


def _state_rows_from_game(game: Game, game_seed: int):
    rows = []
    history = game.history
    # Replay the completed game's public checkpoints is not possible after the
    # fact; callers record states online. This helper exists only for clarity.
    raise RuntimeError("use online recording")


def _fit_multinomial(X: np.ndarray, y: np.ndarray, l2: float = L2_REG):
    n, d = X.shape
    Xa = np.concatenate((np.ones((n, 1), dtype=np.float64), X), axis=1)
    Y = np.zeros((n, 3), dtype=np.float64)
    Y[np.arange(n), y] = 1.0
    # Fix class 0 (loss) as the reference to remove softmax shift invariance;
    # optimize the loss/tie and loss/win logit rows jointly.
    W = np.zeros((3, d + 1), dtype=np.float64)
    penalty_diag = np.zeros((2, d + 1), dtype=np.float64)
    penalty_diag[:, 1:] = l2 / n

    def objective_and_grad(W_full):
        logits = Xa @ W_full.T
        logits -= logits.max(axis=1, keepdims=True)
        exp = np.exp(logits)
        P = exp / exp.sum(axis=1, keepdims=True)
        nll = -float(np.mean(np.log(np.clip(P[np.arange(n), y], 1e-15, 1.0))))
        penalty = 0.5 * float(np.sum(penalty_diag * W_full[1:] * W_full[1:]))
        G_full = (P - Y).T @ Xa / n
        G = G_full[1:] + penalty_diag * W_full[1:]
        return nll + penalty, P, G

    loss, P, G = objective_and_grad(W)
    for _ in range(80):
        if float(np.max(np.abs(G))) < 1e-9:
            break
        S = P[:, :, None] * (
            np.eye(3, dtype=np.float64)[None, :, :] - P[:, None, :]
        )
        S2 = S[:, 1:, 1:]
        H = np.einsum("nab,nj,nk->ajbk", S2, Xa, Xa).reshape(
            2 * (d + 1), 2 * (d + 1)
        ) / n
        H += np.diag(penalty_diag.ravel())
        step = np.linalg.solve(H, G.ravel())
        direction = -step.reshape(2, d + 1)
        slope = float(np.sum(G * direction))
        if not np.isfinite(slope) or slope >= 0.0:
            break
        alpha = 1.0
        accepted = False
        for _ in range(40):
            trial = W.copy()
            trial[1:] += alpha * direction
            trial_loss, trial_P, trial_G = objective_and_grad(trial)
            if np.isfinite(trial_loss) and trial_loss <= loss + 1e-4 * alpha * slope:
                W, loss, P, G = trial, trial_loss, trial_P, trial_G
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            break
    if not np.isfinite(loss) or not np.isfinite(W).all() or float(np.max(np.abs(G))) > 1e-4:
        raise RuntimeError("VALUE102 multinomial Newton fit failed to converge")
    return W, float(loss)


def _bootstrap_ci(values, *, seed: int, resamples: int = 20000):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    draws = rng.choice(arr, size=(resamples, len(arr)), replace=True).mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return [float(lo), float(hi)]


def _bootstrap_relative_reduction(base, cand, *, seed: int, resamples: int = 20000):
    b = np.asarray(base, dtype=np.float64)
    c = np.asarray(cand, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(b), size=(resamples, len(b)))
    mb = b[idx].mean(axis=1)
    mc = c[idx].mean(axis=1)
    draws = (mb - mc) / mb
    point = float((b.mean() - c.mean()) / b.mean())
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return point, [float(lo), float(hi)]


def _train_one_game(lex, seed: int, rng_seed: int):
    game = Game.new(lex, seed=seed)
    rng = random.Random(rng_seed)
    rows = []
    decisions = []
    ply = 0
    while not game.over:
        if len(game.history) >= MIN_STATE_HISTORY and len(game.bag) >= MIN_STATE_BAG:
            view = game.public_view()
            features, base_features = post_reply_features(view, game.history)
            actor = int(view.player)
            rows.append(
                {
                    "game_seed": int(seed),
                    "ply": int(ply),
                    "actor": actor,
                    "bag_count": int(view.bag_count),
                    "margin": int(view.scores[actor] - view.scores[1 - actor]),
                    "features": [float(v) for v in features],
                    "base_features": [float(v) for v in base_features],
                }
            )
        view = game.public_view()
        if int(view.bag_count) >= 20:
            support = list(
                native_rank_search_candidates(
                    view, candidates=6, candidate_pool="equity"
                )
            )
            if support:
                plays = [m for m in support if m.kind == "play"]
                if plays:
                    top_score = int(plays[0].score)
                    guarded = [m for m in plays if int(m.score) >= top_score]
                    if len(guarded) >= 2:
                        chosen_idx = rng.randrange(len(guarded))
                        move = guarded[chosen_idx]
                        propensity = 1.0 / len(guarded)
                        randomized = True
                    else:
                        chosen_idx = 0
                        move = plays[0]
                        propensity = 1.0
                        randomized = False
                    decisions.append(
                        {
                            "game_seed": int(seed),
                            "ply": int(ply),
                            "actor": int(view.player),
                            "bag_count": int(view.bag_count),
                            "support_count": len(plays),
                            "guarded_count": len(guarded),
                            "chosen_index": int(chosen_idx),
                            "propensity": float(propensity),
                            "randomized": randomized,
                            "support_scores": [int(m.score) for m in plays],
                            "chosen_key": list(_move_key(move)),
                            "chosen_score": int(move.score),
                        }
                    )
                    game.apply(move)
                    ply += 1
                    continue
            move = static_equity_continuation(game)
            decisions.append(
                {
                    "game_seed": int(seed),
                    "ply": int(ply),
                    "actor": int(view.player),
                    "bag_count": int(view.bag_count),
                    "support_count": 0,
                    "guarded_count": 0,
                    "chosen_index": 0,
                    "propensity": 1.0,
                    "randomized": False,
                    "support_scores": [],
                    "chosen_key": list(_move_key(move)),
                    "chosen_score": int(getattr(move, "score", 0)),
                }
            )
            game.apply(move)
            ply += 1
            continue
        game.apply(static_equity_continuation(game))
        ply += 1
        if ply > 180:
            raise RuntimeError(f"training game {seed} exceeded 180 plies")
    final = game.scores
    for row in rows:
        actor = row["actor"]
        row["label"] = _outcome_label(final[actor], final[1 - actor])
        row["terminal_scores"] = [int(final[0]), int(final[1])]
    return rows, decisions


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite frozen VALUE-102 model")
    all_rows = []
    all_decisions = []
    used_seeds = []
    t0 = time.perf_counter()
    for seed in range(TRAIN_GAME_START, TRAIN_GAME_MAX + 1):
        if len(used_seeds) >= TRAIN_GAMES_TARGET:
            break
        rows, decisions = _train_one_game(lex, seed, seed ^ 0x56414C31)
        all_rows.extend(rows)
        all_decisions.extend(decisions)
        used_seeds.append(int(seed))
        if len(used_seeds) % 40 == 0:
            print(
                json.dumps(
                    {
                        "stage": "train",
                        "games": len(used_seeds),
                        "rows": len(all_rows),
                        "decisions": len(all_decisions),
                        "elapsed_s": round(time.perf_counter() - t0, 1),
                    }
                ),
                flush=True,
            )
    if len(used_seeds) != TRAIN_GAMES_TARGET:
        raise RuntimeError("insufficient training games")
    Xc = np.asarray([r["features"] for r in all_rows], dtype=np.float64)
    Xb = np.asarray([r["base_features"] for r in all_rows], dtype=np.float64)
    y = np.asarray([r["label"] for r in all_rows], dtype=np.int64)
    Wc, loss_c = _fit_multinomial(Xc, y)
    Wb, loss_b = _fit_multinomial(Xb, y)

    def _score(X, W):
        Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
        logits = Xa @ W.T
        logits -= logits.max(axis=1, keepdims=True)
        exp = np.exp(logits)
        P = exp / exp.sum(axis=1, keepdims=True)
        Y = np.zeros_like(P)
        Y[np.arange(len(y)), y] = 1.0
        brier = float(np.mean(np.sum((P - Y) ** 2, axis=1)))
        acc = float(np.mean(P.argmax(axis=1) == y))
        return brier, acc

    brier_c, acc_c = _score(Xc, Wc)
    brier_b, acc_b = _score(Xb, Wb)
    # persist training rows + decisions with gzip
    with gzip.open(TRAIN_ROWS_PATH, "wt", encoding="utf-8") as f:
        for row in all_rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    with gzip.open(TRAIN_DECISIONS_PATH, "wt", encoding="utf-8") as f:
        for row in all_decisions:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    weights_payload = {
        "schema": "mitsake-value102-conversion-weights/v1",
        "experiment": "VALUE-102",
        "classes": list(CLASSES),
        "feature_names": list(CANDIDATE_FEATURE_NAMES),
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "candidate_weights": [[float(v) for v in row] for row in Wc],
        "baseline_weights": [[float(v) for v in row] for row in Wb],
        "l2_regularization": L2_REG,
    }
    WEIGHTS_PATH.write_text(json.dumps(weights_payload, indent=2) + "\n", encoding="utf-8")
    propensity_values = sorted(
        {float(d["propensity"]) for d in all_decisions if d["randomized"]}
    )
    freeze = {
        "schema": "mitsake-value102-model-freeze/v1",
        "experiment": "VALUE-102",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "classes": list(CLASSES),
        "feature_names": list(CANDIDATE_FEATURE_NAMES),
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "candidate_weights": [[float(v) for v in row] for row in Wc],
        "baseline_weights": [[float(v) for v in row] for row in Wb],
        "l2_regularization": L2_REG,
        "weights_file": "mitsake/scrabble_engine/value102_conversion_weights.json",
        "weights_sha256": _sha256(WEIGHTS_PATH),
        "model_source_sha256": _sha256(MODEL_SOURCE_PATH),
        "seed_bands": {
            "train_game_start": TRAIN_GAME_START,
            "train_game_max": TRAIN_GAME_MAX,
            "train_games_used": len(used_seeds),
            "train_game_first": used_seeds[0],
            "train_game_last": used_seeds[-1],
            "holdout_brier_game_start": HOLDOUT_BRIER_GAME_START,
            "holdout_brier_games": HOLDOUT_BRIER_GAMES,
            "holdout_root_start": HOLDOUT_ROOT_START,
            "holdout_root_max": HOLDOUT_ROOT_MAX,
            "holdout_roots": HOLDOUT_ROOTS,
            "selection_world_start": SELECTION_WORLD_START,
            "selection_worlds_per_root": SELECTION_WORLDS,
            "evaluation_world_start": EVALUATION_WORLD_START,
            "evaluation_worlds_per_root": EVALUATION_WORLDS,
            "holdout_agent_start": HOLDOUT_AGENT_START,
            "bootstrap_seed": BOOTSTRAP_SEED,
            "panel_seed_start": PANEL_SEED_START,
            "panel_clusters": 80,
        },
        "training": {
            "games": len(used_seeds),
            "state_rows": len(all_rows),
            "label_counts": [int(np.sum(y == c)) for c in range(3)],
            "decisions_logged": len(all_decisions),
            "randomized_decisions": int(
                sum(1 for d in all_decisions if d["randomized"])
            ),
            "propensity_values": propensity_values,
            "train_candidate_brier": brier_c,
            "train_baseline_brier": brier_b,
            "train_candidate_accuracy": acc_c,
            "train_baseline_accuracy": acc_b,
            "candidate_objective": loss_c,
            "baseline_objective": loss_b,
            "rows_file_sha256": _sha256(TRAIN_ROWS_PATH),
            "decisions_file_sha256": _sha256(TRAIN_DECISIONS_PATH),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-value102-training-evidence/v1",
        "stage": "train",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "rows_file": str(TRAIN_ROWS_PATH.relative_to(ROOT)).replace("\\", "/"),
        "decisions_file": str(TRAIN_DECISIONS_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"],
        "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_EVIDENCE.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _collect_static_state_rows(lex, seeds):
    rows = []
    game_records = []
    for seed in seeds:
        game = Game.new(lex, seed=seed)
        pending = []
        while not game.over:
            if len(game.history) >= MIN_STATE_HISTORY and len(game.bag) >= MIN_STATE_BAG:
                view = game.public_view()
                features, base_features = post_reply_features(view, game.history)
                actor = int(view.player)
                pending.append(
                    {
                        "game_seed": int(seed),
                        "actor": actor,
                        "bag_count": int(view.bag_count),
                        "margin": int(view.scores[actor] - view.scores[1 - actor]),
                        "features": features,
                        "base_features": base_features,
                    }
                )
            game.apply(static_equity_continuation(game))
        final = game.scores
        for row in pending:
            actor = row["actor"]
            row["label"] = _outcome_label(final[actor], final[1 - actor])
            rows.append(row)
        game_records.append(
            {
                "game_seed": int(seed),
                "scores": [int(final[0]), int(final[1])],
                "plies": len(game.history),
                "states": len(pending),
            }
        )
    return rows, game_records


def _predict_probs_matrix(X, W):
    Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
    logits = Xa @ W.T
    logits -= logits.max(axis=1, keepdims=True)
    exp = np.exp(logits)
    return exp / exp.sum(axis=1, keepdims=True)


def _brier_eval(weights_payload, rows):
    Xc = np.asarray([r["features"] for r in rows], dtype=np.float64)
    Xb = np.asarray([r["base_features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["label"] for r in rows], dtype=np.int64)
    Wc = np.asarray(weights_payload["candidate_weights"], dtype=np.float64)
    Wb = np.asarray(weights_payload["baseline_weights"], dtype=np.float64)
    Pc = _predict_probs_matrix(Xc, Wc)
    Pb = _predict_probs_matrix(Xb, Wb)
    Y = np.zeros_like(Pc)
    Y[np.arange(len(y)), y] = 1.0
    bc_rows = np.sum((Pc - Y) ** 2, axis=1)
    bb_rows = np.sum((Pb - Y) ** 2, axis=1)
    lc_rows = -np.log(np.clip(Pc[np.arange(len(y)), y], 1e-12, 1.0))
    lb_rows = -np.log(np.clip(Pb[np.arange(len(y)), y], 1e-12, 1.0))
    per_game = {}
    for i, r in enumerate(rows):
        g = int(r["game_seed"])
        per_game.setdefault(
            g,
            {"base_brier": [], "cand_brier": [], "base_log": [], "cand_log": [], "rows": []},
        )
        per_game[g]["base_brier"].append(float(bb_rows[i]))
        per_game[g]["cand_brier"].append(float(bc_rows[i]))
        per_game[g]["base_log"].append(float(lb_rows[i]))
        per_game[g]["cand_log"].append(float(lc_rows[i]))
        per_game[g]["rows"].append(i)
    seeds = sorted(per_game)
    base_b = [float(np.mean(per_game[s]["base_brier"])) for s in seeds]
    cand_b = [float(np.mean(per_game[s]["cand_brier"])) for s in seeds]
    base_l = [float(np.mean(per_game[s]["base_log"])) for s in seeds]
    cand_l = [float(np.mean(per_game[s]["cand_log"])) for s in seeds]
    point, ci = _bootstrap_relative_reduction(base_b, cand_b, seed=BOOTSTRAP_SEED)
    delta_ci = _bootstrap_ci(
        np.asarray(cand_b) - np.asarray(base_b), seed=BOOTSTRAP_SEED
    )
    margin_bins = {}
    for name, predicate in (
        ("abs_margin_le_50", lambda m: abs(m) <= 50),
        ("50_lt_abs_margin_le_100", lambda m: 50 < abs(m) <= 100),
        ("abs_margin_gt_100", lambda m: abs(m) > 100),
    ):
        idx = [i for i, r in enumerate(rows) if predicate(int(r["margin"]))]
        if idx:
            margin_bins[name] = {
                "rows": len(idx),
                "base_brier": float(np.mean(bb_rows[idx])),
                "cand_brier": float(np.mean(bc_rows[idx])),
                "relative_reduction": float(
                    (np.mean(bb_rows[idx]) - np.mean(bc_rows[idx]))
                    / np.mean(bb_rows[idx])
                ),
            }
        else:
            margin_bins[name] = {"rows": 0}
    return {
        "rows": len(rows),
        "games": len(seeds),
        "base_brier": float(np.mean(base_b)),
        "cand_brier": float(np.mean(cand_b)),
        "relative_brier_reduction": float(point),
        "relative_brier_reduction_ci95": ci,
        "brier_delta_candidate_minus_baseline": float(np.mean(cand_b) - np.mean(base_b)),
        "brier_delta_ci95": delta_ci,
        "base_log_loss": float(np.mean(base_l)),
        "cand_log_loss": float(np.mean(cand_l)),
        "relative_log_loss_reduction": float(
            (np.mean(base_l) - np.mean(cand_l)) / np.mean(base_l)
        ),
        "margin_bins": margin_bins,
        "per_game": {
            str(s): {"base_brier": float(b), "cand_brier": float(c)}
            for s, b, c in zip(seeds, base_b, cand_b)
        },
    }


def _root_from_seed(lex, seed: int, plies: int):
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        if game.over:
            return None
        game.apply(static_equity_continuation(game))
    if game.over:
        return None
    view = game.public_view()
    if int(view.bag_count) < 20 or int(view.opponent_rack_size) <= 0:
        return None
    support = list(
        native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
    )
    if len(support) < 2 or any(m.kind != "play" for m in support):
        return None
    return view, support


def _apply_guard(index: int, support):
    if int(support[index].score) < int(support[0].score):
        return 0, True
    return int(index), False


def _selection_values_for_root(args):
    root_index, root_seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, root_seed, plies)
    if made is None:
        return {"root_index": root_index, "root_seed": root_seed, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    weights_payload = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    Wc = np.asarray(weights_payload["candidate_weights"], dtype=np.float64)
    Wb = np.asarray(weights_payload["baseline_weights"], dtype=np.float64)
    selection_seeds = [
        SELECTION_WORLD_START + root_index * SELECTION_WORLDS + w
        for w in range(SELECTION_WORLDS)
    ]
    values_cand = [0.0] * len(support)
    values_base = [0.0] * len(support)
    values_margin = [0.0] * len(support)
    for mi, move in enumerate(support):
        acc_c = 0.0
        acc_b = 0.0
        acc_m = 0.0
        for world_seed in selection_seeds:
            game = make_public_world(view, world_seed)
            game.apply(move)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                mp = _mp_from_spread(spread)
                acc_c += mp
                acc_b += mp
                acc_m += float(spread)
                continue
            opp_view = game.public_view()
            reply_result = native_best_play(
                opp_view.board, opp_view.rack, opp_view.lexicon
            )
            reply = reply_result.best
            if reply is None:
                # Deterministic exchange/pass fallback when no legal play exists.
                reply = static_equity_continuation(game)
                # static_equity_continuation builds a move from current public
                # view; if it returns a play it is legal. Apply it.
            game.apply(reply)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                mp = _mp_from_spread(spread)
                acc_c += mp
                acc_b += mp
                acc_m += float(spread)
                continue
            post_view = game.public_view()
            cand_feat, base_feat = post_reply_features(post_view, game.history)
            pc = softmax_probs(Wc, cand_feat)
            pb = softmax_probs(Wb, base_feat)
            acc_c += float(pc[2] + 0.5 * pc[1])
            acc_b += float(pb[2] + 0.5 * pb[1])
            acc_m += float(
                int(post_view.scores[actor]) - int(post_view.scores[1 - actor])
            )
        n = float(SELECTION_WORLDS)
        values_cand[mi] = acc_c / n
        values_base[mi] = acc_b / n
        values_margin[mi] = acc_m / n
    best_c = max(range(len(support)), key=lambda i: (values_cand[i], -i))
    best_b = max(range(len(support)), key=lambda i: (values_base[i], -i))
    best_m = max(range(len(support)), key=lambda i: (values_margin[i], -i))
    idx_c, guard_c = _apply_guard(best_c, support)
    idx_b, guard_b = _apply_guard(best_b, support)
    idx_m, guard_m = _apply_guard(best_m, support)
    agent_seed = HOLDOUT_AGENT_START + root_index
    native_move = _champion(agent_seed).choose(view)
    native_idx = None
    for i, move in enumerate(support):
        if _move_key(move) == _move_key(native_move):
            native_idx = i
            break
    if native_idx is None:
        raise RuntimeError(
            f"native move outside support at root {root_index} seed {root_seed}"
        )
    select_ms = (time.perf_counter() - t0) * 1000.0
    return {
        "root_index": int(root_index),
        "root_seed": int(root_seed),
        "plies": int(plies),
        "invalid": False,
        "actor": actor,
        "support_keys": [list(_move_key(m)) for m in support],
        "support_scores": [int(m.score) for m in support],
        "selection_world_seeds": selection_seeds,
        "values_candidate": values_cand,
        "values_baseline": values_base,
        "values_margin": values_margin,
        "best_candidate_raw": int(best_c),
        "best_baseline_raw": int(best_b),
        "best_margin_raw": int(best_m),
        "candidate_index": int(idx_c),
        "baseline_index": int(idx_b),
        "margin_index": int(idx_m),
        "native_index": int(native_idx),
        "guard_candidate": bool(guard_c),
        "guard_baseline": bool(guard_b),
        "guard_margin": bool(guard_m),
        "agent_seed": int(agent_seed),
        "select_ms": float(select_ms),
    }


def _evaluate_root_worlds(args):
    root_index, root_seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, root_seed, plies)
    if made is None:
        return {"root_index": root_index, "root_seed": root_seed, "invalid": True}
    view, support = made
    # Selection indices are deterministic and recomputed in a lightweight way
    # by the parent before submitting evaluation; this task only computes
    # terminal evaluation means for all support actions.
    actor = int(view.player)
    eval_seeds = [
        EVALUATION_WORLD_START + root_index * EVALUATION_WORLDS + w
        for w in range(EVALUATION_WORLDS)
    ]
    evals = []
    for move in support:
        mps = []
        spreads = []
        for world_seed in eval_seeds:
            game = make_public_world(view, world_seed)
            game.apply(move)
            scores = finish_terminal_world(game)
            spread = int(scores[actor]) - int(scores[1 - actor])
            spreads.append(spread)
            mps.append(_mp_from_spread(spread))
        evals.append(
            {
                "mean_mp": float(statistics.fmean(mps)),
                "mean_spread": float(statistics.fmean(spreads)),
                "eval_world_seeds": eval_seeds,
            }
        )
    return {
        "root_index": int(root_index),
        "root_seed": int(root_seed),
        "invalid": False,
        "evaluation": evals,
    }


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists() or not WEIGHTS_PATH.exists():
        raise FileNotFoundError("VALUE102 model freeze/weights missing")
    weights_payload = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    freeze = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    # 1) Held-out Brier on fresh static-equity games.
    brier_seeds = list(
        range(HOLDOUT_BRIER_GAME_START, HOLDOUT_BRIER_GAME_START + HOLDOUT_BRIER_GAMES)
    )
    brier_rows, game_records = _collect_static_state_rows(lex, brier_seeds)
    brier_result = _brier_eval(weights_payload, brier_rows)
    print(
        json.dumps(
            {
                "stage": "holdout_brier",
                "rows": brier_result["rows"],
                "relative_reduction": brier_result["relative_brier_reduction"],
                "ci95": brier_result["relative_brier_reduction_ci95"],
                "elapsed_s": round(time.perf_counter() - t0, 1),
            }
        ),
        flush=True,
    )
    # 2) Build fresh roots.
    roots = []
    root_seed = HOLDOUT_ROOT_START
    while len(roots) < HOLDOUT_ROOTS:
        if root_seed > HOLDOUT_ROOT_MAX:
            raise RuntimeError("holdout root seed band exhausted")
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, root_seed, plies) is not None:
            roots.append((idx, int(root_seed), int(plies)))
        root_seed += 1
    # 3) Selection-world policy decisions (parallel by root).
    selected = []
    t_sel = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(_selection_values_for_root, r) for r in roots]
        for future in as_completed(futs):
            selected.append(future.result())
    selected.sort(key=lambda row: row["root_index"])
    if any(r.get("invalid") for r in selected) or len(selected) != HOLDOUT_ROOTS:
        raise RuntimeError("selection root invalid")
    print(
        json.dumps(
            {
                "stage": "holdout_selection",
                "roots": len(selected),
                "elapsed_s": round(time.perf_counter() - t_sel, 1),
            }
        ),
        flush=True,
    )
    # 4) Evaluation worlds for all support actions (parallel).
    evals = []
    t_eval = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(_evaluate_root_worlds, r) for r in roots]
        for future in as_completed(futs):
            evals.append(future.result())
    evals.sort(key=lambda row: row["root_index"])
    if any(r.get("invalid") for r in evals) or len(evals) != HOLDOUT_ROOTS:
        raise RuntimeError("evaluation root invalid")
    print(
        json.dumps(
            {
                "stage": "holdout_evaluation",
                "roots": len(evals),
                "elapsed_s": round(time.perf_counter() - t_eval, 1),
            }
        ),
        flush=True,
    )
    eval_by_root = {r["root_index"]: r["evaluation"] for r in evals}
    rows = []
    for sel in selected:
        idx = sel["root_index"]
        ev = eval_by_root[idx]
        support_n = len(sel["values_candidate"])
        mean_mp = [float(ev[i]["mean_mp"]) for i in range(support_n)]
        mean_spread = [float(ev[i]["mean_spread"]) for i in range(support_n)]
        ci = sel["candidate_index"]
        bi = sel["baseline_index"]
        mi = sel["margin_index"]
        ni = sel["native_index"]
        best_eval = max(mean_mp)

        def _rank_accuracy(pred):
            pairs = 0
            correct = 0
            for i in range(support_n):
                for j in range(i + 1, support_n):
                    if pred[i] == pred[j] or mean_mp[i] == mean_mp[j]:
                        continue
                    pairs += 1
                    if (pred[i] > pred[j]) == (mean_mp[i] > mean_mp[j]):
                        correct += 1
            return (correct / pairs) if pairs else None

        rows.append(
            {
                **sel,
                "evaluation": ev,
                "eval_mp_by_action": mean_mp,
                "eval_spread_by_action": mean_spread,
                "eval_mp_candidate": mean_mp[ci],
                "eval_mp_baseline": mean_mp[bi],
                "eval_mp_margin": mean_mp[mi],
                "eval_mp_native": mean_mp[ni],
                "eval_spread_candidate": mean_spread[ci],
                "eval_spread_baseline": mean_spread[bi],
                "eval_spread_native": mean_spread[ni],
                "best_eval_mp": best_eval,
                "regret_candidate": best_eval - mean_mp[ci],
                "regret_baseline": best_eval - mean_mp[bi],
                "regret_margin": best_eval - mean_mp[mi],
                "regret_native": best_eval - mean_mp[ni],
                "mp_candidate_minus_baseline": mean_mp[ci] - mean_mp[bi],
                "mp_candidate_minus_native": mean_mp[ci] - mean_mp[ni],
                "mp_candidate_minus_margin": mean_mp[ci] - mean_mp[mi],
                "mp_baseline_minus_native": mean_mp[bi] - mean_mp[ni],
                "switched_vs_native": ci != ni,
                "switched_vs_baseline": ci != bi,
                "ranking_accuracy_candidate": _rank_accuracy(sel["values_candidate"]),
                "ranking_accuracy_baseline": _rank_accuracy(sel["values_baseline"]),
                "ranking_accuracy_margin": _rank_accuracy(sel["values_margin"]),
            }
        )
    n = len(rows)

    def _mean(key):
        return float(statistics.fmean(float(r[key]) for r in rows))

    c_minus_b = [float(r["mp_candidate_minus_baseline"]) for r in rows]
    c_minus_n = [float(r["mp_candidate_minus_native"]) for r in rows]
    c_minus_m = [float(r["mp_candidate_minus_margin"]) for r in rows]
    b_minus_n = [float(r["mp_baseline_minus_native"]) for r in rows]
    ci_cb = _bootstrap_ci(c_minus_b, seed=BOOTSTRAP_SEED)
    ci_cn = _bootstrap_ci(c_minus_n, seed=BOOTSTRAP_SEED)
    ci_cm = _bootstrap_ci(c_minus_m, seed=BOOTSTRAP_SEED)
    ci_bn = _bootstrap_ci(b_minus_n, seed=BOOTSTRAP_SEED)
    brier_gate = (
        brier_result["relative_brier_reduction"] >= 0.02
        and brier_result["relative_brier_reduction_ci95"][0] > 0.0
    )
    ranking_gate = (
        _mean("eval_mp_candidate") > _mean("eval_mp_baseline")
        and _mean("eval_mp_candidate") > _mean("eval_mp_native")
        and ci_cb[0] > 0.0
        and _mean("regret_candidate") < _mean("regret_baseline")
    )
    gates = {
        "brier_relative_reduction_ge_2pct": brier_gate,
        "within_root_candidate_mp_gt_baseline_and_native": bool(
            _mean("eval_mp_candidate") > _mean("eval_mp_baseline")
            and _mean("eval_mp_candidate") > _mean("eval_mp_native")
        ),
        "within_root_candidate_minus_baseline_ci95_lower_gt_0": bool(
            ci_cb[0] > 0.0
        ),
        "within_root_candidate_regret_lt_baseline": bool(
            _mean("regret_candidate") < _mean("regret_baseline")
        ),
        "all_roots_completed": bool(n == HOLDOUT_ROOTS),
    }
    passed = bool(
        brier_gate
        and _mean("eval_mp_candidate") > _mean("eval_mp_baseline")
        and _mean("eval_mp_candidate") > _mean("eval_mp_native")
        and ci_cb[0] > 0.0
        and _mean("regret_candidate") < _mean("regret_baseline")
    )
    result = {
        "schema": "mitsake-value102-holdout-results/v1",
        "experiment": "VALUE-102",
        "status": "passed" if passed else "failed",
        "gates": gates,
        "brier": brier_result,
        "holdout_roots": n,
        "selection_worlds_per_root": SELECTION_WORLDS,
        "evaluation_worlds_per_root": EVALUATION_WORLDS,
        "eval_mp_mean_candidate": _mean("eval_mp_candidate"),
        "eval_mp_mean_baseline": _mean("eval_mp_baseline"),
        "eval_mp_mean_margin_ablation": _mean("eval_mp_margin"),
        "eval_mp_mean_native": _mean("eval_mp_native"),
        "mp_delta_candidate_minus_baseline": _mean("mp_candidate_minus_baseline"),
        "mp_delta_candidate_minus_baseline_ci95": ci_cb,
        "mp_delta_candidate_minus_native": _mean("mp_candidate_minus_native"),
        "mp_delta_candidate_minus_native_ci95": ci_cn,
        "mp_delta_candidate_minus_margin_ablation": _mean("mp_candidate_minus_margin"),
        "mp_delta_candidate_minus_margin_ablation_ci95": ci_cm,
        "mp_delta_baseline_minus_native": _mean("mp_baseline_minus_native"),
        "mp_delta_baseline_minus_native_ci95": ci_bn,
        "mean_regret_candidate": _mean("regret_candidate"),
        "mean_regret_baseline": _mean("regret_baseline"),
        "mean_regret_margin_ablation": _mean("regret_margin"),
        "mean_regret_native": _mean("regret_native"),
        "mean_ranking_accuracy_candidate": float(
            statistics.fmean(
                r["ranking_accuracy_candidate"]
                for r in rows
                if r["ranking_accuracy_candidate"] is not None
            )
        ),
        "mean_ranking_accuracy_baseline": float(
            statistics.fmean(
                r["ranking_accuracy_baseline"]
                for r in rows
                if r["ranking_accuracy_baseline"] is not None
            )
        ),
        "mean_ranking_accuracy_margin": float(
            statistics.fmean(
                r["ranking_accuracy_margin"]
                for r in rows
                if r["ranking_accuracy_margin"] is not None
            )
        ),
        "switches_candidate_vs_native": int(
            sum(1 for r in rows if r["switched_vs_native"])
        ),
        "switches_candidate_vs_baseline": int(
            sum(1 for r in rows if r["switched_vs_baseline"])
        ),
        "guard_overrides_candidate": int(
            sum(1 for r in rows if r["guard_candidate"])
        ),
        "guard_overrides_baseline": int(
            sum(1 for r in rows if r["guard_baseline"])
        ),
        "select_ms_mean": float(
            statistics.fmean(float(r["select_ms"]) for r in rows)
        ),
        "select_ms_max": float(max(float(r["select_ms"]) for r in rows)),
        "actual_root_seed_min": min(int(r["root_seed"]) for r in rows),
        "actual_root_seed_max": max(int(r["root_seed"]) for r in rows),
        "actual_selection_world_min": min(
            int(s) for r in rows for s in r["selection_world_seeds"]
        ),
        "actual_selection_world_max": max(
            int(s) for r in rows for s in r["selection_world_seeds"]
        ),
        "actual_evaluation_world_min": min(
            int(s)
            for r in rows
            for ev in r["evaluation"]
            for s in ev["eval_world_seeds"]
        ),
        "actual_evaluation_world_max": max(
            int(s)
            for r in rows
            for ev in r["evaluation"]
            for s in ev["eval_world_seeds"]
        ),
        "holdout_brier_game_records": game_records,
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    compact = {k: v for k, v in result.items() if k not in ("rows", "brier", "holdout_brier_game_records")}
    compact["brier_summary"] = {
        k: v for k, v in brier_result.items() if k != "per_game"
    }
    print(json.dumps(compact, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("train", "holdout"), required=True)
    args = parser.parse_args()
    if args.stage == "train":
        train()
    else:
        holdout()


if __name__ == "__main__":
    main()
