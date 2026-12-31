"""VALUE-110 training-support abstention and calibration shrinkage local screen."""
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
from scrabble_engine.evaluate import equity  # noqa: E402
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
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
WEIGHTS_PATH = DISCOVERY / "VALUE110_WEIGHTS_2026-12-28.json"
FREEZE_PATH = DISCOVERY / "VALUE110_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "VALUE110_TRAINING_EVIDENCE_2026-12-28.json"
DECISIONS_PATH = DISCOVERY / "VALUE110_DEV_DECISIONS_2026-12-28.jsonl.gz"
HOLDOUT_PATH = DISCOVERY / "VALUE110_HOLDOUT_RESULTS_2026-12-28.json"

TRAIN_START = 1336576001
TRAIN_GAMES = 300
CALIB_START = 1336577001
CALIB_GAMES = 120
TRANSFER_START = 1336578001
TRANSFER_GAMES = 80
ROOT_START = 1336580001
ROOT_MAX = 1336580800
ROOTS = 80
SEL_START = 1336590001
SEL_WORLDS = 12
EVAL_START = 1336600001
EVAL_WORLDS = 16
AGENT_START = 1336610001
BOOT_SEED = 1336615001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
MIN_HISTORY = 2
MIN_BAG = 8
BINS = 5
GRID = tuple(round(0.05 * i, 2) for i in range(21))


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


def _train_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    decisions = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        rng = random.Random(seed ^ 0xA110)
        pending = []
        ply = 0
        while not game.over:
            view = game.public_view()
            if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                feat, _ = post_reply_features(view, game.history)
                pending.append({"actor": int(view.player),
                                "features": [float(v) for v in feat]})
            if int(view.bag_count) >= 20:
                support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                floor = int(support[0].score) if support else 0
                guarded = [m for m in support if int(m.score) >= floor]
                if len(guarded) >= 2:
                    choice = rng.randrange(len(guarded))
                    move = guarded[choice]
                    decisions.append({
                        "game_seed": int(seed), "ply": int(ply),
                        "actor": int(view.player), "guarded_count": len(guarded),
                        "propensity": 1.0 / len(guarded), "chosen_index": int(choice),
                        "randomized": True,
                    })
                elif support:
                    move = support[0]
                else:
                    move = static_equity_continuation(game)
                game.apply(move)
            else:
                game.apply(static_equity_continuation(game))
            ply += 1
            if ply > 180:
                raise RuntimeError("VALUE110 training plies")
        final = game.scores
        for r in pending:
            a = int(r["actor"])
            r["game_seed"] = int(seed)
            r["terminal_spread"] = float(final[a] - final[1 - a])
            rows.append(r)
    return rows, decisions


def _static_states_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        pending = []
        ply = 0
        while not game.over:
            view = game.public_view()
            if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                actor = int(view.player)
                feat, _ = post_reply_features(view, game.history)
                pending.append({
                    "actor": actor,
                    "features": [float(v) for v in feat],
                    "margin": float(view.scores[actor] - view.scores[1 - actor]),
                })
            game.apply(static_equity_continuation(game))
            ply += 1
            if ply > 180:
                raise RuntimeError("VALUE110 static plies")
        final = game.scores
        for r in pending:
            a = int(r["actor"])
            r["game_seed"] = int(seed)
            r["terminal_spread"] = float(final[a] - final[1 - a])
            rows.append(r)
    return rows


def _ridge(X, y):
    return np.linalg.solve(X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1]), X.T @ y)


def _nn_median(Z):
    X = np.asarray(Z, dtype=np.float64)
    if len(X) > 1800:
        rng = np.random.default_rng(110)
        X = X[rng.choice(len(X), 1800, replace=False)]
    sq = np.sum(X * X, axis=1)
    D = sq[:, None] + sq[None, :] - 2.0 * (X @ X.T)
    np.fill_diagonal(D, np.inf)
    return float(np.median(np.sqrt(np.maximum(D.min(axis=1), 0.0))))


def _fit_alpha(delta, target):
    den = float(np.sum(delta * delta))
    if den <= 1e-12:
        return 0.0
    a = float(np.sum(delta * target) / den)
    return float(min(1.0, max(0.0, a)))


def _dist_to_train(features, train_Z):
    fv = np.asarray(features, dtype=np.float64)
    return float(np.sqrt(np.min(np.sum((train_Z - fv) ** 2, axis=1))))


def train_stage():
    t0 = time.perf_counter()
    if WEIGHTS_PATH.exists() or FREEZE_PATH.exists():
        raise FileExistsError("refusing to overwrite VALUE110 model")
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows, decisions = [], []
    with ProcessPoolExecutor(max_workers=10) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            r, d = f.result()
            rows.extend(r)
            decisions.extend(d)
    rows.sort(key=lambda r: (r["game_seed"], r["actor"]))
    decisions.sort(key=lambda d: (d["game_seed"], d["ply"]))
    if len(rows) < 500:
        raise RuntimeError(f"insufficient VALUE110 rows {len(rows)}")
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["terminal_spread"] for r in rows], dtype=np.float64)
    w = _ridge(X, y)
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std = np.where(std < 1e-9, 1.0, std)
    train_Z = ((X - mean) / std).tolist()
    d0 = _nn_median(train_Z)
    # calibration static games
    cchunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
    calib = []
    with ProcessPoolExecutor(max_workers=10) as pool:
        for f in as_completed([pool.submit(_static_states_chunk, c) for c in cchunks]):
            calib.extend(f.result())
    calib.sort(key=lambda r: (r["game_seed"], r["features"][0]))
    train_Z_np = np.asarray(train_Z, dtype=np.float64)
    calib_rows = []
    for r in calib:
        fv = np.asarray(r["features"], dtype=np.float64)
        z = (fv - mean) / std
        d = float(np.sqrt(np.min(np.sum((train_Z_np - z) ** 2, axis=1))))
        q = float(w @ fv)
        m = float(r["margin"])
        calib_rows.append({"d": d, "q": q, "m": m, "y": float(r["terminal_spread"])})
    ds = np.asarray([r["d"] for r in calib_rows], dtype=np.float64)
    p95 = float(np.percentile(ds, 95))
    inside_sorted = sorted([r for r in calib_rows if r["d"] <= p95], key=lambda r: r["d"])
    groups = []
    n_inside = len(inside_sorted)
    for b in range(BINS):
        lo = (b * n_inside) // BINS
        hi = ((b + 1) * n_inside) // BINS
        groups.append(inside_sorted[lo:hi])
    edges = [float(max(r["d"] for r in groups[b])) for b in range(BINS - 1)]
    alphas = []
    bin_counts = []
    for g in groups:
        delta = np.asarray([r["q"] - r["m"] for r in g], dtype=np.float64)
        target = np.asarray([r["y"] - r["m"] for r in g], dtype=np.float64)
        alphas.append(_fit_alpha(delta, target))
        bin_counts.append(len(g))
    delta_all = np.asarray([r["q"] - r["m"] for r in calib_rows], dtype=np.float64)
    target_all = np.asarray([r["y"] - r["m"] for r in calib_rows], dtype=np.float64)
    alpha0 = _fit_alpha(delta_all, target_all)
    payload = {
        "schema": "mitsake-value110-weights/v1", "experiment": "VALUE110",
        "weights": [float(v) for v in w],
        "feature_mean": [float(v) for v in mean],
        "feature_std": [float(v) for v in std],
        "train_Z": [[float(v) for v in row] for row in train_Z],
        "d0": d0,
        "calib_edges": edges, "calib_p95": p95,
        "alphas": alphas, "alpha0": alpha0,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with gzip.open(DECISIONS_PATH, "wt", encoding="utf-8") as f:
        for d in decisions:
            f.write(json.dumps(d, sort_keys=True) + "\n")
    freeze = {
        "schema": "mitsake-value110-model-freeze/v1", "experiment": "VALUE110",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": str(WEIGHTS_PATH.relative_to(ROOT)).replace("\\", "/"),
        "weights_sha256": _sha(WEIGHTS_PATH),
        "ridge_alpha": RIDGE_ALPHA, "d0": d0,
        "calib_edges": edges, "calib_p95": p95, "alphas": alphas,
        "alpha0": alpha0, "bin_counts": bin_counts,
        "train_rows": len(rows),
        "decisions_logged": len(decisions),
        "randomized_decisions": int(sum(1 for d in decisions if d["randomized"])),
        "calibration_rows": len(calib_rows),
        "seed_bands": {
            "train_start": TRAIN_START, "train_games": TRAIN_GAMES,
            "calib_start": CALIB_START, "calib_games": CALIB_GAMES,
            "transfer_start": TRANSFER_START, "transfer_games": TRANSFER_GAMES,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "selection_start": SEL_START, "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-value110-training-evidence/v1", "stage": "train",
        "experiment": "VALUE-110",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "d0": d0, "calib_edges": edges, "calib_p95": p95,
        "alphas": alphas, "alpha0": alpha0, "bin_counts": bin_counts,
        "train_rows": len(rows), "decisions_logged": len(decisions),
        "randomized_decisions": int(sum(1 for d in decisions if d["randomized"])),
        "calibration_rows": len(calib_rows),
        "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _alpha_for(d, edges, p95, alphas):
    if d > p95:
        return 0.0
    b = 0
    for e in edges:
        if d >= e:
            b += 1
        else:
            break
    return float(alphas[min(b, len(alphas) - 1)])


def _transfer_stage():
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    w = np.asarray(weights["weights"], dtype=np.float64)
    mean = np.asarray(weights["feature_mean"], dtype=np.float64)
    std = np.asarray(weights["feature_std"], dtype=np.float64)
    train_Z = np.asarray(weights["train_Z"], dtype=np.float64)
    edges = weights["calib_edges"]
    p95 = float(weights["calib_p95"])
    alphas = weights["alphas"]
    alpha0 = float(weights["alpha0"])
    chunks = [(TRANSFER_START + i, 20) for i in range(0, TRANSFER_GAMES, 20)]
    rows = []
    with ProcessPoolExecutor(max_workers=10) as pool:
        for f in as_completed([pool.submit(_static_states_chunk, c) for c in chunks]):
            rows.extend(f.result())
    sq = {"cand": [], "global": [], "unshrunk": [], "legacy": []}
    maes = {"cand": [], "global": [], "unshrunk": [], "legacy": []}
    for r in rows:
        fv = np.asarray(r["features"], dtype=np.float64)
        z = (fv - mean) / std
        d = float(np.sqrt(np.min(np.sum((train_Z - z) ** 2, axis=1))))
        q = float(w @ fv)
        m = float(r["margin"])
        y = float(r["terminal_spread"])
        preds = {
            "cand": m + _alpha_for(d, edges, p95, alphas) * (q - m),
            "global": m + alpha0 * (q - m),
            "unshrunk": q,
            "legacy": m,
        }
        for k, p in preds.items():
            sq[k].append((p - y) ** 2)
            maes[k].append(abs(p - y))
    mses = {k: float(np.mean(v)) for k, v in sq.items()}
    maes_m = {k: float(np.mean(v)) for k, v in maes.items()}
    f_global = float(mses["global"] / mses["cand"]) if mses["cand"] > 0 else 0.0
    f_unshrunk = float(mses["unshrunk"] / mses["cand"]) if mses["cand"] > 0 else 0.0
    return {
        "states": len(rows), "mse": mses, "mae": maes_m,
        "transfer_f_global": f_global,
        "transfer_f_unshrunk": f_unshrunk,
        "gate_transfer_f_gt_1": bool(f_global > 1.0),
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
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    if len([m for m in support if int(m.score) >= floor]) < 2:
        return None
    return view, support


def _root_task(args):
    root_index, seed, plies, weights_path = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    weights = json.loads(Path(weights_path).read_text(encoding="utf-8"))
    w = np.asarray(weights["weights"], dtype=np.float64)
    mean = np.asarray(weights["feature_mean"], dtype=np.float64)
    std = np.asarray(weights["feature_std"], dtype=np.float64)
    train_Z = np.asarray(weights["train_Z"], dtype=np.float64)
    edges = weights["calib_edges"]
    p95 = float(weights["calib_p95"])
    alphas = weights["alphas"]
    t0 = time.perf_counter()
    actor = int(view.player)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    cand_vals, sum_M, sum_D = {}, {}, {}
    novelty_samples = []
    for i in eligible:
        move = support[i]
        ac = 0.0
        sm = 0.0
        sd = 0.0
        for ws in sel_seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            if g.over:
                sp = float(g.scores[actor] - g.scores[1 - actor])
                ac += sp
                sm += sp
                continue
            opp = g.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(g)
            g.apply(reply)
            if g.over:
                sp = float(g.scores[actor] - g.scores[1 - actor])
                ac += sp
                sm += sp
                continue
            pv = g.public_view()
            feat, _ = post_reply_features(pv, g.history)
            fv = np.asarray(feat, dtype=np.float64)
            z = (fv - mean) / std
            d = float(np.sqrt(np.min(np.sum((train_Z - z) ** 2, axis=1))))
            novelty_samples.append(d)
            q = float(w @ fv)
            m = float(pv.scores[actor] - pv.scores[1 - actor])
            a = _alpha_for(d, edges, p95, alphas)
            ac += m + a * (q - m)
            sm += m
            sd += q - m
        cand_vals[i] = ac / SEL_WORLDS
        sum_M[i] = sm / SEL_WORLDS
        sum_D[i] = sd / SEL_WORLDS
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    si = max(eligible, key=lambda i: (eqs[i], -i))
    unshrunk_vals = {i: sum_M[i] + sum_D[i] for i in eligible}
    ui = max(eligible, key=lambda i: (unshrunk_vals[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    spreads, mps = {}, {}
    for i in range(len(support)):
        ss = []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            sc = finish_terminal_world(g)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([_mp(v) for v in ss]))
    best = max(spreads.values())
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "eligible": eligible, "support_scores": [int(m.score) for m in support],
        "eval_spreads": [float(spreads[i]) for i in range(len(support))],
        "eval_mps": [float(mps[i]) for i in range(len(support))],
        "best_eval_spread": float(best),
        "unshrunk_index": int(ui),
        "candidate_index": int(ci),
        "static_index": int(si),
        "native_index": int(ni),
        "candidate_value": float(cand_vals[ci]),
        "novelty": float(statistics.fmean(novelty_samples)) if novelty_samples else 0.0,
        "sum_M": {str(k): float(sum_M[k]) for k in eligible},
        "sum_D": {str(k): float(sum_D[k]) for k in eligible},
        "eqs": {str(k): float(eqs[k]) for k in eligible},
        "select_ms": (time.perf_counter() - t0) * 1000.0,
    }


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def _pick_global(rows, alpha):
    idxs = []
    for r in rows:
        elig = [int(i) for i in r["eligible"]]
        vals = {str(i): r["sum_M"][str(i)] + alpha * r["sum_D"][str(i)] for i in elig}
        idxs.append(max(elig, key=lambda i: (vals[str(i)], -i)))
    return idxs


def holdout_stage():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("VALUE110 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    freeze = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    transfer = _transfer_stage()
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), str(WEIGHTS_PATH)))
        seed += 1
    if len(roots) != ROOTS:
        out = {
            "schema": "mitsake-value110-results/v1", "experiment": "VALUE-110",
            "status": "infeasible_roots", "valid_roots": len(roots),
            "required_roots": ROOTS, "transfer": transfer,
        }
        HOLDOUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2), flush=True)
        return
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    cand_switch_rate = float(sum(1 for r in rows if r["candidate_index"] != r["static_index"]) / len(rows))
    grid_eval = []
    for a in GRID:
        idxs = _pick_global(rows, a)
        sw = float(sum(1 for r, i in zip(rows, idxs) if i != r["static_index"]) / len(rows))
        grid_eval.append({"alpha": float(a), "switch_rate": sw,
                          "idxs": [int(i) for i in idxs]})
    alpha0 = float(freeze["alpha0"])
    chosen = min(grid_eval, key=lambda e: (abs(e["switch_rate"] - cand_switch_rate),
                                            abs(e["alpha"] - alpha0), e["alpha"]))
    matched_alpha = float(chosen["alpha"])
    matched_idxs = chosen["idxs"]

    nov = np.asarray([r["novelty"] for r in rows], dtype=np.float64)
    q90 = float(np.percentile(nov, 90))
    rare_mask = [r["novelty"] >= q90 for r in rows]

    def _metrics(idx_getter):
        spread, mp, regret = [], [], []
        for r, i in zip(rows, idx_getter):
            sp = float(r["eval_spreads"][i])
            spread.append(sp)
            mp.append(float(r["eval_mps"][i]))
            regret.append(float(r["best_eval_spread"] - sp))
        return spread, mp, regret

    cand_sp, cand_mp, cand_reg = _metrics([r["candidate_index"] for r in rows])
    glob_sp, glob_mp, glob_reg = _metrics(matched_idxs)
    un_sp, un_mp, un_reg = _metrics([r["unshrunk_index"] for r in rows])
    stat_sp, stat_mp, stat_reg = _metrics([r["static_index"] for r in rows])
    nat_sp, nat_mp, nat_reg = _metrics([r["native_index"] for r in rows])
    rare_idx = [j for j, flag in enumerate(rare_mask) if flag]
    rare_n = len(rare_idx)
    if rare_n == 0:
        raise RuntimeError("no rare roots")

    def _rare_mean(xs):
        return float(statistics.fmean(xs[j] for j in rare_idx))

    cand_rare_reg = _rare_mean(cand_reg)
    glob_rare_reg = _rare_mean(glob_reg)
    un_rare_reg = _rare_mean(un_reg)
    stat_rare_reg = _rare_mean(stat_reg)
    natal_rare_reg = _rare_mean(nat_reg)
    rare_reduction = float((glob_rare_reg - cand_rare_reg) / glob_rare_reg) if glob_rare_reg > 0 else 0.0
    rare_delta = [float(cand_reg[j] - glob_reg[j]) for j in rare_idx]
    rare_delta_ci = _boot_ci(rare_delta, BOOT_SEED)
    overall_delta = [float(cand_reg[j] - glob_reg[j]) for j in range(len(rows))]
    cn = [float(cand_sp[j] - nat_sp[j]) for j in range(len(rows))]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "rare_regret_reduction_ge_10pct": bool(rare_reduction >= 0.10),
        "rare_regret_delta_ci_upper_lt_0": bool(rare_delta_ci[1] < 0.0),
        "transfer_f_gt_1": bool(transfer["transfer_f_global"] > 1.0),
        "overall_regret_not_worse": bool(statistics.fmean(cand_reg) <= statistics.fmean(glob_reg)),
        "spread_gt_native": bool(statistics.fmean(cand_sp) > statistics.fmean(nat_sp)),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    result = {
        "schema": "mitsake-value110-results/v1", "experiment": "VALUE-110",
        "status": "passed" if all(gates.values()) else "failed",
        "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer,
        "d0": freeze["d0"], "calib_p95": freeze["calib_p95"],
        "alphas": freeze["alphas"], "alpha0": alpha0,
        "candidate_switch_rate": cand_switch_rate,
        "global_matched_alpha": matched_alpha,
        "global_matched_switch_rate": float(chosen["switch_rate"]),
        "novelty_mean": float(np.mean(nov)), "novelty_q90": q90,
        "rare_roots": rare_n,
        "rare_regret_candidate": cand_rare_reg,
        "rare_regret_global_matched": glob_rare_reg,
        "rare_regret_unshrunk": un_rare_reg,
        "rare_regret_static": stat_rare_reg,
        "rare_regret_native": natal_rare_reg,
        "rare_regret_reduction": rare_reduction,
        "rare_regret_delta": float(statistics.fmean(rare_delta)),
        "rare_regret_delta_ci95": rare_delta_ci,
        "overall_regret_candidate": float(statistics.fmean(cand_reg)),
        "overall_regret_global_matched": float(statistics.fmean(glob_reg)),
        "overall_regret_unshrunk": float(statistics.fmean(un_reg)),
        "overall_regret_static": float(statistics.fmean(stat_reg)),
        "overall_regret_native": float(statistics.fmean(nat_reg)),
        "overall_regret_delta": float(statistics.fmean(overall_delta)),
        "eval_spread_candidate": float(statistics.fmean(cand_sp)),
        "eval_spread_global_matched": float(statistics.fmean(glob_sp)),
        "eval_spread_unshrunk": float(statistics.fmean(un_sp)),
        "eval_spread_static": float(statistics.fmean(stat_sp)),
        "eval_spread_native": float(statistics.fmean(nat_sp)),
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_global": float(statistics.fmean([cand_sp[j] - glob_sp[j] for j in range(len(rows))])),
        "eval_mp_candidate": float(statistics.fmean(cand_mp)),
        "eval_mp_global_matched": float(statistics.fmean(glob_mp)),
        "eval_mp_unshrunk": float(statistics.fmean(un_mp)),
        "eval_mp_static": float(statistics.fmean(stat_mp)),
        "eval_mp_native": float(statistics.fmean(nat_mp)),
        "switches_vs_static": int(sum(1 for r in rows if r["candidate_index"] != r["static_index"])),
        "switches_vs_native": int(sum(1 for r in rows if r["candidate_index"] != r["native_index"])),
        "switches_vs_global_matched": int(sum(1 for r, i in zip(rows, matched_idxs) if r["candidate_index"] != i)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in rows)),
        "select_ms_max": float(max(r["select_ms"] for r in rows)),
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("train", "holdout"), required=True)
    a = ap.parse_args()
    if a.stage == "train":
        train_stage()
    else:
        holdout_stage()


if __name__ == "__main__":
    main()
