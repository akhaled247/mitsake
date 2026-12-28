"""A186 time-to-rack-recovery pricing local screen."""
from __future__ import annotations

import argparse
import json
import hashlib
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from collections import Counter

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_max_play_score, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "A186_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A186_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A186_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a186_vowels_weights.json"
TRAIN_START = 1170000001
TRAIN_GAMES = 300
CALIB_START = 1170100001
CALIB_GAMES = 120
ROOT_START = 1170200001
ROOT_MAX = 1170200240
ROOTS = 60
SEL_START = 1170300001
SEL_WORLDS = 12
EVAL_START = 1170400001
EVAL_WORLDS = 16
AGENT_START = 1170500001
BOOT_SEED = 1170600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
RECOVERY_THRESHOLD = 25
RECOVERY_PENALTY = 3.0
MIN_BAG = 8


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


def _dup_count(tokens):
    return 1 if any(t in "QZJXK" for t in tokens) else 0


def _tile_features(rack):
    counts = Counter()
    for tile in rack:
        tok = "?" if bool(getattr(tile, "is_blank", False)) else str(tile.letter).upper()
        counts[tok] += 1
    feats = [1.0]
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ?":
        feats.append(float(counts.get(ch, 0)) / 7.0)
    return feats


CONSONANTS = "BCDFGHJKLMNPQRSTVWXYZ"


def _vowel_collapsed_features(rack):
    counts = Counter()
    for tile in rack:
        tok = "?" if bool(getattr(tile, "is_blank", False)) else str(tile.letter).upper()
        counts[tok] += 1
    feats = [1.0]
    for ch in CONSONANTS:
        feats.append(float(counts.get(ch, 0)) / 7.0)
    v = float(sum(counts.get(v, 0) for v in "AEIOU")) / 7.0
    c = float(sum(counts.get(ch, 0) for ch in CONSONANTS)) / 7.0
    s_count = float(counts.get("S", 0)) / 7.0
    blank_count = float(counts.get("?", 0))
    feats.extend([v, c, v * c, v * s_count, v * blank_count])
    return feats


def _train_chunk(task):
    seed_start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(seed_start, seed_start + count):
        game = Game.new(lex, seed=seed)
        seq = {0: [], 1: []}
        plies = 0
        while not game.over:
            view = game.public_view()
            a = int(view.player)
            max_score = int(native_max_play_score(view.board, view.rack, view.lexicon).max_score)
            feat = None
            base_feat = None
            if len(game.history) >= 2 and len(game.bag) >= MIN_BAG:
                feat = _vowel_collapsed_features(view.rack)
                base_feat = _tile_features(view.rack)
            chosen = static_equity_continuation(game)
            seq[a].append({"ply": plies, "actor": a, "max_score": max_score, "move_score": int(chosen.score), "features": feat, "base_features": base_feat})
            game.apply(chosen)
            plies += 1
            if plies > 180:
                raise RuntimeError("A186 plies")
        for a in (0, 1):
            for k in range(len(seq[a]) - 1):
                entry = seq[a][k]
                if entry["features"] is None:
                    continue
                target = float(int(seq[a][k + 1]["move_score"]))
                rows.append({"game_seed": int(seed), "features": entry["features"], "base_features": entry["base_features"], "recovery": target})
    return rows


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A186 model")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            rows.extend(f.result())
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["recovery"] for r in rows], dtype=np.float64)
    w = np.linalg.solve(X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1]), X.T @ y)
    Xb = np.asarray([r["base_features"] for r in rows], dtype=np.float64)
    wb = np.linalg.solve(Xb.T @ Xb + RIDGE_ALPHA * np.eye(Xb.shape[1]), Xb.T @ y)
    pred = X @ w
    payload = {"schema": "mitsake-a122-weights/v1", "experiment": "A186", "weights": [float(v) for v in w], "base_weights": [float(v) for v in wb], "ridge_alpha": RIDGE_ALPHA, "train_rows": len(rows), "train_mae": float(np.mean(np.abs(pred - y)))}
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {
        "schema": "mitsake-a118-model-freeze/v1", "experiment": "A186", "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a186_vowels_weights.json", "weights_sha256": _sha(WEIGHTS_PATH),
        "ridge_alpha": RIDGE_ALPHA, "train_rows": len(rows), "train_mae": payload["train_mae"],
        "seed_bands": {"train_start": TRAIN_START, "train_games": TRAIN_GAMES, "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS, "selection_start": SEL_START, "selection_worlds": SEL_WORLDS, "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS, "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED},
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {"schema": "mitsake-a118-training-evidence/v1", "stage": "train", "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"), "train_rows": len(rows), "train_mae": payload["train_mae"], "seed_bands": freeze["seed_bands"], "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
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
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in range(len(support))}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    vals = {i: 0.0 for i in eligible}
    for i in eligible:
        acc = 0.0
        for ws in sel_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            if g.over:
                acc += -10.0
                continue
            opp = g.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(g)
            g.apply(reply)
            if g.over:
                acc += -10.0
                continue
            pv = g.public_view()
            feat = _vowel_collapsed_features(pv.rack)
            pred = float(np.asarray(w) @ np.asarray(feat, dtype=np.float64))
            acc += eqs[i] + pred
        vals[i] = acc / SEL_WORLDS
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, ni})
    spreads, mps, lowcounts = {}, {}, {}
    for i in uniq:
        ss, ls = [], []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            # record next two actor static plays scores
            low = 0
            for _ in range(4):
                if g.over:
                    break
                if int(g.turn) == actor:
                    mv = static_equity_continuation(g)
                    low += int(mv.score)
                    g.apply(mv)
                else:
                    g.apply(static_equity_continuation(g))
            ls.append(low)
            g2 = make_public_world(view, ws)
            g2.apply(support[i])
            sc = finish_terminal_world(g2)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([1.0 if s > 0 else (0.5 if s == 0 else 0.0) for s in ss]))
        lowcounts[i] = float(statistics.fmean(ls))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "next2points_candidate": lowcounts[ci], "next2points_control": lowcounts[bi], "next2points_native": lowcounts[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "next2points_delta_candidate_minus_control": lowcounts[ci] - lowcounts[bi],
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
        raise FileNotFoundError("A186 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    w = np.asarray(weights["weights"], dtype=np.float64)
    wb = np.asarray(weights["base_weights"], dtype=np.float64)
    t0 = time.perf_counter()
    crows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            crows.extend(f.result())
    Xc = np.asarray([r["features"] for r in crows], dtype=np.float64)
    Xcb = np.asarray([r["base_features"] for r in crows], dtype=np.float64)
    yc = np.asarray([r["recovery"] for r in crows], dtype=np.float64)
    pred_c = Xc @ w
    pred_b = Xcb @ wb
    cand_mae = float(np.mean(np.abs(pred_c - yc)))
    base_mae = float(np.mean(np.abs(pred_b - yc)))

    def _ranking_error(pred, actual):
        rng = np.random.default_rng(1170000001)
        n = len(pred)
        if n < 2:
            return 0.0
        i = rng.integers(0, n, size=8192)
        j = rng.integers(0, n, size=8192)
        mask = i != j
        i, j = i[mask], j[mask]
        da = actual[i] - actual[j]
        mask = da != 0
        if not np.any(mask):
            return 0.0
        dp = pred[i][mask] - pred[j][mask]
        da = da[mask]
        return float(np.mean(dp * da < 0.0))

    cand_rank_err = _ranking_error(pred_c, yc)
    base_rank_err = _ranking_error(pred_b, yc)
    print(json.dumps({"stage": "calib", "cand_mae": cand_mae, "base_mae": base_mae, "cand_rank_error": cand_rank_err, "base_rank_error": base_rank_err, "rows": len(crows)}), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), w))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient A186 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    gates = {
        "ranking_error_lower_than_control": bool(cand_rank_err < base_rank_err),
        "spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_native"] for r in results)),
        "paired_spread_ci_lower_gt_0": bool(_boot_ci(cn, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {
        "schema": "mitsake-a186-results/v1", "experiment": "A186", "status": "passed" if all(gates.values()) else "failed", "gates": gates, "holdout_roots": len(results),
        "ranking_error_candidate": cand_rank_err, "ranking_error_control": base_rank_err,
        "tile_value_mae_candidate": cand_mae, "tile_value_mae_control": base_mae, "calib_rows": len(crows),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in results)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in results)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_candidate_minus_native": float(statistics.fmean(cn)), "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "spread_candidate_minus_control": float(statistics.fmean(cc)), "spread_candidate_minus_control_ci95": _boot_ci(cc, BOOT_SEED),
        "next2points_candidate": float(statistics.fmean(r["next2points_candidate"] for r in results)),
        "next2points_control": float(statistics.fmean(r["next2points_control"] for r in results)),
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in results)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in results)),
        "select_ms_max": float(max(r["select_ms"] for r in results)),
        "rows": results, "elapsed_seconds": round(time.perf_counter() - t0, 2),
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
