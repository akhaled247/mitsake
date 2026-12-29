"""VALUE-108 selective-retention IPW correction local screen."""
from __future__ import annotations

import argparse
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

from scrabble_engine.a101_paired_advantage_model import move_features  # noqa: E402
from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "VALUE108_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "VALUE108_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "VALUE108_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = DISCOVERY / "VALUE108_SELECTIVE_WEIGHTS_2026-12-28.json"

SELECTIVE_START = 1300000001
SELECTIVE_END = 1300000600
UNIFORM_START = 1300100001
UNIFORM_END = 1300100600
TRAIN_ROWS = 240
ROOT_START = 1300200001
ROOT_MAX = 1300200240
ROOTS = 80
EVAL_START = 1300400001
EVAL_WORLDS = 16
AGENT_START = 1300500001
BOOT_SEED = 1300600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RANK_WEIGHTS = (0.30, 0.24, 0.19, 0.13, 0.09, 0.05)
RIDGE_ALPHA = 10.0
FOLDS = 4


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
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    return view, support, eligible


def _fit_ridge(X, y, weights=None):
    Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
    pen = np.eye(Xa.shape[1]) * RIDGE_ALPHA
    pen[0, 0] = 0.0
    if weights is None:
        return np.linalg.solve(Xa.T @ Xa + pen, Xa.T @ y)
    W = np.asarray(weights, dtype=np.float64)[:, None]
    return np.linalg.solve(Xa.T @ (W * Xa) + pen, Xa.T @ (weights * y))


def _predict(w, feat):
    return float(np.asarray(w) @ np.concatenate(([1.0], np.asarray(feat, dtype=np.float64))))


def _train_chunk(task):
    start, count, mode = task
    lex = _lexicon()
    rows = []
    tag = 0xA10801 if mode == "selective" else 0xB10801
    for seed in range(start, start + count):
        plies = PREFIX_PLIES[seed % len(PREFIX_PLIES)]
        made = _root_from_seed(lex, seed, plies)
        if made is None:
            continue
        view, support, eligible = made
        rng = random.Random(seed ^ tag)
        if mode == "selective":
            ranked = sorted(eligible, key=lambda i: (-int(support[i].score), i))
            raw = RANK_WEIGHTS[:len(ranked)]
            total = float(sum(raw))
            probs = [float(w / total) for w in raw]
            draw = rng.random()
            acc = 0.0
            picked_pos = len(ranked) - 1
            for pos, p in enumerate(probs):
                acc += p
                if draw < acc:
                    picked_pos = pos
                    break
            idx = int(ranked[picked_pos])
            prop = float(probs[picked_pos])
        else:
            idx = int(eligible[rng.randrange(len(eligible))])
            prop = 1.0 / len(eligible)
        feat = [float(v) for v in move_features(view, support[idx])]
        game = Game.new(lex, seed=seed)
        for _ in range(plies):
            game.apply(static_equity_continuation(game))
        actor = int(view.player)
        game.apply(support[idx])
        sc = finish_terminal_world(game)
        rows.append({
            "game_seed": int(seed), "plies": int(plies), "mode": mode,
            "actor": int(actor), "action_index": idx,
            "features": feat, "propensity": float(prop),
            "outcome": float(int(sc[actor]) - int(sc[1 - actor])),
            "guarded_count": len(eligible),
        })
    return rows


def _collect_block(mode, start, end):
    chunks = [(s, min(60, end - s + 1), mode) for s in range(start, end + 1, 60)]
    rows = []
    with ProcessPoolExecutor(max_workers=10) as pool:
        futs = [pool.submit(_train_chunk, c) for c in chunks]
        for f in as_completed(futs):
            rows.extend(f.result())
    rows.sort(key=lambda r: r["game_seed"])
    if len(rows) < TRAIN_ROWS:
        raise RuntimeError(f"insufficient VALUE108 {mode} rows {len(rows)}")
    return rows[:TRAIN_ROWS]


def train():
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing overwrite VALUE108 model")
    t0 = time.perf_counter()
    sel = _collect_block("selective", SELECTIVE_START, SELECTIVE_END)
    uni = _collect_block("uniform", UNIFORM_START, UNIFORM_END)
    Xs = np.asarray([r["features"] for r in sel], dtype=np.float64)
    ys = np.asarray([r["outcome"] for r in sel], dtype=np.float64)
    ps = np.asarray([r["propensity"] for r in sel], dtype=np.float64)
    fold = np.asarray([i % FOLDS for i in range(len(sel))], dtype=np.int64)
    oof = np.zeros(len(sel), dtype=np.float64)
    fold_models = []
    for f in range(FOLDS):
        tr = np.where(fold != f)[0]
        te = np.where(fold == f)[0]
        w = _fit_ridge(Xs[tr], ys[tr])
        fold_models.append([float(v) for v in w])
        Xa_te = np.concatenate((np.ones((len(te), 1)), Xs[te]), axis=1)
        oof[te] = Xa_te @ w
    resid = ys - oof
    w_resid = _fit_ridge(Xs, resid, weights=1.0 / ps)
    Xu = np.asarray([r["features"] for r in uni], dtype=np.float64)
    yu = np.asarray([r["outcome"] for r in uni], dtype=np.float64)
    w_uni = _fit_ridge(Xu, yu)
    w_ipw = 1.0 / ps
    ess = float((w_ipw.sum() ** 2) / np.sum(w_ipw ** 2))
    payload = {
        "schema": "mitsake-value108-weights/v1", "experiment": "VALUE108",
        "fold_q_weights": fold_models,
        "residual_weights": [float(v) for v in w_resid],
        "uniform_q_weights": [float(v) for v in w_uni],
        "ridge_alpha": RIDGE_ALPHA, "folds": FOLDS,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-value108-model-freeze/v1", "experiment": "VALUE108",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": str(WEIGHTS_PATH.relative_to(ROOT)).replace("\\", "/"),
        "weights_sha256": _sha(WEIGHTS_PATH),
        "ridge_alpha": RIDGE_ALPHA, "folds": FOLDS,
        "seed_bands": {
            "selective_start": SELECTIVE_START, "selective_end": SELECTIVE_END,
            "uniform_start": UNIFORM_START, "uniform_end": UNIFORM_END,
            "train_rows": TRAIN_ROWS, "root_start": ROOT_START,
            "root_max": ROOT_MAX, "roots": ROOTS, "eval_start": EVAL_START,
            "eval_worlds": EVAL_WORLDS, "agent_start": AGENT_START,
            "bootstrap_seed": BOOT_SEED,
        },
        "training": {
            "selective_rows": len(sel), "uniform_rows": len(uni),
            "selective_mean_propensity": float(ps.mean()),
            "selective_min_propensity": float(ps.min()),
            "selective_max_propensity": float(ps.max()),
            "selective_ess": ess,
            "selective_ess_fraction": float(ess / len(sel)),
            "selective_outcome_mean": float(ys.mean()),
            "uniform_outcome_mean": float(yu.mean()),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-value108-training-evidence/v1", "stage": "train",
        "experiment": "VALUE-108",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"], "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _eval_root(args):
    idx, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": int(idx), "invalid": True}
    view, support, eligible = made
    actor = int(view.player)
    feats = [[float(v) for v in move_features(view, support[i])] for i in range(len(support))]
    seeds = [EVAL_START + idx * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    vals = []
    for i in range(len(support)):
        ss = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            sc = finish_terminal_world(g)
            ss.append(float(sc[actor] - sc[1 - actor]))
        vals.append(float(statistics.fmean(ss)))
    return {
        "root_index": int(idx), "root_seed": int(seed), "plies": int(plies),
        "invalid": False, "features": feats, "evaluation": vals,
        "eligible": [int(i) for i in eligible], "actor": actor,
        "support_scores": [int(m.score) for m in support],
        "support_len": len(support),
    }


def _native_root(args):
    idx, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": int(idx), "invalid": True}
    view, support, _ = made
    native = _champion(AGENT_START + idx).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    return {"root_index": int(idx), "native_index": int(ni)}


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("VALUE108 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    fold_ws = [np.asarray(w, dtype=np.float64) for w in weights["fold_q_weights"]]
    w_res = np.asarray(weights["residual_weights"], dtype=np.float64)
    w_uni = np.asarray(weights["uniform_q_weights"], dtype=np.float64)
    t0 = time.perf_counter()
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        out = {"schema": "mitsake-value108-results/v1", "experiment": "VALUE-108",
               "status": "infeasible_roots", "valid_roots": len(roots),
               "required_roots": ROOTS}
        HOLDOUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2)); return
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(_eval_root, r) for r in roots]
        for f in as_completed(futs):
            rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    for r in rows:
        feats = r["features"]
        ev = r["evaluation"]
        eligible = r["eligible"]
        cand_vals = []
        ctrl_vals = []
        for feat in feats:
            xa = np.concatenate(([1.0], np.asarray(feat, dtype=np.float64)))
            qmean = float(np.mean([w @ xa for w in fold_ws]))
            cand_vals.append(qmean + float(w_res @ xa))
            ctrl_vals.append(float(w_uni @ xa))
        ci = max(eligible, key=lambda i: (cand_vals[i], -i))
        ui = max(eligible, key=lambda i: (ctrl_vals[i], -i))
        r["candidate_index"] = int(ci)
        r["control_index"] = int(ui)
        r["cand_pred"] = float(cand_vals[ci])
        r["ctrl_pred"] = float(ctrl_vals[ui])
        r["ref_candidate"] = float(ev[ci])
        r["ref_control"] = float(ev[ui])
        r["abs_bias_candidate"] = abs(r["cand_pred"] - r["ref_candidate"])
        r["abs_bias_control"] = abs(r["ctrl_pred"] - r["ref_control"])
        r["sq_err_candidate"] = (r["cand_pred"] - r["ref_candidate"]) ** 2
        r["sq_err_control"] = (r["ctrl_pred"] - r["ref_control"]) ** 2
        r["eval_mp_candidate"] = _mp(r["ref_candidate"])
        r["eval_mp_control"] = _mp(r["ref_control"])
    bias_c = float(statistics.fmean(r["abs_bias_candidate"] for r in rows))
    bias_u = float(statistics.fmean(r["abs_bias_control"] for r in rows))
    mse_c = float(statistics.fmean(r["sq_err_candidate"] for r in rows))
    mse_u = float(statistics.fmean(r["sq_err_control"] for r in rows))
    reduction = float((bias_u - bias_c) / bias_u) if bias_u > 0 else 0.0
    transfer_f = float(mse_u / mse_c) if mse_c > 0 else 0.0
    ess_frac = float(weights.get("training", {}).get("selective_ess_fraction", 0.0))
    if not ess_frac:
        freeze = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
        ess_frac = float(freeze["training"]["selective_ess_fraction"])
    primary = {
        "bias_reduction_ge_20pct": bool(reduction >= 0.20),
        "ess_fraction_ge_40pct": bool(ess_frac >= 0.40),
        "transfer_f_gt_1": bool(transfer_f > 1.0),
    }
    result = {
        "schema": "mitsake-value108-results/v1", "experiment": "VALUE-108",
        "primary_gates": primary,
        "holdout_roots": len(rows),
        "abs_bias_candidate": bias_c, "abs_bias_control": bias_u,
        "abs_bias_reduction": reduction,
        "mse_candidate": mse_c, "mse_control": mse_u,
        "transfer_f": transfer_f,
        "selective_ess_fraction": ess_frac,
        "policy_evaluated": False,
    }
    if not all(primary.values()):
        result["status"] = "failed_prediction"
        result["policy_reason"] = "primary bias/ESS/transfer gates failed; policy stage not run"
        result["elapsed_seconds"] = round(time.perf_counter() - t0, 2)
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    nat = {}
    with ProcessPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(_native_root, r) for r in roots]
        for f in as_completed(futs):
            d = f.result()
            nat[d["root_index"]] = int(d["native_index"])
    for r in rows:
        ni = nat[r["root_index"]]
        ev = r["evaluation"]
        r["native_index"] = ni
        r["ref_native"] = float(ev[ni])
        r["spread_candidate_minus_native"] = r["ref_candidate"] - r["ref_native"]
        r["spread_candidate_minus_control"] = r["ref_candidate"] - r["ref_control"]
        r["eval_mp_native"] = _mp(r["ref_native"])
        r["switched_vs_native"] = r["candidate_index"] != ni
    delta = [float(r["abs_bias_candidate"] - r["abs_bias_control"]) for r in rows]
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cc = [float(r["spread_candidate_minus_control"]) for r in rows]
    bias_ci = _boot_ci(delta, BOOT_SEED)
    spread_ci = _boot_ci(cn, BOOT_SEED)
    spread_cc_ci = _boot_ci(cc, BOOT_SEED)
    mean_c = float(statistics.fmean(r["ref_candidate"] for r in rows))
    mean_u = float(statistics.fmean(r["ref_control"] for r in rows))
    mean_n = float(statistics.fmean(r["ref_native"] for r in rows))
    gates = dict(primary)
    gates.update({
        "bias_candidate_lower_than_control": bool(statistics.fmean(delta) < 0.0),
        "bias_delta_ci_upper_lt_0": bool(bias_ci[1] < 0.0),
        "spread_gt_native": bool(mean_c > mean_n),
        "spread_gt_control": bool(mean_c > mean_u),
        "paired_spread_ci_lower_gt_0": bool(spread_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    })
    result.update({
        "status": "passed" if all(gates.values()) else "failed_policy",
        "policy_evaluated": True, "gates": gates,
        "abs_bias_delta_candidate_minus_control": float(statistics.fmean(delta)),
        "abs_bias_delta_ci95": bias_ci,
        "eval_spread_candidate": mean_c, "eval_spread_control": mean_u,
        "eval_spread_native": mean_n,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": spread_ci,
        "spread_candidate_minus_control": float(statistics.fmean(cc)),
        "spread_candidate_minus_control_ci95": spread_cc_ci,
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_candidate_vs_control": int(sum(r["candidate_index"] != r["control_index"] for r in rows)),
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    })
    HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("train", "holdout"), required=True)
    a = ap.parse_args()
    if a.stage == "train":
        train()
    else:
        holdout()


if __name__ == "__main__":
    main()
