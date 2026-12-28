"""A109 competing outcome hazard chain local screen."""
from __future__ import annotations

import argparse
import json
import hashlib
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
    native_max_play_score,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "A109_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A109_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A109_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a109_hazard_weights.json"

TRAIN_START = 9250000001
TRAIN_GAMES = 400
CALIB_START = 9250100001
CALIB_GAMES = 120
ROOT_START = 9250200001
ROOT_MAX = 9250200240
ROOTS = 60
SEL_START = 9250300001
SEL_WORLDS = 12
EVAL_START = 9250400001
EVAL_WORLDS = 16
AGENT_START = 9250500001
BOOT_SEED = 9250600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
L2 = 1.0
MIN_BAG = 8


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _sha(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def _champion(seed):
    return SearchAgent(
        seed=seed, candidates=6, trials=4, rollout_depth=1,
        rollout_depth_ms_cap=2500.0, exact_endgame=True,
        exact_endgame_tile_threshold=6, candidate_pool="equity",
        reply_eval="max_score", rollout_utility="legacy",
        reject_score_sacrifice_override=True, total_decision_deadline_ms=5000.0,
        search_decision_deadline_reserve_ms=250.0,
        search_cooperative_movegen_deadline=True,
    )


def _move_key(m):
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))


def _mp(x):
    return 1.0 if x > 0 else (0.5 if x == 0 else 0.0)


def _event(max_score, move):
    if max_score < 20:
        return 0  # stall
    if len(move.placements) == 7:
        return 2  # bingo
    return 1  # ordinary


def _train_chunk(task):
    seed_start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(seed_start, seed_start + count):
        game = Game.new(lex, seed=seed)
        snaps = []
        plies = 0
        while not game.over:
            view = game.public_view()
            if len(game.history) >= 2 and len(game.bag) >= MIN_BAG:
                feats, _base = post_reply_features(view, game.history)
                max_score = int(native_max_play_score(view.board, view.rack, view.lexicon).max_score)
                move = static_equity_continuation(game)
                snaps.append({
                    "features": [float(v) for v in feats],
                    "max_score": max_score,
                    "placements": len(move.placements),
                    "move": move,
                    "bag": int(view.bag_count),
                })
            game.apply(static_equity_continuation(game))
            plies += 1
            if plies > 180:
                raise RuntimeError("A109 game exceeded plies")
        for k in range(len(snaps) - 1):
            own = _event(snaps[k]["max_score"], snaps[k]["move"])
            rival = _event(snaps[k + 1]["max_score"], snaps[k + 1]["move"])
            rows.append({
                "game_seed": int(seed),
                "features": snaps[k]["features"],
                "own_label": own,
                "rival_label": rival,
            })
    return rows


def _fit_multinomial(X, y):
    n, d = X.shape
    Xa = np.concatenate((np.ones((n, 1)), X), axis=1)
    Y = np.zeros((n, 3)); Y[np.arange(n), y] = 1.0
    W = np.zeros((3, d + 1))
    pen = np.zeros((2, d + 1)); pen[:, 1:] = L2 / n

    def fg(Wc):
        logits = Xa @ Wc.T
        logits -= logits.max(axis=1, keepdims=True)
        P = np.exp(logits); P /= P.sum(axis=1, keepdims=True)
        nll = -float(np.mean(np.log(np.clip(P[np.arange(n), y], 1e-15, 1.0))))
        loss = nll + 0.5 * float(np.sum(pen * Wc[1:] * Wc[1:]))
        G = ((P - Y).T @ Xa / n)[1:] + pen * Wc[1:]
        return loss, P, G

    loss, P, G = fg(W)
    for _ in range(80):
        if float(np.max(np.abs(G))) < 1e-9:
            break
        S = P[:, :, None] * (np.eye(3)[None, :, :] - P[:, None, :])
        S2 = S[:, 1:, 1:]
        H = np.einsum("nab,nj,nk->ajbk", S2, Xa, Xa).reshape(2 * (d + 1), 2 * (d + 1)) / n
        H += np.diag(pen.ravel())
        direction = -np.linalg.solve(H, G.ravel()).reshape(2, d + 1)
        slope = float(np.sum(G * direction))
        if not np.isfinite(slope) or slope >= 0:
            break
        alpha = 1.0
        accepted = False
        for _ in range(40):
            trial = W.copy(); trial[1:] += alpha * direction
            tl, tp, tg = fg(trial)
            if np.isfinite(tl) and tl <= loss + 1e-4 * alpha * slope:
                W, loss, P, G = trial, tl, tp, tg
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            break
    if not np.isfinite(W).all() or float(np.max(np.abs(G))) > 1e-4:
        raise RuntimeError("A109 multinomial fit failed")
    return W


def _probs(W, feat):
    xa = np.concatenate(([1.0], np.asarray(feat, dtype=np.float64)))
    logits = np.asarray(W) @ xa
    logits -= logits.max()
    e = np.exp(logits)
    return e / e.sum()


def _log_loss(probs, label):
    return -float(np.log(max(1e-12, float(probs[label]))))


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A109 model")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            rows.extend(f.result())
    rows.sort(key=lambda r: (r["game_seed"], len(r["features"])))
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    y_own = np.asarray([r["own_label"] for r in rows], dtype=np.int64)
    y_riv = np.asarray([r["rival_label"] for r in rows], dtype=np.int64)
    W_own = _fit_multinomial(X, y_own)
    W_riv = _fit_multinomial(X, y_riv)
    priors = {}
    for name, labels in (("own", y_own), ("rival", y_riv)):
        c = np.bincount(labels, minlength=3).astype(np.float64)
        priors[name] = (c / c.sum()).tolist()
    payload = {
        "schema": "mitsake-a109-hazard-weights/v1", "experiment": "A109",
        "own_weights": W_own.tolist(), "rival_weights": W_riv.tolist(),
        "priors": priors, "l2": L2,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-a109-model-freeze/v1", "experiment": "A109",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a109_hazard_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH), "l2": L2,
        "seed_bands": {
            "train_start": TRAIN_START, "train_games": TRAIN_GAMES,
            "calib_start": CALIB_START, "calib_games": CALIB_GAMES,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "selection_start": SEL_START, "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
        "training": {"rows": len(rows), "priors": priors,
                     "own_label_counts": np.bincount(y_own, minlength=3).tolist(),
                     "rival_label_counts": np.bincount(y_riv, minlength=3).tolist()},
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-a109-training-evidence/v1", "stage": "train",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"], "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _calib_rows(lex, seeds):
    # reuse train chunk logic on calibration seeds
    rows = []
    # process sequentially per seed via chunks of 1 would be slow; use chunk worker with absolute range
    chunks = [(seed, 30) for seed in range(seeds[0], seeds[-1] + 1, 30)]
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            rows.extend(f.result())
    return rows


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
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    if len([m for m in support if int(m.score) >= int(support[0].score)]) < 2:
        return None
    return view, support


def _hazard_value(feat, W_own, W_riv):
    po = _probs(W_own, feat)
    pr = _probs(W_riv, feat)
    # classes: 0 stall,1 ordinary,2 bingo
    return float(po[2] + pr[2] - po[0] - pr[0])


def _holdout_root(args):
    root_index, seed, plies, W_own, W_riv = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    vals = {i: 0.0 for i in eligible}
    for i in eligible:
        move = support[i]
        acc = 0.0
        for ws in sel_seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            if g.over:
                acc += -1.0 if g.scores[actor] < g.scores[1 - actor] else 0.0
                continue
            opp = g.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(g)
            g.apply(reply)
            if g.over:
                acc += -1.0 if g.scores[actor] < g.scores[1 - actor] else 0.0
                continue
            pv = g.public_view()
            feat, _ = post_reply_features(pv, g.history)
            acc += _hazard_value(feat, W_own, W_riv)
        vals[i] = acc / SEL_WORLDS
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = eligible[0]
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, ni})
    spreads, mps = {}, {}
    for i in uniq:
        ss = []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            sc = finish_terminal_world(g)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([_mp(x) for x in ss]))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi],
        "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "switched_vs_native": ci != ni,
        "select_ms": (time.perf_counter() - t0) * 1000.0,
    }


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("A109 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    W_own = np.asarray(weights["own_weights"], dtype=np.float64)
    W_riv = np.asarray(weights["rival_weights"], dtype=np.float64)
    priors = weights["priors"]
    t0 = time.perf_counter()
    calib_rows = _calib_rows(lex, list(range(CALIB_START, CALIB_START + CALIB_GAMES)))
    # calibration log loss per game
    groups = {}
    for r in calib_rows:
        p_own = _probs(W_own, r["features"])
        p_riv = _probs(W_riv, r["features"])
        cand = 0.5 * (_log_loss(p_own, r["own_label"]) + _log_loss(p_riv, r["rival_label"]))
        base = 0.5 * (_log_loss(priors["own"], r["own_label"]) + _log_loss(priors["rival"], r["rival_label"]))
        groups.setdefault(int(r["game_seed"]), [[], []])
        groups[int(r["game_seed"])][0].append(cand)
        groups[int(r["game_seed"])][1].append(base)
    seeds = sorted(groups)
    cand_ll = np.asarray([np.mean(groups[s][0]) for s in seeds])
    base_ll = np.asarray([np.mean(groups[s][1]) for s in seeds])
    ll_delta = cand_ll - base_ll
    ll_ci = _boot_ci(ll_delta, BOOT_SEED)
    ll_pass = ll_ci[1] < 0
    print(json.dumps({"stage": "logloss", "cand": float(cand_ll.mean()), "base": float(base_ll.mean()), "delta": float(ll_delta.mean()), "ci": ll_ci, "pass": ll_pass, "elapsed_s": round(time.perf_counter() - t0, 1)}), flush=True)
    if not ll_pass:
        result = {"schema": "mitsake-a109-results/v1", "experiment": "A109", "status": "failed_logloss", "event_logloss": {"candidate": float(cand_ll.mean()), "control": float(base_ll.mean()), "delta": float(ll_delta.mean()), "ci95": ll_ci, "rows": len(calib_rows), "games": len(seeds)}, "gates": {"event_log_loss_lower_ci_upper_lt_0": False}}
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), W_own, W_riv))
        seed += 1
    if len(roots) != ROOTS:
        result = {"schema": "mitsake-a109-results/v1", "experiment": "A109", "status": "logloss_passed_insufficient_roots", "valid_roots": len(roots), "required_roots": ROOTS, "event_logloss": {"candidate": float(cand_ll.mean()), "control": float(base_ll.mean()), "delta": float(ll_delta.mean()), "ci95": ll_ci}}
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_holdout_root, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    gates = {
        "event_log_loss_lower_ci_upper_lt_0": True,
        "spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_gt_control": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_control"] for r in results)),
        "paired_spread_ci_lower_gt_0": bool(_boot_ci(cn, BOOT_SEED)[0] > 0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {
        "schema": "mitsake-a109-results/v1", "experiment": "A109",
        "status": "passed" if all(gates.values()) else "failed_policy",
        "gates": gates,
        "event_logloss": {"candidate": float(cand_ll.mean()), "control": float(base_ll.mean()), "delta": float(ll_delta.mean()), "ci95": ll_ci, "rows": len(calib_rows), "games": len(seeds)},
        "holdout_roots": len(results),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in results)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in results)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "spread_candidate_minus_control": float(statistics.fmean(cc)),
        "spread_candidate_minus_control_ci95": _boot_ci(cc, BOOT_SEED),
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in results)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in results)),
        "select_ms_max": float(max(r["select_ms"] for r in results)),
        "rows": results,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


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
