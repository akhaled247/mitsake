"""VALUE-105 Tier 0/1 bounded screening: sparse rack-pair x supply-bin ridge model."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import random
import statistics
import sys
import time
from collections import Counter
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
    post_reply_features,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "VALUE105_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "VALUE105_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "VALUE105_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = DISCOVERY / "VALUE105_COMPLEMENT_WEIGHTS_2026-12-28.json"

TRAIN_START = 1846000001
TRAIN_GAMES = 300
CALIB_START = 1845100001
CALIB_GAMES = 120
ROOT_START = 1845000001
ROOT_MAX = 1845000300
ROOTS = 120
SEL_START = 1845200001
SEL_WORLDS = 12
EVAL_START = 1845300001
EVAL_WORLDS = 16
AGENT_START = 1845400001
BOOT_SEED = 1845500001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
MIN_BAG = 8
MIN_HISTORY = 2
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
PAIR_COUNT = 378
BIN_COUNT = 3
SUPPLY_DIM = 3
INTERACTION_DIM = PAIR_COUNT


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _sha(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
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


def _move_key(m):
    return (
        m.kind,
        tuple(
            sorted(
                (int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank))
                for p in m.placements
            )
        ),
        tuple(sorted(m.exchange)),
    )


def _mp(spread):
    return 1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)


_PAIR_INDEX = {}
_idx = 0
for _a in range(27):
    for _b in range(_a, 27):
        _PAIR_INDEX[(_a, _b)] = _idx
        _idx += 1


def _rack_tokens(view):
    return ["?" if t.is_blank else str(t.letter).upper() for t in view.rack]


def _raw_features(view):
    tokens = _rack_tokens(view)
    ids = sorted(LETTERS.index(t) for t in tokens)
    total_unseen = int(view.bag_count) + int(view.opponent_rack_size)
    bin_id = 0 if total_unseen <= 20 else (1 if total_unseen <= 45 else 2)
    pair_m = np.zeros(PAIR_COUNT, dtype=np.float64)
    inter = np.zeros(INTERACTION_DIM, dtype=np.float64)
    supply = np.zeros(SUPPLY_DIM, dtype=np.float64)
    supply[bin_id] = 1.0
    centered = float(bin_id - 1.0)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = (ids[i], ids[j]) if ids[i] <= ids[j] else (ids[j], ids[i])
            pair = _PAIR_INDEX[(a, b)]
            pair_m[pair] += 1.0 / 7.0
            inter[pair] += (1.0 / 7.0) * centered
    return pair_m, supply, inter, (1 if total_unseen > 20 else 0)


def _feature_hash():
    return hashlib.sha256(
        json.dumps([list(k) for k in sorted(_PAIR_INDEX.items())]).encode()
    ).hexdigest()[:16]


def _train_game(lex, seed):
    game = Game.new(lex, seed=seed)
    rng = random.Random(seed ^ 0x41313035)
    rows = []
    decisions = []
    ply = 0
    while not game.over:
        if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
            view = game.public_view()
            _cand, base = post_reply_features(view, game.history)
            pair_m, supply, inter, stratum = _raw_features(view)
            a = int(view.player)
            rows.append(
                {
                    "game_seed": int(seed),
                    "ply": int(ply),
                    "actor": a,
                    "base_features": [float(v) for v in base],
                    "pair_marginal": pair_m.tolist(),
                    "supply": supply.tolist(),
                    "interaction": inter.tolist(),
                    "stratum": int(stratum),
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
                        "ply": ply,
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
            raise RuntimeError("VALUE105 training game exceeded plies")
    final = game.scores
    for row in rows:
        a = row["actor"]
        row["terminal_spread"] = int(final[a] - final[1 - a])
    return rows, decisions


def _fit_ridge_matrix(X, y):
    Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
    pen = np.eye(Xa.shape[1]) * RIDGE_ALPHA
    pen[0, 0] = 0.0
    return np.linalg.solve(Xa.T @ Xa + pen, Xa.T @ y)


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite VALUE105 model")
    t0 = time.perf_counter()
    states = []
    decisions = []
    used = []
    for seed in range(TRAIN_START, TRAIN_START + TRAIN_GAMES * 2):
        if len(used) >= TRAIN_GAMES:
            break
        rows, decs = _train_game(lex, seed)
        states.extend(rows)
        decisions.extend(decs)
        used.append(int(seed))
        if len(used) % 100 == 0:
            print(
                json.dumps(
                    {
                        "stage": "train",
                        "games": len(used),
                        "states": len(states),
                        "elapsed_s": round(time.perf_counter() - t0, 1),
                    }
                ),
                flush=True,
            )
    if len(used) != TRAIN_GAMES:
        raise RuntimeError("insufficient VALUE105 train games")
    Xb = np.asarray([r["base_features"] for r in states], dtype=np.float64)
    Xp = np.asarray([r["pair_marginal"] for r in states], dtype=np.float64)
    Xsup = np.asarray([r["supply"] for r in states], dtype=np.float64)
    Xint = np.asarray([r["interaction"] for r in states], dtype=np.float64)
    pair_freq = np.sum(Xp > 0.0, axis=0).astype(np.float64)
    shrink = 1.0 / (1.0 + np.sqrt(np.maximum(1.0, pair_freq)))
    Xs = np.concatenate((Xp, Xsup, Xint * shrink[None, :]), axis=1)
    Xsc = np.concatenate((Xp, Xsup), axis=1)
    Xc = np.concatenate((Xb, Xs), axis=1)
    Xctrl = np.concatenate((Xb, Xsc), axis=1)
    y = np.asarray([r["terminal_spread"] for r in states], dtype=np.float64)
    wc = _fit_ridge_matrix(Xc, y)
    wb = _fit_ridge_matrix(Xctrl, y)
    payload = {
        "schema": "mitsake-value105-complement-weights/v1",
        "experiment": "VALUE105",
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "pair_count": PAIR_COUNT,
        "bin_count": BIN_COUNT,
        "supply_dim": SUPPLY_DIM,
        "interaction_dim": INTERACTION_DIM,
        "pair_index_hash": _feature_hash(),
        "candidate_weights": [float(v) for v in wc],
        "baseline_weights": [float(v) for v in wb],
        "shrink": [float(v) for v in shrink],
        "ridge_alpha": RIDGE_ALPHA,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-value105-model-freeze/v1",
        "experiment": "VALUE105",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "weights_file": "docs/research/discovery/VALUE105_COMPLEMENT_WEIGHTS_2026-12-28.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "pair_index_hash": _feature_hash(),
        "ridge_alpha": RIDGE_ALPHA,
        "seed_bands": {
            "train_start": used[0],
            "train_last": used[-1],
            "train_games": len(used),
            "calib_start": CALIB_START,
            "calib_games": CALIB_GAMES,
            "root_start": ROOT_START,
            "root_max": ROOT_MAX,
            "roots": ROOTS,
            "selection_start": SEL_START,
            "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START,
            "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START,
            "bootstrap_seed": BOOT_SEED,
        },
        "training": {
            "states": len(states),
            "decisions_logged": len(decisions),
            "randomized_decisions": int(sum(d["randomized"] for d in decisions)),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-value105-training-evidence/v1",
        "stage": "train",
        "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "training": freeze["training"],
        "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _calib_rows(lex, seeds):
    rows = []
    for seed in seeds:
        game = Game.new(lex, seed=seed)
        pending = []
        while not game.over:
            if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                view = game.public_view()
                _c, base = post_reply_features(view, game.history)
                a = int(view.player)
                pair_m, supply, inter, stratum = _raw_features(view)
                pending.append(
                    {
                        "game_seed": int(seed),
                        "actor": a,
                        "base_features": [float(v) for v in base],
                        "pair_marginal": pair_m.tolist(),
                        "supply": supply.tolist(),
                        "interaction": inter.tolist(),
                        "stratum": int(stratum),
                    }
                )
            game.apply(static_equity_continuation(game))
        final = game.scores
        for row in pending:
            a = row["actor"]
            row["terminal_spread"] = int(final[a] - final[1 - a])
            rows.append(row)
    return rows


def _mae_eval(weights, rows):
    wc = np.asarray(weights["candidate_weights"])
    wb = np.asarray(weights["baseline_weights"])
    shrink = np.asarray(weights["shrink"], dtype=np.float64)
    groups = {}
    cell_c = {}
    cell_b = {}
    sse_c = 0.0
    sse_b = 0.0
    n = 0
    for r in rows:
        Xb = np.asarray(r["base_features"])
        Xp = np.asarray(r["pair_marginal"])
        Xsup = np.asarray(r["supply"])
        Xint = np.asarray(r["interaction"])
        Xs = np.concatenate((Xp, Xsup, Xint * shrink))
        Xsc = np.concatenate((Xp, Xsup))
        pc = float(wc @ np.concatenate(([1.0], Xb, Xs)))
        pb = float(wb @ np.concatenate(([1.0], Xb, Xsc)))
        y = float(r["terminal_spread"])
        ec = abs(pc - y)
        eb = abs(pb - y)
        groups.setdefault(int(r["game_seed"]), [[], []])
        groups[int(r["game_seed"])][0].append(ec)
        groups[int(r["game_seed"])][1].append(eb)
        sse_c += (pc - y) ** 2
        sse_b += (pb - y) ** 2
        n += 1
        stratum = int(r["stratum"])
        active = np.nonzero(Xp > 0.0)[0]
        for idx in active:
            key = (stratum, int(idx))
            cell_c.setdefault(key, []).append(ec)
            cell_b.setdefault(key, []).append(eb)
    seeds = sorted(groups)
    cand = np.asarray([np.mean(groups[s][0]) for s in seeds])
    base = np.asarray([np.mean(groups[s][1]) for s in seeds])
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(seeds), size=(20000, len(seeds)))
    draws = (cand - base)[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    within = {}
    for stratum in (0, 1):
        keys = [k for k, v in cell_c.items() if k[0] == stratum and len(v) >= 5 and len(cell_b[k]) >= 5]
        if keys:
            wc_err = float(statistics.fmean(statistics.fmean(cell_c[k]) for k in keys))
            wb_err = float(statistics.fmean(statistics.fmean(cell_b[k]) for k in keys))
            cells = len(keys)
        else:
            cells = 0
            srows = [r for r in rows if int(r["stratum"]) == stratum]
            ce, be = [], []
            for r in srows:
                Xb = np.asarray(r["base_features"])
                Xp = np.asarray(r["pair_marginal"])
                Xsup = np.asarray(r["supply"])
                Xint = np.asarray(r["interaction"])
                Xs = np.concatenate((Xp, Xsup, Xint * shrink))
                Xsc = np.concatenate((Xp, Xsup))
                y = float(r["terminal_spread"])
                ce.append(abs(float(wc @ np.concatenate(([1.0], Xb, Xs))) - y))
                be.append(abs(float(wb @ np.concatenate(([1.0], Xb, Xsc))) - y))
            wc_err = float(statistics.fmean(ce)) if ce else 0.0
            wb_err = float(statistics.fmean(be)) if be else 0.0
        within[str(stratum)] = {
            "candidate": wc_err, "control": wb_err,
            "reduction": float((wb_err - wc_err) / wb_err) if wb_err else 0.0,
            "cells": cells,
        }
    cand_dim = len(wc)
    ctrl_dim = len(wb)
    df_diff = max(1, cand_dim - ctrl_dim)
    df_den = max(1.0, float(n - cand_dim))
    f_transfer = float(((sse_b - sse_c) / df_diff) / (sse_c / df_den)) if sse_c > 0 else 0.0
    return {
        "rows": len(rows), "games": len(seeds),
        "mae_candidate": float(cand.mean()),
        "mae_baseline": float(base.mean()),
        "mae_delta_candidate_minus_baseline": float((cand - base).mean()),
        "mae_delta_ci95": [float(lo), float(hi)],
        "mae_relative_reduction": float((base.mean() - cand.mean()) / base.mean()),
        "within_pair_low": within["0"],
        "within_pair_high": within["1"],
        "transfer_f": f_transfer,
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
        for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity")
        if m.kind == "play"
    ]
    if len(support) < 2:
        return None
    if len([m for m in support if int(m.score) >= int(support[0].score)]) < 2:
        return None
    return view, support


def _value_state(view, model, wc, wb, shrink, baseline=False):
    _c, base = post_reply_features(view, [])
    base = np.asarray(base)
    pair_m, supply, inter, _st = _raw_features(view)
    Xsc = np.concatenate((pair_m, supply))
    if baseline:
        return float(wb @ np.concatenate(([1.0], base, Xsc)))
    Xs = np.concatenate((pair_m, supply, inter * shrink))
    return float(wc @ np.concatenate(([1.0], base, Xs)))


def _selection_root(args):
    root_index, root_seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, root_seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    wc = np.asarray(weights["candidate_weights"])
    wb = np.asarray(weights["baseline_weights"])
    shrink = np.asarray(weights["shrink"], dtype=np.float64)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    vc = {i: 0.0 for i in eligible}
    vb = {i: 0.0 for i in eligible}
    for i in eligible:
        move = support[i]
        ac = ab = 0.0
        for ws in sel_seeds:
            game = make_public_world(view, ws)
            game.apply(move)
            if game.over:
                sp = int(game.scores[actor]) - int(game.scores[1 - actor])
                ac += float(sp)
                ab += float(sp)
                continue
            opp = game.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(game)
            game.apply(reply)
            if game.over:
                sp = int(game.scores[actor]) - int(game.scores[1 - actor])
                ac += float(sp)
                ab += float(sp)
                continue
            pv = game.public_view()
            ac += _value_state(pv, None, wc, wb, shrink, baseline=False)
            ab += _value_state(pv, None, wc, wb, shrink, baseline=True)
        vc[i] = ac / SEL_WORLDS
        vb[i] = ab / SEL_WORLDS
    bc = max(eligible, key=lambda i: (vc[i], -i))
    bb = max(eligible, key=lambda i: (vb[i], -i))
    select_ms_val = (time.perf_counter() - t0) * 1000.0
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    return {
        "root_index": int(root_index),
        "root_seed": int(root_seed),
        "invalid": False,
        "candidate_index": int(bc),
        "baseline_index": int(bb),
        "native_index": int(ni),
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
        spreads = []
        mps = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            scores = finish_terminal_world(g)
            sp = int(scores[actor]) - int(scores[1 - actor])
            spreads.append(sp)
            mps.append(_mp(sp))
        out.append({"mean_spread": float(statistics.fmean(spreads)), "mean_mp": float(statistics.fmean(mps))})
    return {"root_index": int(root_index), "invalid": False, "evaluation": out}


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
        raise FileNotFoundError("VALUE105 freeze/weights missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    rows_cal = _calib_rows(lex, list(range(CALIB_START, CALIB_START + CALIB_GAMES)))
    mae = _mae_eval(weights, rows_cal)
    calibration = {
        "games": int(mae["games"]), "rows": int(mae["rows"]),
        "mae_candidate": float(mae["mae_candidate"]), "mae_control": float(mae["mae_baseline"]),
        "mae_delta_per_game_mean": float(mae["mae_delta_candidate_minus_baseline"]),
        "mae_delta_ci95": mae["mae_delta_ci95"],
        "mae_relative_reduction": float(mae["mae_relative_reduction"]),
        "within_pair_low": mae["within_pair_low"],
        "within_pair_high": mae["within_pair_high"],
        "transfer_f": float(mae["transfer_f"]),
    }
    print(json.dumps({"stage": "calib", "candidate_mae": calibration["mae_candidate"], "control_mae": calibration["mae_control"], "delta": calibration["mae_delta_per_game_mean"], "rows": calibration["rows"]}), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient VALUE105 roots {len(roots)}")
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_selection_root, r) for r in roots]):
            selected.append(f.result())
    selected.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in selected) or len(selected) != ROOTS:
        raise RuntimeError("invalid VALUE105 selection root")
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_eval_root, r) for r in roots]):
            evaluated.append(f.result())
    evaluated.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in evaluated) or len(evaluated) != ROOTS:
        raise RuntimeError("invalid VALUE105 eval root")
    ev_by = {r["root_index"]: r["evaluation"] for r in evaluated}
    rows = []
    for sel in selected:
        idx = sel["root_index"]
        ev = ev_by[idx]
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
    spread_n_ci = _boot_ci(cn, BOOT_SEED); spread_c_ci = _boot_ci(cc, BOOT_SEED); mp_ci = _boot_ci(mpd, BOOT_SEED)
    reg_mean = float(statistics.fmean(regd)); reg_ci = _boot_ci(regd, BOOT_SEED)
    reg_q25_delta = float(np.percentile([r["regret_candidate"] for r in rows], 25) - np.percentile([r["regret_control"] for r in rows], 25))
    mae_delta = float(calibration["mae_delta_per_game_mean"]); mae_ci = calibration["mae_delta_ci95"]
    MEME_SPREAD = 2.0
    if (tier0_pass and mae_delta < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and reg_mean <= 0.0 and reg_q25_delta <= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or mae_ci[0] > 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0 or reg_ci[0] > 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-value105-tier01/v1", "experiment": "VALUE-105", "tier": "Tier 0 + Tier 1",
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
        "promote_rule": "Tier0 pass AND mae_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND regret_delta mean <= 0 AND lower_quartile_regret delta <= 0",
        "prune_rule": "Tier0 fail OR mae_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR regret_delta CI lower > 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    HOLDOUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
