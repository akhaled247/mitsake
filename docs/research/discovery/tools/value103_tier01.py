"""VALUE-103 Tier 0/1 bounded screening: conditional quantile score forecast."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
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
    post_reply_features,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "VALUE103_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "VALUE103_TRAINING_EVIDENCE_2026-12-28.json"
TRAIN_ROWS_PATH = DISCOVERY / "VALUE103_TRAINING_ROWS_2026-12-28.jsonl.gz"
TRAIN_DECISIONS_PATH = DISCOVERY / "VALUE103_TRAINING_DECISIONS_2026-12-28.jsonl.gz"
HOLDOUT_PATH = DISCOVERY / "VALUE103_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = DISCOVERY / "VALUE103_QUANTILE_WEIGHTS_2026-12-28.json"

TRAIN_GAME_START = 1836000001
TRAIN_GAMES = 300
CALIB_GAME_START = 1835100001
CALIB_GAMES = 120
ROOT_START = 1835000001
ROOT_MAX = 1835000300
ROOTS = 120
SELECTION_START = 1835200001
SELECTION_WORLDS = 12
EVAL_START = 1835300001
EVAL_WORLDS = 16
AGENT_START = 1835400001
BOOTSTRAP_SEED = 1835500001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
TAUS = (0.10, 0.25, 0.50, 0.75, 0.90)
ADAM_STEPS = 1200
ADAM_LR = 0.05
MIN_STATE_BAG = 8
MIN_STATE_HISTORY = 2
LINK_SCALE = 10.0


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _sha256(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _champion(seed):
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


def _move_key(move):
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


def _mp(spread):
    return 1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)


def _lane_count(board):
    grid = board.grid
    open_rows = 0
    open_cols = 0
    for r in range(15):
        occ = any(grid[r][c] is not None for c in range(15))
        emp = any(grid[r][c] is None for c in range(15))
        if occ and emp:
            open_rows += 1
    for c in range(15):
        occ = any(grid[r][c] is not None for r in range(15))
        emp = any(grid[r][c] is None for r in range(15))
        if occ and emp:
            open_cols += 1
    return open_rows + open_cols


def _augment_lane_features(view, feat):
    lane = min(1.0, float(_lane_count(view.board)) / 30.0)
    leave_norm = float(feat[3]) / 50.0
    return [float(x) for x in feat] + [lane, leave_norm * lane]


def _fit_quantile(X, y, tau):
    Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
    n, d = Xa.shape
    w = np.linalg.lstsq(Xa, y, rcond=None)[0].astype(np.float64)
    m = np.zeros(d)
    v = np.zeros(d)
    beta1, beta2, eps = 0.9, 0.999, 1e-8
    for step in range(1, ADAM_STEPS + 1):
        pred = Xa @ w
        direction = np.where(y >= pred, -tau, 1.0 - tau)
        grad = Xa.T @ direction / n
        m = beta1 * m + (1 - beta1) * grad
        v = beta2 * v + (1 - beta2) * (grad * grad)
        mhat = m / (1 - beta1 ** step)
        vhat = v / (1 - beta2 ** step)
        w -= ADAM_LR * mhat / (np.sqrt(vhat) + eps)
    return w


def _quantile_loss(y, pred, tau):
    diff = y - pred
    return float(np.mean(np.where(diff >= 0, tau * diff, (tau - 1.0) * diff)))


def _train_one_game(lex, seed):
    game = Game.new(lex, seed=seed)
    rng = random.Random(seed ^ 0x41313033)
    rows = []
    decisions = []
    ply = 0
    while not game.over:
        if len(game.history) >= MIN_STATE_HISTORY and len(game.bag) >= MIN_STATE_BAG:
            view = game.public_view()
            feat, base = post_reply_features(view, game.history)
            a = int(view.player)
            rows.append(
                {
                    "game_seed": int(seed),
                    "ply": int(ply),
                    "actor": a,
                    "bag_count": int(view.bag_count),
                    "margin": int(view.scores[a] - view.scores[1 - a]),
                    "features": _augment_lane_features(view, feat),
                    "base_features": [float(x) for x in feat],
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
                    prop = 1.0 / len(guarded)
                    randomized = True
                else:
                    idx = 0
                    move = support[0]
                    prop = 1.0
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
                        "propensity": float(prop),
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
            raise RuntimeError(f"VALUE103 training game {seed} exceeded plies")
    final = game.scores
    for row in rows:
        a = row["actor"]
        row["terminal_spread"] = int(final[a] - final[1 - a])
    return rows, decisions


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite VALUE103 frozen model")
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
        if len(used) % 100 == 0:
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
        raise RuntimeError("insufficient VALUE103 training games")
    Xc = np.asarray([r["features"] for r in all_rows], dtype=np.float64)
    Xb = np.asarray([r["base_features"] for r in all_rows], dtype=np.float64)
    y = np.asarray([r["terminal_spread"] - r["margin"] for r in all_rows], dtype=np.float64)
    Wc = np.asarray([_fit_quantile(Xc, y, tau) for tau in TAUS], dtype=np.float64)
    Wb = np.asarray([_fit_quantile(Xb, y, tau) for tau in TAUS], dtype=np.float64)
    Xca = np.concatenate((np.ones((len(Xc), 1)), Xc), axis=1)
    w_mean = np.linalg.lstsq(Xca, y, rcond=None)[0].astype(np.float64)
    resid = y - Xca @ w_mean
    residual_quantiles = [float(v) for v in np.quantile(resid, TAUS)]

    def _pred_sorted(X, W):
        Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
        return np.sort(Xa @ np.asarray(W, dtype=np.float64).T, axis=1)

    def train_loss(X, W):
        pred = _pred_sorted(X, W)
        vals = []
        for k, tau in enumerate(TAUS):
            vals.append(_quantile_loss(y, pred[:, k], tau))
        return float(2.0 * statistics.fmean(vals))

    tc = train_loss(Xc, Wc)
    tb = train_loss(Xb, Wb)
    with gzip.open(TRAIN_ROWS_PATH, "wt", encoding="utf-8") as f:
        for row in all_rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    with gzip.open(TRAIN_DECISIONS_PATH, "wt", encoding="utf-8") as f:
        for row in all_decisions:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    payload = {
        "schema": "mitsake-value103-weights/v1",
        "experiment": "VALUE103",
        "taus": list(TAUS),
        "feature_names": list(CANDIDATE_FEATURE_NAMES) + ["lane_count", "leave_x_lane_count"],
        "base_feature_names": list(CANDIDATE_FEATURE_NAMES),
        "candidate_weights": Wc.tolist(),
        "baseline_weights": Wb.tolist(),
        "mean_weights": [float(v) for v in w_mean],
        "residual_quantiles": residual_quantiles,
        "adams_steps": ADAM_STEPS,
        "adam_lr": ADAM_LR,
        "link_scale": LINK_SCALE,
        "target": "remaining_margin",
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-value103-model-freeze/v1",
        "experiment": "VALUE103",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "weights_file": "docs/research/discovery/VALUE103_QUANTILE_WEIGHTS_2026-12-28.json",
        "weights_sha256": _sha256(WEIGHTS_PATH),
        "taus": list(TAUS),
        "feature_names": list(CANDIDATE_FEATURE_NAMES) + ["lane_count", "leave_x_lane_count"],
        "base_feature_names": list(CANDIDATE_FEATURE_NAMES),
        "candidate_weights": Wc.tolist(),
        "baseline_weights": Wb.tolist(),
        "adams_steps": ADAM_STEPS,
        "adam_lr": ADAM_LR,
        "link_scale": LINK_SCALE,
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
            "decisions_logged": len(all_decisions),
            "randomized_decisions": int(sum(d["randomized"] for d in all_decisions)),
            "train_candidate_crps_proxy": tc,
            "train_baseline_crps_proxy": tb,
            "rows_sha256": _sha256(TRAIN_ROWS_PATH),
            "decisions_sha256": _sha256(TRAIN_DECISIONS_PATH),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-value103-training-evidence/v1",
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
                        "features": _augment_lane_features(view, feat),
                        "base_features": [float(x) for x in feat],
                    }
                )
            game.apply(static_equity_continuation(game))
        final = game.scores
        for row in pending:
            a = row["actor"]
            row["terminal_spread"] = int(final[a] - final[1 - a])
            rows.append(row)
    return rows


def _crps_eval(weights, rows):
    Xc = np.asarray([r["features"] for r in rows], dtype=np.float64)
    Xb = np.asarray([r["base_features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["terminal_spread"] - r["margin"] for r in rows], dtype=np.float64)
    margin = np.asarray([r["margin"] for r in rows], dtype=np.float64)
    Wc = np.asarray(weights["candidate_weights"], dtype=np.float64)
    Wb = np.asarray(weights["baseline_weights"], dtype=np.float64)
    w_mean = np.asarray(weights["mean_weights"], dtype=np.float64)
    resq = np.asarray(weights["residual_quantiles"], dtype=np.float64)
    Xca = np.concatenate((np.ones((len(Xc), 1)), Xc), axis=1)
    Xba = np.concatenate((np.ones((len(Xb), 1)), Xb), axis=1)
    pred_c = np.sort(Xca @ Wc.T, axis=1)
    pred_b = np.sort(Xba @ Wb.T, axis=1)
    common_mean = Xca @ w_mean
    pred_common = np.sort(common_mean[:, None] + resq[None, :], axis=1)

    def _loss_rows(pred):
        out = []
        for k, tau in enumerate(TAUS):
            diff = y - pred[:, k]
            out.append(np.where(diff >= 0, tau * diff, (tau - 1.0) * diff))
        return 2.0 * np.mean(np.stack(out), axis=0)

    cand_crps = _loss_rows(pred_c)
    base_crps = _loss_rows(pred_b)
    common_crps = _loss_rows(pred_common)
    groups = {}
    for i, r in enumerate(rows):
        g = groups.setdefault(int(r["game_seed"]), [[], [], []])
        g[0].append(float(base_crps[i]))
        g[1].append(float(cand_crps[i]))
        g[2].append(float(common_crps[i]))
    seeds = sorted(groups)
    base_g = np.asarray([np.mean(groups[s][0]) for s in seeds])
    cand_g = np.asarray([np.mean(groups[s][1]) for s in seeds])
    common_g = np.asarray([np.mean(groups[s][2]) for s in seeds])
    delta = cand_g - base_g
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    idx = rng.integers(0, len(delta), size=(20000, len(delta)))
    draws = delta[idx].mean(axis=1)
    d_lo, d_hi = np.percentile(draws, [2.5, 97.5])
    rel_point = float((base_g.mean() - cand_g.mean()) / base_g.mean())
    rel_draws = (base_g[idx].mean(axis=1) - cand_g[idx].mean(axis=1)) / base_g[idx].mean(axis=1)
    r_lo, r_hi = np.percentile(rel_draws, [2.5, 97.5])
    rel_common = float((common_g.mean() - cand_g.mean()) / common_g.mean())
    sse_b = float(np.sum((y - pred_b[:, 2]) ** 2))
    sse_c = float(np.sum((y - pred_c[:, 2]) ** 2))
    df_diff = 2.0
    df_den = max(1.0, float(len(y) - 16))
    f_transfer = float(((sse_b - sse_c) / df_diff) / (sse_c / df_den))
    return {
        "rows": len(rows), "games": len(seeds),
        "base_crps_proxy": float(base_g.mean()),
        "cand_crps_proxy": float(cand_g.mean()),
        "common_crps_proxy": float(common_g.mean()),
        "delta_candidate_minus_baseline": float(delta.mean()),
        "delta_ci95": [float(d_lo), float(d_hi)],
        "relative_reduction": rel_point,
        "relative_reduction_ci95": [float(r_lo), float(r_hi)],
        "relative_reduction_vs_common": rel_common,
        "transfer_f": f_transfer,
        "per_tau_pinball": {
            f"{tau:.2f}": {
                "base": _quantile_loss(y, pred_b[:, k], tau),
                "candidate": _quantile_loss(y, pred_c[:, k], tau),
                "common": _quantile_loss(y, pred_common[:, k], tau),
            }
            for k, tau in enumerate(TAUS)
        },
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


def _quantile_scores(w, feat, margin):
    xa = np.concatenate(([1.0], np.asarray(feat, dtype=np.float64)))
    qs = sorted(float(row @ xa) + float(margin) for row in w)
    vals = []
    for q in qs:
        z = max(-50.0, min(50.0, q / LINK_SCALE))
        vals.append(1.0 / (1.0 + np.exp(-z)))
    return float(np.mean(vals))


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
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [
        SELECTION_START + root_index * SELECTION_WORLDS + w
        for w in range(SELECTION_WORLDS)
    ]
    vc = {i: 0.0 for i in eligible}
    vb = {i: 0.0 for i in eligible}
    vm = {i: 0.0 for i in eligible}
    for i in eligible:
        move = support[i]
        ac = ab = am = 0.0
        for world_seed in sel_seeds:
            game = make_public_world(view, world_seed)
            game.apply(move)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                mp = _mp(spread)
                ac += mp
                ab += mp
                am += float(spread)
                continue
            opp = game.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(game)
            game.apply(reply)
            if game.over:
                spread = int(game.scores[actor]) - int(game.scores[1 - actor])
                mp = _mp(spread)
                ac += mp
                ab += mp
                am += float(spread)
                continue
            pv = game.public_view()
            _cf13, _bf3 = post_reply_features(pv, game.history)
            bf = [float(x) for x in _cf13]
            cf = _augment_lane_features(pv, _cf13)
            margin_pv = float(int(pv.scores[actor]) - int(pv.scores[1 - actor]))
            ac += _quantile_scores(Wc, cf, margin_pv)
            ab += _quantile_scores(Wb, bf, margin_pv)
            am += margin_pv
        n = float(SELECTION_WORLDS)
        vc[i] = ac / n
        vb[i] = ab / n
        vm[i] = am / n
    bc = max(eligible, key=lambda i: (vc[i], -i))
    bb = max(eligible, key=lambda i: (vb[i], -i))
    bm = max(eligible, key=lambda i: (vm[i], -i))
    select_ms_val = (time.perf_counter() - t0) * 1000.0
    agent_seed = AGENT_START + root_index
    native = _champion(agent_seed).choose(view)
    ni = next(
        (i for i, m in enumerate(support) if _move_key(m) == _move_key(native)),
        None,
    )
    if ni is None:
        raise RuntimeError(f"native outside support root={root_index}")
    return {
        "root_index": int(root_index),
        "root_seed": int(root_seed),
        "plies": int(plies),
        "invalid": False,
        "actor": actor,
        "support_scores": [int(m.score) for m in support],
        "eligible_indices": eligible,
        "floor": floor,
        "values_candidate": {str(k): vc[k] for k in eligible},
        "values_baseline": {str(k): vb[k] for k in eligible},
        "values_margin": {str(k): vm[k] for k in eligible},
        "candidate_index": int(bc),
        "baseline_index": int(bb),
        "margin_index": int(bm),
        "native_index": int(ni),
        "agent_seed": int(agent_seed),
        "select_ms": float(select_ms_val),
    }


def _eval_root(args):
    root_index, root_seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, root_seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    actor = int(view.player)
    seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    out = []
    for move in support:
        mps = []
        spreads = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            scores = finish_terminal_world(g)
            sp = int(scores[actor]) - int(scores[1 - actor])
            spreads.append(sp)
            mps.append(_mp(sp))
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
        "eval_world_seeds": seeds,
    }


def _boot_ci(values, seed):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return [float(lo), float(hi)]


def main():
    lex = _lexicon()
    if not FREEZE_PATH.exists() or not WEIGHTS_PATH.exists():
        raise FileNotFoundError("VALUE103 freeze/weights missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    calib_rows = _collect_static_states(lex, list(range(CALIB_GAME_START, CALIB_GAME_START + CALIB_GAMES)))
    crps = _crps_eval(weights, calib_rows)
    calibration = {
        "games": int(crps["games"]), "rows": int(crps["rows"]),
        "crps_candidate": float(crps["cand_crps_proxy"]), "crps_control": float(crps["base_crps_proxy"]),
        "common_crps_proxy": float(crps["common_crps_proxy"]),
        "crps_delta_per_game_mean": float(crps["delta_candidate_minus_baseline"]),
        "crps_delta_ci95": crps["delta_ci95"],
        "relative_reduction": float(crps["relative_reduction"]),
        "relative_reduction_ci95": crps["relative_reduction_ci95"],
        "relative_reduction_vs_common": float(crps["relative_reduction_vs_common"]),
        "transfer_f": float(crps["transfer_f"]),
    }
    print(json.dumps({"stage": "calib", "candidate_crps": calibration["crps_candidate"], "control_crps": calibration["crps_control"], "delta": calibration["crps_delta_per_game_mean"], "rows": calibration["rows"]}), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient VALUE103 roots {len(roots)}")
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for fut in as_completed([pool.submit(_selection_root, r) for r in roots]):
            selected.append(fut.result())
    selected.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in selected) or len(selected) != ROOTS:
        raise RuntimeError("invalid VALUE103 selection root")
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for fut in as_completed([pool.submit(_eval_root, r) for r in roots]):
            evaluated.append(fut.result())
    evaluated.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in evaluated) or len(evaluated) != ROOTS:
        raise RuntimeError("invalid VALUE103 eval root")
    ev_by = {r["root_index"]: r for r in evaluated}
    rows = []
    for sel in selected:
        idx = sel["root_index"]
        ev = ev_by[idx]["evaluation"]
        mean_mp = [float(x["mean_mp"]) for x in ev]
        mean_spread = [float(x["mean_spread"]) for x in ev]
        ci_ = sel["candidate_index"]; bi_ = sel["baseline_index"]; ni_ = sel["native_index"]
        best = max(mean_mp)
        rows.append({
            "root_index": idx, "root_seed": int(sel["root_seed"]),
            "eval_mp_candidate": mean_mp[ci_], "eval_mp_control": mean_mp[bi_], "eval_mp_native": mean_mp[ni_],
            "eval_spread_candidate": mean_spread[ci_], "eval_spread_control": mean_spread[bi_], "eval_spread_native": mean_spread[ni_],
            "regret_candidate": best - mean_mp[ci_], "regret_control": best - mean_mp[bi_],
            "switched_vs_native": ci_ != ni_, "switched_vs_control": ci_ != bi_,
            "select_ms": float(sel["select_ms"]),
        })
    cn = [float(r["eval_spread_candidate"]) - float(r["eval_spread_native"]) for r in rows]
    cc = [float(r["eval_spread_candidate"]) - float(r["eval_spread_control"]) for r in rows]
    mpd = [float(r["eval_mp_candidate"]) - float(r["eval_mp_native"]) for r in rows]
    regd = [float(r["regret_candidate"]) - float(r["regret_control"]) for r in rows]
    sel_ms = [float(r["select_ms"]) for r in rows]
    slow = int(sum(1 for v in sel_ms if v > 4500.0))
    sw_native = int(sum(1 for r in rows if r["switched_vs_native"]))
    tier0_pass = bool(len(rows) == ROOTS and float(statistics.fmean(sel_ms)) <= 2000.0 and slow / max(1, len(rows)) <= 0.05 and sw_native / len(rows) >= 0.01)
    tier0 = {
        "valid_roots": len(rows), "required_roots": ROOTS,
        "root_seed_min": int(roots[0][1]), "root_seed_max": int(roots[-1][1]),
        "activation_rate": 1.0, "switches_vs_native": sw_native,
        "switch_rate_vs_native": sw_native / len(rows),
        "select_ms_mean": float(statistics.fmean(sel_ms)), "select_ms_max": float(max(sel_ms)),
        "slow_roots_gt_4500ms": slow, "slow_fraction": slow / len(rows), "pass": tier0_pass,
    }
    spread_n_mean = float(statistics.fmean(cn)); spread_c_mean = float(statistics.fmean(cc)); mp_mean = float(statistics.fmean(mpd))
    spread_n_ci = _boot_ci(cn, BOOTSTRAP_SEED); spread_c_ci = _boot_ci(cc, BOOTSTRAP_SEED); mp_ci = _boot_ci(mpd, BOOTSTRAP_SEED)
    reg_mean = float(statistics.fmean(regd)); reg_ci = _boot_ci(regd, BOOTSTRAP_SEED)
    reg_q25_delta = float(np.percentile([r["regret_candidate"] for r in rows], 25) - np.percentile([r["regret_control"] for r in rows], 25))
    crps_delta = float(calibration["crps_delta_per_game_mean"]); crps_ci = calibration["crps_delta_ci95"]
    MEME_SPREAD = 2.0
    if (tier0_pass and crps_delta < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and reg_mean <= 0.0 and reg_q25_delta <= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or crps_ci[0] > 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0 or reg_ci[0] > 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-value103-tier01/v1", "experiment": "VALUE-103", "tier": "Tier 0 + Tier 1",
        "decision": decision, "tier0": tier0, "calibration": calibration, "policy_roots": len(rows),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in rows)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in rows)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in rows)),
        "delta_spread_candidate_minus_native": spread_n_mean, "delta_spread_native_ci95": spread_n_ci,
        "delta_spread_candidate_minus_control": spread_c_mean, "delta_spread_control_ci95": spread_c_ci,
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
        "delta_mp_candidate_minus_native": mp_mean, "delta_mp_ci95": mp_ci,
        "regret_candidate": float(statistics.fmean(r["regret_candidate"] for r in rows)),
        "regret_control": float(statistics.fmean(r["regret_control"] for r in rows)),
        "regret_delta_candidate_minus_control": reg_mean, "regret_delta_ci95": reg_ci,
        "regret_q25_candidate": float(np.percentile([r["regret_candidate"] for r in rows], 25)),
        "regret_q25_control": float(np.percentile([r["regret_control"] for r in rows], 25)),
        "regret_q25_delta": reg_q25_delta,
        "switches_vs_control": int(sum(1 for r in rows if r["switched_vs_control"])),
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND crps_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND regret_delta mean <= 0 AND lower_quartile_regret delta <= 0",
        "prune_rule": "Tier0 fail OR crps_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR regret_delta CI lower > 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
