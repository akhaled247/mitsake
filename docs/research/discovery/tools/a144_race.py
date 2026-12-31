"""A144 last full-rack refill race local screen."""
from __future__ import annotations

import argparse
import json
import hashlib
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
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE = DISCOVERY / "A144_MODEL_FREEZE_2026-12-28.json"
TRAIN_EV = DISCOVERY / "A144_TRAINING_EVIDENCE_2026-12-28.json"
RESULTS = DISCOVERY / "A144_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS = ROOT / "mitsake" / "scrabble_engine" / "a144_race_weights.json"
TRAIN_START = 9660000001
TRAIN_GAMES = 300
CALIB_START = 9660100001
CALIB_GAMES = 120
ROOT_START = 9660200001
ROOT_MAX = 9660200240
ROOTS = 60
SEL_START = 9660300001
SEL_WORLDS = 12
EVAL_START = 9660400001
EVAL_WORLDS = 16
AGENT_START = 9660500001
BOOT_SEED = 9660600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex); ensure_rust_klv2(lex.name)
    return lex


def _sha(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def _champion(seed):
    return SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0, exact_endgame=True, exact_endgame_tile_threshold=6, candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy", reject_score_sacrifice_override=True, total_decision_deadline_ms=5000.0, search_decision_deadline_reserve_ms=250.0, search_cooperative_movegen_deadline=True)


def _move_key(m):
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))


def _collect_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        snapshots = []
        first_bingo = {0: -1, 1: -1}
        ply = 0
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            feat = None
            if len(game.history) >= 2 and len(game.bag) >= 8:
                f, _ = post_reply_features(view, game.history)
                feat = [float(v) for v in f]
            move = static_equity_continuation(game)
            played = len(move.placements) if move.kind == "play" else 0
            game.apply(move)
            if played == 7 and first_bingo[actor] < 0:
                first_bingo[actor] = ply
            if feat is not None:
                snapshots.append({"game_seed": int(seed), "actor": actor, "features": feat, "margin": int(view.scores[actor] - view.scores[1 - actor])})
            ply += 1
            if ply > 180:
                raise RuntimeError("A144 plies")
        b0, b1 = first_bingo[0], first_bingo[1]
        if b0 >= 0 and (b1 < 0 or b0 < b1):
            winner = 0
        elif b1 >= 0:
            winner = 1
        else:
            winner = -1
        for r in snapshots:
            if winner == -1:
                continue
            r["label"] = 1.0 if int(r["actor"]) == winner else 0.0
            rows.append(r)
    return rows


def _ridge(X, y):
    return np.linalg.solve(X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1]), X.T @ y)


def train():
    lex = _lexicon()
    if FREEZE.exists() or WEIGHTS.exists():
        raise FileExistsError("A144 frozen exists")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_collect_chunk, c) for c in chunks]):
            rows.extend(f.result())
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["label"] for r in rows], dtype=np.float64)
    w = _ridge(X, y)
    acc = float(np.mean((X @ w >= 0.5) == (y >= 0.5)))
    payload = {"schema": "mitsake-a121-weights/v1", "experiment": "A144", "weights": [float(v) for v in w], "ridge_alpha": RIDGE_ALPHA, "train_rows": len(rows), "train_accuracy": acc}
    WEIGHTS.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {"schema": "mitsake-a121-freeze/v1", "experiment": "A144", "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True, "weights_file": "mitsake/scrabble_engine/a144_race_weights.json", "weights_sha256": _sha(WEIGHTS), "ridge_alpha": RIDGE_ALPHA, "train_rows": len(rows), "train_accuracy": acc, "seed_bands": {"train_start": TRAIN_START, "train_games": TRAIN_GAMES, "calib_start": CALIB_START, "calib_games": CALIB_GAMES, "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS, "selection_start": SEL_START, "selection_worlds": SEL_WORLDS, "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS, "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED}}
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {"schema": "mitsake-a121-training/v1", "stage": "train", "freeze": str(FREEZE.relative_to(ROOT)).replace("\\", "/"), "train_rows": len(rows), "train_accuracy": acc, "seed_bands": freeze["seed_bands"], "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    TRAIN_EV.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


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
    if len(support) < 2 or len([m for m in support if int(m.score) >= int(support[0].score)]) < 2:
        return None
    return view, support


def _root_task(args):
    root_index, seed, plies, w = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    vals = {i: 0.0 for i in eligible}
    for i in eligible:
        acc = 0.0
        for ws in sel_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            if g.over:
                acc += -1.0
                continue
            opp = g.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(g)
            g.apply(reply)
            if g.over:
                acc += -1.0
                continue
            pv = g.public_view()
            feat, _ = post_reply_features(pv, g.history)
            acc += float(np.asarray(w) @ np.asarray(feat, dtype=np.float64))
        vals[i] = acc / SEL_WORLDS
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = eligible[0]
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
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
        mps[i] = float(statistics.fmean([1.0 if s > 0 else 0.5 if s == 0 else 0.0 for s in ss]))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "mp_candidate_minus_native": mps[ci] - mps[ni],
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
    if not FREEZE.exists():
        raise FileNotFoundError("A144 freeze missing")
    weights = json.loads(WEIGHTS.read_text(encoding="utf-8"))
    w = np.asarray(weights["weights"], dtype=np.float64)
    t0 = time.perf_counter()
    # calibration seat prediction accuracy
    chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
    crows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_collect_chunk, c) for c in chunks]):
            crows.extend(f.result())
    Xc = np.asarray([r["features"] for r in crows], dtype=np.float64)
    yc = np.asarray([r["label"] for r in crows], dtype=np.float64)
    pred = np.clip(Xc @ w, 0.01, 0.99)
    margins = np.asarray([r["margin"] for r in crows], dtype=np.float64)
    base_prob = np.clip(1.0 / (1.0 + np.exp(-margins / 50.0)), 0.01, 0.99)
    cand_ll = -(yc * np.log(pred) + (1 - yc) * np.log(1 - pred))
    base_ll = -(yc * np.log(base_prob) + (1 - yc) * np.log(1 - base_prob))
    groups = {}
    for i, r in enumerate(crows):
        groups.setdefault(int(r["game_seed"]), [[], []])
        groups[int(r["game_seed"])][0].append(float(cand_ll[i]))
        groups[int(r["game_seed"])][1].append(float(base_ll[i]))
    seeds = sorted(groups)
    cg = [float(np.mean(groups[s][0])) for s in seeds]
    bg = [float(np.mean(groups[s][1])) for s in seeds]
    acc_delta = [c - b for c, b in zip(cg, bg)]
    acc_ci = _boot_ci(acc_delta, BOOT_SEED)
    print(json.dumps({"stage": "logloss", "cand": float(np.mean(cg)), "base": float(np.mean(bg)), "delta": float(np.mean(acc_delta)), "ci": acc_ci, "elapsed_s": round(time.perf_counter() - t0, 1)}), flush=True)
    if acc_ci[1] >= 0:
        result = {"schema": "mitsake-a144-results/v1", "experiment": "A144", "status": "failed_prediction", "gates": {"first_bingo_logloss_lower_ci_upper_lt_0": False}, "first_bingo_logloss_candidate": float(np.mean(cg)), "first_bingo_logloss_control": float(np.mean(bg)), "first_bingo_logloss_delta": float(np.mean(acc_delta)), "first_bingo_logloss_delta_ci95": acc_ci, "calib_rows": len(crows)}
        RESULTS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), w))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError("insufficient A144 roots")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    mp_delta = [float(r["mp_candidate_minus_native"]) for r in results]
    sp_delta = [float(r["spread_candidate_minus_native"]) for r in results]
    gates = {
        "first_bingo_logloss_lower_ci_upper_lt_0": True,
        "mp_gt_native": bool(statistics.fmean(r["eval_mp_candidate"] for r in results) > statistics.fmean(r["eval_mp_native"] for r in results)),
        "mp_delta_ci_lower_gt_0": bool(_boot_ci(mp_delta, BOOT_SEED)[0] > 0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {"schema": "mitsake-a144-results/v1", "experiment": "A144", "status": "passed" if all(gates.values()) else "failed_policy", "gates": gates, "first_bingo_logloss_candidate": float(np.mean(cg)), "first_bingo_logloss_control": float(np.mean(bg)), "first_bingo_logloss_delta": float(np.mean(acc_delta)), "first_bingo_logloss_delta_ci95": acc_ci, "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)), "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)), "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)), "mp_candidate_minus_native": float(statistics.fmean(mp_delta)), "mp_candidate_minus_native_ci95": _boot_ci(mp_delta, BOOT_SEED), "spread_candidate_minus_native": float(statistics.fmean(sp_delta)), "spread_candidate_minus_native_ci95": _boot_ci(sp_delta, BOOT_SEED), "switches_vs_native": int(sum(r["switched_vs_native"] for r in results)), "rows": results, "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    RESULTS.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--stage", choices=("train", "holdout"), required=True)
    a = p.parse_args()
    if a.stage == "train":
        train()
    else:
        holdout()


if __name__ == "__main__":
    main()
