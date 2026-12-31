"""A172 state-dependent volatility: predict future swing scale from board and tiles."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.board import PREMIUMS  # noqa: E402
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "A172_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A172_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A172_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a172_volatility_weights.json"

TRAIN_START = 9950000001
TRAIN_GAMES = 300
CALIB_START = 9950100001
CALIB_GAMES = 120
ROOT_START = 9950200001
ROOT_MAX = 9950200240
ROOTS = 60
SEL_START = 9950300001
SEL_WORLDS = 12
EVAL_START = 9950400001
EVAL_WORLDS = 16
AGENT_START = 9950500001
BOOT_SEED = 9950600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
MIN_BAG = 8
Z80 = 1.2815515655446004
ABS_TO_SIGMA = 1.0 / 0.7978845608028654
HIGH_TILES = frozenset("QZJXK")
VOWELS = frozenset("AEIOU")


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
    return (
        m.kind,
        tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)),
        tuple(sorted(m.exchange)),
    )


def _state_features(view, history):
    actor = int(view.player)
    margin = float(int(view.scores[actor]) - int(view.scores[1 - actor]))
    bag = max(0, int(view.bag_count))
    unseen = max(1, bag + int(view.opponent_rack_size))
    sqrt_tiles = math.sqrt(float(unseen))
    base = np.asarray([margin / 50.0, sqrt_tiles / 10.0, (margin / 50.0) * (sqrt_tiles / 10.0)], dtype=np.float64)
    open_prem = open_tw = open_dw = 0
    grid = view.board.grid
    for r in range(15):
        for c in range(15):
            if grid[r][c] is not None:
                continue
            cell = PREMIUMS[r][c]
            if cell in ("DL", "TL", "DW", "TW"):
                open_prem += 1
            if cell == "TW":
                open_tw += 1
            elif cell == "DW":
                open_dw += 1
    tokens = ["?" if tile.is_blank else str(tile.letter).upper() for tile in view.rack]
    counts = Counter(tokens)
    distinct = float(len(counts))
    blanks = float(counts.get("?", 0))
    vowels = float(sum(1 for t in tokens if t in VOWELS))
    high = float(sum(1 for t in tokens if t in HIGH_TILES))
    board_tiles = float(view.board.tile_count())
    plies = float(len(history))
    ctrl = np.asarray([sqrt_tiles / 10.0, (sqrt_tiles / 10.0) ** 2, bag / 100.0], dtype=np.float64)
    cand = np.concatenate([
        base,
        np.asarray([
            open_prem / 40.0, open_tw / 4.0, open_dw / 10.0,
            board_tiles / 100.0, unseen / 20.0, distinct / 7.0,
            blanks, vowels / 7.0, high / 4.0, plies / 60.0,
        ], dtype=np.float64),
    ])
    return margin, base, ctrl, cand


@lru_cache(maxsize=1)
def _load_weights():
    return json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))


def _sigma_from_weights(payload, base, ctrl, cand):
    wm = np.asarray(payload["mean_weights"], dtype=np.float64)
    wvc = np.asarray(payload["var_candidate_weights"], dtype=np.float64)
    wvb = np.asarray(payload["var_control_weights"], dtype=np.float64)
    mean_delta = float(base @ wm)
    sig_c = max(5.0, float(cand @ wvc) * ABS_TO_SIGMA)
    sig_b = max(5.0, float(ctrl @ wvb) * ABS_TO_SIGMA)
    return mean_delta, sig_c, sig_b


def _win_prob(margin, mean_delta, sigma):
    x = 1.702 * (float(margin) + float(mean_delta)) / float(sigma)
    if x >= 0:
        return float(1.0 / (1.0 + math.exp(-min(x, 60.0))))
    e = math.exp(max(x, -60.0))
    return float(e / (1.0 + e))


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
            if len(game.history) >= 2 and len(game.bag) >= MIN_BAG:
                margin, base, ctrl, cand = _state_features(view, game.history)
                seq[a].append({
                    "margin": margin, "base": base, "ctrl": ctrl, "cand": cand,
                })
            game.apply(static_equity_continuation(game))
            plies += 1
            if plies > 180:
                raise RuntimeError("A172 plies")
        final_scores = game.scores
        for a in (0, 1):
            fa, fo = final_scores[a], final_scores[1 - a]
            final_margin = float(fa - fo)
            target = 1.0 if fa > fo else (0.5 if fa == fo else 0.0)
            for entry in seq[a]:
                rows.append({
                    "game_seed": int(seed), "margin": entry["margin"],
                    "future_delta": final_margin - entry["margin"],
                    "target": target, "base": entry["base"],
                    "ctrl": entry["ctrl"], "cand": entry["cand"],
                })
    return rows


def train():
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A172 model")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            rows.extend(f.result())
    B = np.asarray([r["base"] for r in rows], dtype=np.float64)
    C = np.asarray([r["ctrl"] for r in rows], dtype=np.float64)
    D = np.asarray([r["cand"] for r in rows], dtype=np.float64)
    delta = np.asarray([r["future_delta"] for r in rows], dtype=np.float64)
    absd = np.abs(delta)

    def _ridge(X, y):
        return np.linalg.solve(X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1]), X.T @ y)

    wm = _ridge(B, delta)
    wvc = _ridge(D, absd)
    wvb = _ridge(C, absd)
    payload = {
        "schema": "mitsake-a172-weights/v1", "experiment": "A172",
        "ridge_alpha": RIDGE_ALPHA, "abs_to_sigma": ABS_TO_SIGMA,
        "mean_weights": [float(v) for v in wm],
        "var_candidate_weights": [float(v) for v in wvc],
        "var_control_weights": [float(v) for v in wvb],
        "train_rows": len(rows),
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
    mean_pred = B @ wm
    sig_c = np.maximum(5.0, (D @ wvc) * ABS_TO_SIGMA)
    sig_b = np.maximum(5.0, (C @ wvb) * ABS_TO_SIGMA)
    cov_c = float(np.mean(np.abs(delta - mean_pred) <= Z80 * sig_c))
    cov_b = float(np.mean(np.abs(delta - mean_pred) <= Z80 * sig_b))
    freeze = {
        "schema": "mitsake-a118-model-freeze/v1", "experiment": "A172",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a172_volatility_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "ridge_alpha": RIDGE_ALPHA, "train_rows": len(rows),
        "train_coverage_candidate_80": cov_c,
        "train_coverage_control_80": cov_b,
        "seed_bands": {
            "train_start": TRAIN_START, "train_games": TRAIN_GAMES,
            "calib_start": CALIB_START, "calib_games": CALIB_GAMES,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "selection_start": SEL_START, "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-a118-training-evidence/v1", "stage": "train",
        "experiment": "A172", "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "train_rows": len(rows), "train_coverage_candidate_80": cov_c,
        "train_coverage_control_80": cov_b,
        "mean_abs_future_delta": float(np.mean(absd)),
        "seed_bands": freeze["seed_bands"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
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
    root_index, seed, plies = args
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
    payload = _load_weights()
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
            margin = float(int(pv.scores[actor]) - int(pv.scores[1 - actor]))
            _, base, ctrl, cand = _state_features(pv, g.history)
            mean_delta, sig_c, _ = _sigma_from_weights(payload, base, ctrl, cand)
            acc += _win_prob(margin, mean_delta, sig_c)
        vals[i] = acc / SEL_WORLDS
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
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
            g2 = make_public_world(view, ws)
            g2.apply(support[i])
            sc = finish_terminal_world(g2)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([1.0 if s > 0 else (0.5 if s == 0 else 0.0) for s in ss]))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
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
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("A172 freeze missing")
    payload = _load_weights()
    t0 = time.perf_counter()
    crows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            crows.extend(f.result())
    cov_c = cov_b = 0.0
    width_c, width_b = [], []
    brier_c, brier_b = [], []
    for r in crows:
        mean_delta, sig_c, sig_b = _sigma_from_weights(payload, r["base"], r["ctrl"], r["cand"])
        d = float(r["future_delta"])
        cov_c += 1.0 if abs(d - mean_delta) <= Z80 * sig_c else 0.0
        cov_b += 1.0 if abs(d - mean_delta) <= Z80 * sig_b else 0.0
        width_c.append(2.0 * Z80 * sig_c)
        width_b.append(2.0 * Z80 * sig_b)
        p_c = _win_prob(r["margin"], mean_delta, sig_c)
        p_b = _win_prob(r["margin"], mean_delta, sig_b)
        brier_c.append((p_c - r["target"]) ** 2)
        brier_b.append((p_b - r["target"]) ** 2)
    n_cal = max(1, len(crows))
    cov_c /= n_cal
    cov_b /= n_cal
    cov_err_c = abs(cov_c - 0.80)
    cov_err_b = abs(cov_b - 0.80)
    print(json.dumps({
        "stage": "calib", "coverage_candidate_80": cov_c,
        "coverage_control_80": cov_b, "coverage_error_candidate": cov_err_c,
        "coverage_error_control": cov_err_b, "rows": len(crows),
    }), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient A172 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    mpd = [float(r["eval_mp_candidate"]) - float(r["eval_mp_native"]) for r in results]
    gates = {
        "coverage_error_lower_than_control": bool(cov_err_c < cov_err_b),
        "mp_gt_native": bool(statistics.fmean(r["eval_mp_candidate"] for r in results) > statistics.fmean(r["eval_mp_native"] for r in results)),
        "mp_delta_ci_lower_gt_0": bool(_boot_ci(mpd, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {
        "schema": "mitsake-a172-results/v1", "experiment": "A172",
        "status": "passed" if all(gates.values()) else "failed", "gates": gates,
        "holdout_roots": len(results),
        "coverage_candidate_80": cov_c, "coverage_control_80": cov_b,
        "coverage_error_candidate": cov_err_c, "coverage_error_control": cov_err_b,
        "mean_width_candidate": float(statistics.fmean(width_c)),
        "mean_width_control": float(statistics.fmean(width_b)),
        "brier_candidate": float(statistics.fmean(brier_c)),
        "brier_control": float(statistics.fmean(brier_b)),
        "calib_rows": len(crows),
        "mp_candidate_minus_native": float(statistics.fmean(mpd)),
        "mp_candidate_minus_native_ci95": _boot_ci(mpd, BOOT_SEED),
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
