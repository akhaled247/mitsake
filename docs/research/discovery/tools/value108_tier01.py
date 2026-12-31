"""VALUE-108 Tier 0/1 bounded screening: selective-retention IPW correction."""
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
HOLDOUT_PATH = DISCOVERY / "VALUE108_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = DISCOVERY / "VALUE108_SELECTIVE_WEIGHTS_2026-12-28.json"

SELECTIVE_START = 1861000001
SELECTIVE_END = 1861000600
UNIFORM_START = 1861100001
UNIFORM_END = 1861100600
TRAIN_ROWS = 240
ROOT_START = 1860000001
ROOT_MAX = 1860000300
ROOTS = 120
EVAL_START = 1860100001
EVAL_WORLDS = 16
AGENT_START = 1860200001
BOOT_SEED = 1860300001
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


def _policy_root(args):
    idx, seed, plies, fold_list, w_res_list, w_uni_list = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": int(idx), "invalid": True}
    view, support, eligible = made
    actor = int(view.player)
    fold_ws = [np.asarray(w, dtype=np.float64) for w in fold_list]
    w_res = np.asarray(w_res_list, dtype=np.float64)
    w_uni = np.asarray(w_uni_list, dtype=np.float64)
    t_sel = time.perf_counter()
    feats = [np.asarray(move_features(view, support[k]), dtype=np.float64) for k in range(len(support))]
    cand_vals = []
    ctrl_vals = []
    for feat in feats:
        xa = np.concatenate(([1.0], feat))
        qmean = float(np.mean([w @ xa for w in fold_ws]))
        cand_vals.append(qmean + float(w_res @ xa))
        ctrl_vals.append(float(w_uni @ xa))
    ci_ = max(eligible, key=lambda k: (cand_vals[k], -k))
    bi_ = max(eligible, key=lambda k: (ctrl_vals[k], -k))
    select_ms_val = (time.perf_counter() - t_sel) * 1000.0
    native = _champion(AGENT_START + idx).choose(view)
    ni_ = next((k for k, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni_ is None:
        raise RuntimeError("native outside support")
    seeds = [EVAL_START + idx * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    mean_spread = []
    mean_mp = []
    for mv in support:
        ss = []
        mps = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(mv)
            sc = finish_terminal_world(g); sp = float(sc[actor] - sc[1 - actor]); ss.append(sp); mps.append(_mp(sp))
        mean_spread.append(float(statistics.fmean(ss)))
        mean_mp.append(float(statistics.fmean(mps)))
    best_mp = max(mean_mp)
    return {
        "root_index": int(idx), "root_seed": int(seed), "invalid": False,
        "eval_mp_candidate": mean_mp[ci_], "eval_mp_control": mean_mp[bi_], "eval_mp_native": mean_mp[ni_],
        "eval_spread_candidate": mean_spread[ci_], "eval_spread_control": mean_spread[bi_], "eval_spread_native": mean_spread[ni_],
        "abs_bias_candidate": float(abs(cand_vals[ci_] - mean_spread[ci_])),
        "abs_bias_control": float(abs(ctrl_vals[bi_] - mean_spread[bi_])),
        "sq_err_candidate": float((cand_vals[ci_] - mean_spread[ci_]) ** 2),
        "sq_err_control": float((ctrl_vals[bi_] - mean_spread[bi_]) ** 2),
        "regret_candidate": float(best_mp - mean_mp[ci_]), "regret_control": float(best_mp - mean_mp[bi_]),
        "switched_vs_native": ci_ != ni_, "switched_vs_control": ci_ != bi_,
        "select_ms": float(select_ms_val),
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


def main():
    lex = _lexicon()
    if not FREEZE_PATH.exists() or not WEIGHTS_PATH.exists():
        raise FileNotFoundError("VALUE108 freeze/weights missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    freeze = json.loads(FREEZE_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), weights["fold_q_weights"], weights["residual_weights"], weights["uniform_q_weights"]))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient VALUE108 roots {len(roots)}")
    rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_policy_root, r) for r in roots]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in rows) or len(rows) != ROOTS:
        raise RuntimeError("invalid VALUE108 policy root")
    cn = [float(r["eval_spread_candidate"]) - float(r["eval_spread_native"]) for r in rows]
    cc = [float(r["eval_spread_candidate"]) - float(r["eval_spread_control"]) for r in rows]
    mpd = [float(r["eval_mp_candidate"]) - float(r["eval_mp_native"]) for r in rows]
    regd = [float(r["regret_candidate"]) - float(r["regret_control"]) for r in rows]
    biasd = [float(r["abs_bias_candidate"]) - float(r["abs_bias_control"]) for r in rows]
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
    spread_n_ci = _boot_ci(cn, BOOT_SEED); spread_c_ci = _boot_ci(cc, BOOT_SEED); mp_ci = _boot_ci(mpd, BOOT_SEED)
    reg_mean = float(statistics.fmean(regd)); reg_ci = _boot_ci(regd, BOOT_SEED)
    reg_q25_delta = float(np.percentile([r["regret_candidate"] for r in rows], 25) - np.percentile([r["regret_control"] for r in rows], 25))
    bias_mean = float(statistics.fmean(biasd)); bias_ci = _boot_ci(biasd, BOOT_SEED)
    bias_q25_delta = float(np.percentile([r["abs_bias_candidate"] for r in rows], 25) - np.percentile([r["abs_bias_control"] for r in rows], 25))
    _mse_c = float(statistics.fmean(r["sq_err_candidate"] for r in rows)); _mse_u = float(statistics.fmean(r["sq_err_control"] for r in rows))
    calibration = {
        "roots": len(rows),
        "abs_bias_candidate": float(statistics.fmean(r["abs_bias_candidate"] for r in rows)),
        "abs_bias_control": float(statistics.fmean(r["abs_bias_control"] for r in rows)),
        "bias_delta_mean": bias_mean, "bias_delta_ci95": bias_ci, "bias_q25_delta": bias_q25_delta,
        "transfer_f": float(_mse_u / _mse_c) if _mse_c > 0 else 0.0,
        "selective_ess_fraction": float(freeze["training"]["selective_ess_fraction"]),
    }
    MEME_SPREAD = 2.0
    if (tier0_pass and bias_mean < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and reg_mean <= 0.0 and reg_q25_delta <= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or bias_ci[0] > 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0 or reg_ci[0] > 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-value108-tier01/v1", "experiment": "VALUE-108", "tier": "Tier 0 + Tier 1",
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
        "promote_rule": "Tier0 pass AND bias_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND regret_delta mean <= 0 AND lower_quartile_regret delta <= 0",
        "prune_rule": "Tier0 fail OR bias_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR regret_delta CI lower > 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
