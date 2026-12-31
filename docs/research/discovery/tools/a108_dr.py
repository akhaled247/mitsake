"""A108 doubly robust leave-value diagnostic (default-off)."""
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
FREEZE_PATH = DISCOVERY / "A108_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A108_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A108_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a108_dr_weights.json"

TRAIN_SEED_START = 9240000001
TRAIN_SEED_LAST = 9240001500
TRAIN_ROWS = 400
ROOT_START = 9240200001
ROOT_MAX = 9240200240
ROOTS = 80
EVAL_START = 9240400001
EVAL_WORLDS = 16
AGENT_START = 9240500001
BOOT_SEED = 9240600001
PRESELECT_SEED = 9240009001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0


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
    seed_start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(seed_start, seed_start + count):
        actor_rng = random.Random(PRESELECT_SEED + seed)
        actor = actor_rng.randrange(2)
        own_turn = actor_rng.randint(2, 7)
        rng = random.Random(seed ^ 0xA108)
        game = Game.new(lex, seed=seed)
        own_count = 0
        plies = 0
        while not game.over:
            if game.turn == actor:
                own_count += 1
                if own_count == own_turn:
                    view = game.public_view()
                    if int(view.bag_count) >= 20:
                        support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                        if support:
                            floor = int(support[0].score)
                            guarded = [m for m in support if int(m.score) >= floor]
                            if len(guarded) >= 2:
                                idx = rng.randrange(len(guarded))
                                move = guarded[idx]
                                propensity = 1.0 / len(guarded)
                                feat = [float(v) for v in move_features(view, move)]
                                game.apply(move)
                                sc = finish_terminal_world(game)
                                rows.append({
                                    "game_seed": int(seed), "actor": int(actor),
                                    "own_turn": int(own_turn),
                                    "features": feat, "propensity": propensity,
                                    "outcome": float(int(sc[actor]) - int(sc[1 - actor])),
                                    "guarded_count": len(guarded),
                                })
                    break
            game.apply(static_equity_continuation(game))
            plies += 1
            if plies > 200 or game.over:
                break
    return rows


def _fit_dr(rows):
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["outcome"] for r in rows], dtype=np.float64)
    Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
    pen = np.eye(Xa.shape[1]) * RIDGE_ALPHA
    pen[0, 0] = 0.0
    w_q = np.linalg.solve(Xa.T @ Xa + pen, Xa.T @ y)
    resid = y - Xa @ w_q
    weights = np.asarray([1.0 / r["propensity"] for r in rows], dtype=np.float64)
    W = weights[:, None]
    pen_r = np.eye(Xa.shape[1]) * RIDGE_ALPHA
    pen_r[0, 0] = 0.0
    w_r = np.linalg.solve(Xa.T @ (W * Xa) + pen_r, Xa.T @ (weights * resid))
    w_dr = w_q + w_r
    return w_q, w_r, w_dr


def _q_value(w, feat):
    return float(np.asarray(w) @ np.concatenate(([1.0], np.asarray(feat))))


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


def _holdout_root(args):
    root_index, seed, plies, wq, wdr = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    feats = {i: np.asarray(move_features(view, support[i]), dtype=np.float64) for i in range(len(support))}
    q_vals = {i: _q_value(wq, feats[i]) for i in range(len(support))}
    dr_vals = {i: _q_value(wdr, feats[i]) for i in range(len(support))}
    ci = max(eligible, key=lambda i: (dr_vals[i], -i))
    bi = max(eligible, key=lambda i: (q_vals[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, ni})
    spreads = {}
    mps = {}
    for i in uniq:
        vals = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            sc = finish_terminal_world(g)
            vals.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(vals))
        mps[i] = float(statistics.fmean([_mp(v) for v in vals]))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "dr_pred": float(dr_vals[ci]), "q_pred": float(q_vals[ci]),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi],
        "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "abs_bias_candidate": abs(dr_vals[ci] - spreads[ci]),
        "abs_bias_control": abs(q_vals[ci] - spreads[ci]),
        "abs_bias_q_selected": abs(q_vals[bi] - spreads[bi]),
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


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A108 model")
    t0 = time.perf_counter()
    chunks = [
        (start, min(50, TRAIN_SEED_LAST + 1 - start))
        for start in range(TRAIN_SEED_START, TRAIN_SEED_LAST + 1, 50)
    ]
    rows = []
    with ProcessPoolExecutor(max_workers=12) as pool:
        futs = [pool.submit(_train_chunk, c) for c in chunks]
        for f in as_completed(futs):
            rows.extend(f.result())
    rows.sort(key=lambda r: r["game_seed"])
    rows = rows[:TRAIN_ROWS]
    if len(rows) < 100:
        raise RuntimeError(f"insufficient A108 randomized rows {len(rows)}")
    wq, wr, wdr = _fit_dr(rows)
    payload = {
        "schema": "mitsake-a108-dr-weights/v1", "experiment": "A108",
        "q_weights": [float(v) for v in wq],
        "residual_weights": [float(v) for v in wr],
        "dr_weights": [float(v) for v in wdr],
        "ridge_alpha": RIDGE_ALPHA,
        "features": 12,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-a108-model-freeze/v1", "experiment": "A108",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a108_dr_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "ridge_alpha": RIDGE_ALPHA,
        "seed_bands": {
            "train_seed_start": TRAIN_SEED_START, "train_seed_last": TRAIN_SEED_LAST,
            "train_rows": len(rows), "preselect_seed": PRESELECT_SEED,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
        "training": {
            "rows": len(rows),
            "propensity_values": sorted({round(float(r["propensity"]), 6) for r in rows}),
            "mean_propensity": float(statistics.fmean(r["propensity"] for r in rows)),
            "outcome_mean": float(statistics.fmean(r["outcome"] for r in rows)),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-a108-training-evidence/v1", "stage": "train",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"], "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("A108 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    wq = np.asarray(weights["q_weights"], dtype=np.float64)
    wdr = np.asarray(weights["dr_weights"], dtype=np.float64)
    t0 = time.perf_counter()
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), wq, wdr))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient A108 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(_holdout_root, r) for r in roots]
        for f in as_completed(futs):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    bias_delta = [float(r["abs_bias_candidate"]) - float(r["abs_bias_control"]) for r in results]
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    gates = {
        "bias_candidate_lower_than_control": bool(statistics.fmean(bias_delta) < 0.0),
        "bias_delta_ci_upper_lt_0": bool(_boot_ci(bias_delta, BOOT_SEED)[1] < 0.0),
        "spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_gt_control": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_control"] for r in results)),
        "paired_spread_ci_lower_gt_0": bool(_boot_ci(cn, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {
        "schema": "mitsake-a108-results/v1", "experiment": "A108",
        "status": "passed" if all(gates.values()) else "failed",
        "gates": gates, "holdout_roots": len(results),
        "abs_bias_candidate": float(statistics.fmean(r["abs_bias_candidate"] for r in results)),
        "abs_bias_control": float(statistics.fmean(r["abs_bias_control"] for r in results)),
        "abs_bias_delta_candidate_minus_control": float(statistics.fmean(bias_delta)),
        "abs_bias_delta_ci95": _boot_ci(bias_delta, BOOT_SEED),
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
