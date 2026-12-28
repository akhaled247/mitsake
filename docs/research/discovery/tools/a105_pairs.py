"""A105 sparse rack-pair x supply-bin ridge model local screen."""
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
FREEZE_PATH = DISCOVERY / "A105_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A105_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A105_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a105_pairs_weights.json"

TRAIN_START = 9210000001
TRAIN_GAMES = 400
CALIB_START = 9210100001
CALIB_GAMES = 120
ROOT_START = 9210200001
ROOT_MAX = 9210200240
ROOTS = 80
SEL_START = 9210300001
SEL_WORLDS = 12
EVAL_START = 9210400001
EVAL_WORLDS = 16
AGENT_START = 9210500001
BOOT_SEED = 9210600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
MIN_BAG = 8
MIN_HISTORY = 2
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
PAIR_COUNT = 378
BIN_COUNT = 3
SPARSE_DIM = PAIR_COUNT * BIN_COUNT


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


def _sparse_features(view):
    tokens = _rack_tokens(view)
    ids = sorted(LETTERS.index(t) for t in tokens)
    total_unseen = int(view.bag_count) + int(view.opponent_rack_size)
    bin_id = 0 if total_unseen <= 20 else (1 if total_unseen <= 45 else 2)
    out = np.zeros(SPARSE_DIM, dtype=np.float64)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = (ids[i], ids[j]) if ids[i] <= ids[j] else (ids[j], ids[i])
            pair = _PAIR_INDEX[(a, b)]
            out[pair * BIN_COUNT + bin_id] += 1.0 / 7.0
    return out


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
            sparse = _sparse_features(view)
            a = int(view.player)
            rows.append(
                {
                    "game_seed": int(seed),
                    "ply": int(ply),
                    "actor": a,
                    "base_features": [float(v) for v in base],
                    "sparse_features": sparse.tolist(),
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
            raise RuntimeError("A105 training game exceeded plies")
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
        raise FileExistsError("refusing to overwrite A105 model")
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
        raise RuntimeError("insufficient A105 train games")
    Xb = np.asarray([r["base_features"] for r in states], dtype=np.float64)
    Xs = np.asarray([r["sparse_features"] for r in states], dtype=np.float64)
    Xc = np.concatenate((Xb, Xs), axis=1)
    y = np.asarray([r["terminal_spread"] for r in states], dtype=np.float64)
    wc = _fit_ridge_matrix(Xc, y)
    wb = _fit_ridge_matrix(Xb, y)
    payload = {
        "schema": "mitsake-a105-pairs-weights/v1",
        "experiment": "A105",
        "base_feature_names": list(BASE_FEATURE_NAMES),
        "pair_count": PAIR_COUNT,
        "bin_count": BIN_COUNT,
        "sparse_dim": SPARSE_DIM,
        "pair_index_hash": _feature_hash(),
        "candidate_weights": [float(v) for v in wc],
        "baseline_weights": [float(v) for v in wb],
        "ridge_alpha": RIDGE_ALPHA,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-a105-model-freeze/v1",
        "experiment": "A105",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a105_pairs_weights.json",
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
        "schema": "mitsake-a105-training-evidence/v1",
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
                pending.append(
                    {
                        "game_seed": int(seed),
                        "actor": a,
                        "base_features": [float(v) for v in base],
                        "sparse_features": _sparse_features(view).tolist(),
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
    groups = {}
    for r in rows:
        Xb = np.asarray(r["base_features"])
        Xs = np.asarray(r["sparse_features"])
        Xc = np.concatenate((Xb, Xs))
        pc = float(wc @ np.concatenate(([1.0], Xc)))
        pb = float(wb @ np.concatenate(([1.0], Xb)))
        y = float(r["terminal_spread"])
        groups.setdefault(int(r["game_seed"]), [[], []])
        groups[int(r["game_seed"])][0].append(abs(pc - y))
        groups[int(r["game_seed"])][1].append(abs(pb - y))
    seeds = sorted(groups)
    cand = np.asarray([np.mean(groups[s][0]) for s in seeds])
    base = np.asarray([np.mean(groups[s][1]) for s in seeds])
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(seeds), size=(20000, len(seeds)))
    draws = (cand - base)[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {
        "rows": len(rows),
        "games": len(seeds),
        "mae_candidate": float(cand.mean()),
        "mae_baseline": float(base.mean()),
        "mae_delta_candidate_minus_baseline": float((cand - base).mean()),
        "mae_delta_ci95": [float(lo), float(hi)],
        "mae_relative_reduction": float((base.mean() - cand.mean()) / base.mean()),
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


def _value_state(view, model, wc, wb, baseline=False):
    _c, base = post_reply_features(view, [])
    base = np.asarray(base)
    if baseline:
        return float(wb @ np.concatenate(([1.0], base)))
    sparse = _sparse_features(view)
    return float(wc @ np.concatenate(([1.0], base, sparse)))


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
            ac += _value_state(pv, None, wc, wb, baseline=False)
            ab += _value_state(pv, None, wc, wb, baseline=True)
        vc[i] = ac / SEL_WORLDS
        vb[i] = ab / SEL_WORLDS
    bc = max(eligible, key=lambda i: (vc[i], -i))
    bb = max(eligible, key=lambda i: (vb[i], -i))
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
    seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    out = []
    for move in support:
        spreads = []
        for ws in seeds:
            g = make_public_world(view, ws)
            g.apply(move)
            scores = finish_terminal_world(g)
            spreads.append(int(scores[actor]) - int(scores[1 - actor]))
        out.append(float(statistics.fmean(spreads)))
    return {"root_index": int(root_index), "invalid": False, "evaluation": out}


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
        raise FileNotFoundError("A105 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    rows = _calib_rows(lex, list(range(CALIB_START, CALIB_START + CALIB_GAMES)))
    mae = _mae_eval(weights, rows)
    pred_pass = mae["mae_delta_candidate_minus_baseline"] < 0.0 and mae["mae_delta_ci95"][1] < 0.0
    if not pred_pass:
        result = {
            "schema": "mitsake-a105-results/v1",
            "experiment": "A105",
            "status": "failed_prediction",
            "gates": {"prediction_mae_lower_ci_upper_lt_0": False},
            "prediction": mae,
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-a105-results/v1",
            "experiment": "A105",
            "status": "prediction_passed_insufficient_roots",
            "prediction": mae,
            "valid_roots": len(roots),
            "required_roots": ROOTS,
        }
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_selection_root, r) for r in roots]):
            selected.append(f.result())
    selected.sort(key=lambda r: r["root_index"])
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_eval_root, r) for r in roots]):
            evaluated.append(f.result())
    evaluated.sort(key=lambda r: r["root_index"])
    ev_by = {r["root_index"]: r["evaluation"] for r in evaluated}
    out = []
    for sel in selected:
        means = ev_by[sel["root_index"]]
        ci, bi, ni = sel["candidate_index"], sel["baseline_index"], sel["native_index"]
        out.append(
            {
                **sel,
                "eval_spread_candidate": means[ci],
                "eval_spread_baseline": means[bi],
                "eval_spread_native": means[ni],
                "spread_candidate_minus_native": means[ci] - means[ni],
                "spread_candidate_minus_baseline": means[ci] - means[bi],
                "switched_vs_native": ci != ni,
            }
        )
    cn = [float(r["spread_candidate_minus_native"]) for r in out]
    cb = [float(r["spread_candidate_minus_baseline"]) for r in out]
    gates = {
        "prediction_mae_lower_ci_upper_lt_0": True,
        "eval_spread_gt_native": bool(
            statistics.fmean(r["eval_spread_candidate"] for r in out)
            > statistics.fmean(r["eval_spread_native"] for r in out)
        ),
        "paired_spread_ci_lower_gt_0": bool(_boot_ci(cn, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(out) == ROOTS),
    }
    result = {
        "schema": "mitsake-a105-results/v1",
        "experiment": "A105",
        "status": "passed" if all(gates.values()) else "failed_policy",
        "gates": gates,
        "prediction": mae,
        "holdout_roots": len(out),
        "eval_spread_mean_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in out)),
        "eval_spread_mean_baseline": float(statistics.fmean(r["eval_spread_baseline"] for r in out)),
        "eval_spread_mean_native": float(statistics.fmean(r["eval_spread_native"] for r in out)),
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "spread_candidate_minus_baseline": float(statistics.fmean(cb)),
        "spread_candidate_minus_baseline_ci95": _boot_ci(cb, BOOT_SEED),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in out)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in out)),
        "select_ms_max": float(max(r["select_ms"] for r in out)),
        "rows": out,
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
