"""A102 direct match-equity local development screen (fresh seeds)."""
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
FREEZE_PATH = DISCOVERY / "A102_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A102_TRAINING_EVIDENCE_2026-12-28.json"
TRAIN_ROWS_PATH = DISCOVERY / "A102_TRAINING_ROWS_2026-12-28.jsonl.gz"
TRAIN_DECISIONS_PATH = DISCOVERY / "A102_TRAINING_DECISIONS_2026-12-28.jsonl.gz"
HOLDOUT_PATH = DISCOVERY / "A102_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a102_match_equity_weights.json"
MODEL_SOURCE_PATH = ROOT / "mitsake" / "scrabble_engine" / "value_conversion_model.py"

TRAIN_GAME_START = 9170000001
TRAIN_GAMES = 400
CALIB_GAME_START = 9170100001
CALIB_GAMES = 120
ROOT_START = 9170200001
ROOT_MAX = 9170200160
ROOTS = 80
SELECTION_START = 9170300001
SELECTION_WORLDS = 12
EVAL_START = 9170400001
EVAL_WORLDS = 16
AGENT_START = 9170500001
BOOTSTRAP_SEED = 9170600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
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


def _label(actor_score, opp_score):
    if actor_score > opp_score:
        return 2
    if actor_score == opp_score:
        return 1
    return 0


def _fit_multinomial(X, y, l2=L2_REG):
    n, d = X.shape
    Xa = np.concatenate((np.ones((n, 1)), X), axis=1)
    Y = np.zeros((n, 3))
    Y[np.arange(n), y] = 1.0
    W = np.zeros((3, d + 1), dtype=np.float64)
    penalty_diag = np.zeros((2, d + 1), dtype=np.float64)
    penalty_diag[:, 1:] = l2 / n

    def objective(W_full):
        logits = Xa @ W_full.T
        logits -= logits.max(axis=1, keepdims=True)
        exp = np.exp(logits)
        P = exp / exp.sum(axis=1, keepdims=True)
        nll = -float(np.mean(np.log(np.clip(P[np.arange(n), y], 1e-15, 1.0))))
        pen = 0.5 * float(np.sum(penalty_diag * W_full[1:] * W_full[1:]))
        G_full = (P - Y).T @ Xa / n
        G = G_full[1:] + penalty_diag * W_full[1:]
        return nll + pen, P, G

    loss, P, G = objective(W)
    for _ in range(80):
        if float(np.max(np.abs(G))) < 1e-9:
            break
        S = P[:, :, None] * (
            np.eye(3)[None, :, :] - P[:, None, :]
        )
        S2 = S[:, 1:, 1:]
        H = np.einsum("nab,nj,nk->ajbk", S2, Xa, Xa).reshape(
            2 * (d + 1), 2 * (d + 1)
        ) / n
        H += np.diag(penalty_diag.ravel())
        direction = -np.linalg.solve(H, G.ravel()).reshape(2, d + 1)
        slope = float(np.sum(G * direction))
        if not np.isfinite(slope) or slope >= 0.0:
            break
        alpha = 1.0
        accepted = False
        for _ in range(40):
            trial = W.copy()
            trial[1:] += alpha * direction
            tl, tp, tg = objective(trial)
            if np.isfinite(tl) and tl <= loss + 1e-4 * alpha * slope:
                W, loss, P, G = trial, tl, tp, tg
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            break
    if not np.isfinite(W).all() or float(np.max(np.abs(G))) > 1e-4:
        raise RuntimeError("A102 multinomial fit failed")
    return W, float(loss)


def _train_one_game(lex, seed):
    game = Game.new(lex, seed=seed)
    rng = random.Random(seed ^ 0x41313032)
    rows = []
    decisions = []
    ply = 0
    while not game.over:
        if len(game.history) >= MIN_STATE_HISTORY and len(game.bag) >= MIN_STATE_BAG:
            view = game.public_view()
            feat, base = post_reply_features(view, game.history)
            actor = int(view.player)
            rows.append(
                {
                    "game_seed": int(seed),
                    "ply": int(ply),
                    "actor": actor,
                    "bag_count": int(view.bag_count),
                    "margin": int(view.scores[actor] - view.scores[1 - actor]),
                    "features": [float(v) for v in feat],
                    "base_features": [float(v) for v in base],
                }
            )
        view = game.public_view()
        if int(view.bag_count) >= 20:
            support = [
                m
                for m in native_rank_search_candidates(
                    view, candidates=6, candidate_pool="equity"
                )
                if m.kind == "play"
            ]
            if support:
                floor = int(support[0].score)
                guarded = [m for m in support if int(m.score) >= floor]
                if len(guarded) >= 2:
                    idx = rng.randrange(len(guarded))
                    move = guarded[idx]
                    propensity = 1.0 / len(guarded)
                    randomized = True
                else:
                    idx = 0
                    move = support[0]
                    propensity = 1.0
                    randomized = False
                decisions.append(
                    {
                        "game_seed": int(seed),
                        "ply": int(ply),
                        "actor": int(view.player),
                        "bag_count": int(view.bag_count),
                        "support_count": len(support),
                        "guarded_count": len(guarded),
                        "chosen_index": int(idx),
                        "propensity": float(propensity),
                        "randomized": randomized,
                        "support_scores": [int(m.score) for m in support],
                        "chosen_score": int(move.score),
                    }
                )
                game.apply(move)
                ply += 1
                continue
        game.apply(static_equity_continuation(game))
        ply += 1
        if ply > 180:
            raise RuntimeError(f"A102 training game {seed} exceeded plies")
    final = game.scores
    for row in rows:
        a = row["actor"]
        row["label"] = _label(final[a], final[1 - a])
    return rows, decisions


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A102 frozen model")
    t0 = time.perf_counter()
    all_rows = []
    all_decisions = []
    used = []
    for seed in range(TRAIN_GAME_START, TRAIN_GAME_START + TRAIN_GAMES * 2):
        if len(used) >= TRAIN_GAMES:
            break
        rows, decs = _train_one_game(lex, seed)
        all_rows.extend(rows)
        all_decisions.extend(decs)
        used.append(int(seed))
        if len(used) % 50 == 0:
            print(
                json.dumps(
                    {
                        "stage": "train",
                        "games": len(used),
                        "rows": len(all_rows),
                        "elapsed_s": round(time.perf_counter() - t0, 1),
                    }
                ),
                flush=True,
            )
    if len(used) != TRAIN_GAMES:
        raise RuntimeError("insufficient A102 training games")
    Xc = np.asarray([r["features"] for r in all_rows], dtype=np.float64)
    Xb = np.asarray([r["base_features"] for r in all_rows], dtype=np.float64)
    y = np.asarray([r["label"] for r in all_rows], dtype=np.int64)
    Wc, loss_c = _fit_multinomial(Xc, y)
    Wb, loss_b = _fit_multinomial(Xb, y)

    def score(X, W):
        Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
        logits = Xa @ W.T
        logits -= logits.max(axis=1, keepdims=True)
        P = np.exp(logits) / np.exp(logits).sum(axis=1, keepdims=True)
        Y = np.zeros_like(P)
        Y[np.arange(len(y)), y] = 1.0
        return float(np.mean(np.sum((P - Y) ** 2, axis=1))), float(
            np.mean(P.argmax(axis=1) == y)
        )

    bc, ac = score(Xc, Wc)
    bb, ab = score(Xb, Wb)
    with gzip.open(TRAIN_ROWS_PATH, "wt", encoding="utf-8") as f:
        for row in all_rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    with gzip.open(TRAIN_DECISIONS_PATH, "wt", encoding="utf-8") as f:
        for row in all_decisions:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    payload = {
        "schema": "mitsake-a102-weights/v1",
        "experiment": "A102",
        "classes": list(CLASSES),
        "feature_names": list(CANDIDATE_FEATURE_NAMES),
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "candidate_weights": Wc.tolist(),
        "baseline_weights": Wb.tolist(),
        "l2_regularization": L2_REG,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-a102-model-freeze/v1",
        "experiment": "A102",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a102_match_equity_weights.json",
        "weights_sha256": _sha256(WEIGHTS_PATH),
        "model_source_sha256": _sha256(MODEL_SOURCE_PATH),
        "classes": list(CLASSES),
        "feature_names": list(CANDIDATE_FEATURE_NAMES),
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "candidate_weights": Wc.tolist(),
        "baseline_weights": Wb.tolist(),
        "l2_regularization": L2_REG,
        "seed_bands": {
            "train_game_start": used[0],
            "train_game_last": used[-1],
            "train_games": len(used),
            "calib_game_start": CALIB_GAME_START,
            "calib_games": CALIB_GAMES,
            "root_start": ROOT_START,
            "root_max": ROOT_MAX,
            "roots": ROOTS,
            "selection_world_start": SELECTION_START,
            "selection_worlds": SELECTION_WORLDS,
            "eval_world_start": EVAL_START,
            "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START,
            "bootstrap_seed": BOOTSTRAP_SEED,
        },
        "training": {
            "rows": len(all_rows),
            "label_counts": [int(np.sum(y == c)) for c in range(3)],
            "decisions_logged": len(all_decisions),
            "randomized_decisions": int(sum(d["randomized"] for d in all_decisions)),
            "train_candidate_brier": bc,
            "train_baseline_brier": bb,
            "train_candidate_accuracy": ac,
            "train_baseline_accuracy": ab,
            "candidate_objective": loss_c,
            "baseline_objective": loss_b,
            "rows_sha256": _sha256(TRAIN_ROWS_PATH),
            "decisions_sha256": _sha256(TRAIN_DECISIONS_PATH),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-a102-training-evidence/v1",
        "stage": "train",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"],
        "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _collect_static_states(lex, seeds):
    rows = []
    records = []
    for seed in seeds:
        game = Game.new(lex, seed=seed)
        pending = []
        while not game.over:
            if len(game.history) >= MIN_STATE_HISTORY and len(game.bag) >= MIN_STATE_BAG:
                view = game.public_view()
                feat, base = post_reply_features(view, game.history)
                a = int(view.player)
                pending.append(
                    {
                        "game_seed": int(seed),
                        "actor": a,
                        "margin": int(view.scores[a] - view.scores[1 - a]),
                        "bag_count": int(view.bag_count),
                        "features": feat,
                        "base_features": base,
                    }
                )
            game.apply(static_equity_continuation(game))
        final = game.scores
        for row in pending:
            row["label"] = _label(final[row["actor"]], final[1 - row["actor"]])
            rows.append(row)
        records.append({"game_seed": int(seed), "states": len(pending)})
    return rows, records


def _brier_eval(weights, rows):
    Xc = np.asarray([r["features"] for r in rows], dtype=np.float64)
    Xb = np.asarray([r["base_features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["label"] for r in rows], dtype=np.int64)
    Wc = np.asarray(weights["candidate_weights"], dtype=np.float64)
    Wb = np.asarray(weights["baseline_weights"], dtype=np.float64)

    def probs(X, W):
        Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
        logits = Xa @ W.T
        logits -= logits.max(axis=1, keepdims=True)
        exp = np.exp(logits)
        return exp / exp.sum(axis=1, keepdims=True)

    Pc = probs(Xc, Wc)
    Pb = probs(Xb, Wb)
    Y = np.zeros_like(Pc)
    Y[np.arange(len(y)), y] = 1.0
    bc = np.sum((Pc - Y) ** 2, axis=1)
    bb = np.sum((Pb - Y) ** 2, axis=1)
    lc = -np.log(np.clip(Pc[np.arange(len(y)), y], 1e-12, 1.0))
    lb = -np.log(np.clip(Pb[np.arange(len(y)), y], 1e-12, 1.0))
    groups = {}
    for i, r in enumerate(rows):
        g = int(r["game_seed"])
        groups.setdefault(g, [[], [], [], []])
        groups[g][0].append(float(bb[i]))
        groups[g][1].append(float(bc[i]))
        groups[g][2].append(float(lb[i]))
        groups[g][3].append(float(lc[i]))
    seeds = sorted(groups)
    base_b = [float(np.mean(groups[s][0])) for s in seeds]
    cand_b = [float(np.mean(groups[s][1])) for s in seeds]
    base_l = [float(np.mean(groups[s][2])) for s in seeds]
    cand_l = [float(np.mean(groups[s][3])) for s in seeds]
    b_arr = np.asarray(base_b)
    c_arr = np.asarray(cand_b)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    idx = rng.integers(0, len(b_arr), size=(20000, len(b_arr)))
    rel_draws = (b_arr[idx].mean(axis=1) - c_arr[idx].mean(axis=1)) / b_arr[idx].mean(axis=1)
    lo, hi = np.percentile(rel_draws, [2.5, 97.5])
    point = float((b_arr.mean() - c_arr.mean()) / b_arr.mean())
    delta = c_arr - b_arr
    dlo, dhi = np.percentile(
        delta[rng.integers(0, len(delta), size=(20000, len(delta)))].mean(axis=1),
        [2.5, 97.5],
    )
    bins = {}
    for name, pred in (
        ("abs_margin_le_50", lambda m: abs(m) <= 50),
        ("50_lt_abs_margin_le_100", lambda m: 50 < abs(m) <= 100),
        ("abs_margin_gt_100", lambda m: abs(m) > 100),
    ):
        ii = [i for i, r in enumerate(rows) if pred(int(r["margin"]))]
        if ii:
            bins[name] = {
                "rows": len(ii),
                "base_brier": float(np.mean(bb[ii])),
                "cand_brier": float(np.mean(bc[ii])),
                "relative_reduction": float(
                    (np.mean(bb[ii]) - np.mean(bc[ii])) / np.mean(bb[ii])
                ),
            }
    return {
        "rows": len(rows),
        "games": len(seeds),
        "base_brier": float(b_arr.mean()),
        "cand_brier": float(c_arr.mean()),
        "brier_delta_candidate_minus_baseline": float(delta.mean()),
        "brier_delta_ci95": [float(dlo), float(dhi)],
        "relative_brier_reduction": point,
        "relative_brier_reduction_ci95": [float(lo), float(hi)],
        "base_log_loss": float(np.mean(base_l)),
        "cand_log_loss": float(np.mean(cand_l)),
        "margin_bins": bins,
    }


def _root_from_seed(lex, seed, plies):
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
    support = [
        m
        for m in native_rank_search_candidates(
            view, candidates=6, candidate_pool="equity"
        )
        if m.kind == "play"
    ]
    if len(support) < 2:
        return None
    if len([m for m in support if int(m.score) >= int(support[0].score)]) < 2:
        return None
    return view, support


def _selection_root(args):
    root_index, root_seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, root_seed, plies)
    if made is None:
        return {"root_index": root_index, "root_seed": root_seed, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    Wc = np.asarray(weights["candidate_weights"], dtype=np.float64)
    Wb = np.asarray(weights["baseline_weights"], dtype=np.float64)
    floor = int(support[0].score)
    eligible_indices = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [
        SELECTION_START + root_index * SELECTION_WORLDS + w
        for w in range(SELECTION_WORLDS)
    ]
    values_c = {i: 0.0 for i in eligible_indices}
    values_b = {i: 0.0 for i in eligible_indices}
    values_m = {i: 0.0 for i in eligible_indices}
    for i in eligible_indices:
        move = support[i]
        ac = ab = am = 0.0
        for world_seed in sel_seeds:
            game = make_public_world(view, world_seed)
            game.apply(move)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                mp = _mp_from_spread(spread)
                ac += mp
                ab += mp
                am += float(spread)
                continue
            opp_view = game.public_view()
            reply = native_best_play(
                opp_view.board, opp_view.rack, opp_view.lexicon
            ).best
            if reply is None:
                reply = static_equity_continuation(game)
            game.apply(reply)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                mp = _mp_from_spread(spread)
                ac += mp
                ab += mp
                am += float(spread)
                continue
            pv = game.public_view()
            cf, bf = post_reply_features(pv, game.history)
            pc = softmax_probs(Wc, cf)
            pb = softmax_probs(Wb, bf)
            ac += float(pc[2] + 0.5 * pc[1])
            ab += float(pb[2] + 0.5 * pb[1])
            am += float(pv.scores[actor] - pv.scores[1 - actor])
        n = float(SELECTION_WORLDS)
        values_c[i] = ac / n
        values_b[i] = ab / n
        values_m[i] = am / n
    best_c = max(eligible_indices, key=lambda i: (values_c[i], -i))
    best_b = max(eligible_indices, key=lambda i: (values_b[i], -i))
    best_m = max(eligible_indices, key=lambda i: (values_m[i], -i))
    agent_seed = AGENT_START + root_index
    native = _champion(agent_seed).choose(view)
    native_idx = None
    for i, m in enumerate(support):
        if _move_key(m) == _move_key(native):
            native_idx = i
            break
    if native_idx is None:
        raise RuntimeError(f"native action outside support root={root_index}")
    return {
        "root_index": int(root_index),
        "root_seed": int(root_seed),
        "plies": int(plies),
        "invalid": False,
        "actor": actor,
        "support_scores": [int(m.score) for m in support],
        "eligible_indices": eligible_indices,
        "floor": floor,
        "selection_world_seeds": sel_seeds,
        "values_candidate": {str(k): values_c[k] for k in eligible_indices},
        "values_baseline": {str(k): values_b[k] for k in eligible_indices},
        "values_margin": {str(k): values_m[k] for k in eligible_indices},
        "candidate_index": int(best_c),
        "baseline_index": int(best_b),
        "margin_index": int(best_m),
        "native_index": int(native_idx),
        "agent_seed": int(agent_seed),
        "select_ms": (time.perf_counter() - t0) * 1000.0,
    }


def _eval_root(args):
    root_index, root_seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, root_seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    actor = int(view.player)
    eval_seeds = [
        EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)
    ]
    out = []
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
        out.append(
            {
                "mean_mp": float(statistics.fmean(mps)),
                "mean_spread": float(statistics.fmean(spreads)),
            }
        )
    return {
        "root_index": int(root_index),
        "root_seed": int(root_seed),
        "invalid": False,
        "evaluation": out,
        "eval_world_seeds": eval_seeds,
    }


def _boot_ci(values, seed):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return [float(lo), float(hi)]


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("A102 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    calib_seeds = list(range(CALIB_GAME_START, CALIB_GAME_START + CALIB_GAMES))
    calib_rows, calib_records = _collect_static_states(lex, calib_seeds)
    brier = _brier_eval(weights, calib_rows)
    print(
        json.dumps(
            {
                "stage": "brier",
                "rows": brier["rows"],
                "relative_reduction": brier["relative_brier_reduction"],
                "ci95": brier["relative_brier_reduction_ci95"],
                "elapsed_s": round(time.perf_counter() - t0, 1),
            }
        ),
        flush=True,
    )
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError("insufficient A102 holdout roots")
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for fut in as_completed([pool.submit(_selection_root, r) for r in roots]):
            selected.append(fut.result())
    selected.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in selected):
        raise RuntimeError("invalid A102 selection root")
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for fut in as_completed([pool.submit(_eval_root, r) for r in roots]):
            evaluated.append(fut.result())
    evaluated.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in evaluated):
        raise RuntimeError("invalid A102 eval root")
    ev_by = {r["root_index"]: r for r in evaluated}
    rows = []
    for sel in selected:
        idx = sel["root_index"]
        ev = ev_by[idx]
        means = [float(x["mean_mp"]) for x in ev["evaluation"]]
        best = max(means)
        ci = sel["candidate_index"]
        bi = sel["baseline_index"]
        mi = sel["margin_index"]
        ni = sel["native_index"]

        def rank_acc(pred):
            # pred mapping over eligible indices; compare against eval MP
            idxs = sorted(int(k) for k in pred)
            pairs = correct = 0
            for a in range(len(idxs)):
                for b in range(a + 1, len(idxs)):
                    i, j = idxs[a], idxs[b]
                    if pred[str(i)] == pred[str(j)] or means[i] == means[j]:
                        continue
                    pairs += 1
                    if (pred[str(i)] > pred[str(j)]) == (means[i] > means[j]):
                        correct += 1
            return correct / pairs if pairs else None

        rows.append(
            {
                **sel,
                "eval_mp_by_action": means,
                "eval_mp_candidate": means[ci],
                "eval_mp_baseline": means[bi],
                "eval_mp_margin": means[mi],
                "eval_mp_native": means[ni],
                "best_eval_mp": best,
                "regret_candidate": best - means[ci],
                "regret_baseline": best - means[bi],
                "regret_native": best - means[ni],
                "mp_candidate_minus_baseline": means[ci] - means[bi],
                "mp_candidate_minus_native": means[ci] - means[ni],
                "mp_candidate_minus_margin": means[ci] - means[mi],
                "switched_vs_native": ci != ni,
                "switched_vs_baseline": ci != bi,
                "ranking_accuracy_candidate": rank_acc(sel["values_candidate"]),
                "ranking_accuracy_baseline": rank_acc(sel["values_baseline"]),
                "eval_world_seeds": ev["eval_world_seeds"],
            }
        )
    n = len(rows)
    c_minus_b = [float(r["mp_candidate_minus_baseline"]) for r in rows]
    c_minus_n = [float(r["mp_candidate_minus_native"]) for r in rows]
    c_minus_m = [float(r["mp_candidate_minus_margin"]) for r in rows]
    gates = {
        "brier_lower_than_baseline": bool(
            brier["brier_delta_candidate_minus_baseline"] < 0.0
        ),
        "brier_delta_ci95_upper_lt_0": bool(brier["brier_delta_ci95"][1] < 0.0),
        "candidate_mp_gt_baseline": bool(
            statistics.fmean(r["eval_mp_candidate"] for r in rows)
            > statistics.fmean(r["eval_mp_baseline"] for r in rows)
        ),
        "candidate_mp_gt_native": bool(
            statistics.fmean(r["eval_mp_candidate"] for r in rows)
            > statistics.fmean(r["eval_mp_native"] for r in rows)
        ),
        "paired_mp_ci_lower_gt_0": bool(_boot_ci(c_minus_b, BOOTSTRAP_SEED)[0] > 0.0),
        "all_roots_complete": bool(n == ROOTS),
    }
    passed = all(gates.values())
    result = {
        "schema": "mitsake-a102-holdout-results/v1",
        "experiment": "A102",
        "status": "passed" if passed else "failed",
        "gates": gates,
        "brier": brier,
        "holdout_roots": n,
        "selection_worlds": SELECTION_WORLDS,
        "evaluation_worlds": EVAL_WORLDS,
        "eval_mp_mean_candidate": float(
            statistics.fmean(r["eval_mp_candidate"] for r in rows)
        ),
        "eval_mp_mean_baseline": float(
            statistics.fmean(r["eval_mp_baseline"] for r in rows)
        ),
        "eval_mp_mean_margin_ablation": float(
            statistics.fmean(r["eval_mp_margin"] for r in rows)
        ),
        "eval_mp_mean_native": float(
            statistics.fmean(r["eval_mp_native"] for r in rows)
        ),
        "mp_delta_candidate_minus_baseline": float(statistics.fmean(c_minus_b)),
        "mp_delta_candidate_minus_baseline_ci95": _boot_ci(
            c_minus_b, BOOTSTRAP_SEED
        ),
        "mp_delta_candidate_minus_native": float(statistics.fmean(c_minus_n)),
        "mp_delta_candidate_minus_native_ci95": _boot_ci(
            c_minus_n, BOOTSTRAP_SEED
        ),
        "mp_delta_candidate_minus_margin_ablation": float(
            statistics.fmean(c_minus_m)
        ),
        "mp_delta_candidate_minus_margin_ci95": _boot_ci(
            c_minus_m, BOOTSTRAP_SEED
        ),
        "mean_regret_candidate": float(
            statistics.fmean(r["regret_candidate"] for r in rows)
        ),
        "mean_regret_baseline": float(
            statistics.fmean(r["regret_baseline"] for r in rows)
        ),
        "mean_regret_native": float(
            statistics.fmean(r["regret_native"] for r in rows)
        ),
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
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_baseline": int(sum(r["switched_vs_baseline"] for r in rows)),
        "guard_overrides_candidate": 0,
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in rows)),
        "select_ms_max": float(max(r["select_ms"] for r in rows)),
        "calib_records": calib_records,
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    compact = {k: v for k, v in result.items() if k not in ("rows", "calib_records")}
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
