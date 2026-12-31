"""A130 termination-risk calibration (and optional blocked policy)."""
from __future__ import annotations
import argparse, hashlib, json, statistics, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.klv2_reader import ensure_rust_klv2
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_max_play_score, native_rank_search_candidates
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation
from scrabble_engine.value_conversion_model import post_reply_features

D = ROOT / "docs" / "research" / "discovery"
FREEZE = D / "A130_MODEL_FREEZE_2026-12-28.json"
TRAIN_EV = D / "A130_TRAINING_EVIDENCE_2026-12-28.json"
RESULT = D / "A130_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS = ROOT / "mitsake" / "scrabble_engine" / "a130_term_weights.json"
TRAIN_START = 9510000001; TRAIN_GAMES = 300
CALIB_START = 9510100001; CALIB_GAMES = 120
BLOCK_START = 9510400001; BLOCK_END = 9510404000
BOOT = 9510600001; L2 = 10.0; MIN_BAG = 8

def _lex():
    l = get_cached_lexicon(str(default_lexicon_path())); _ensure_trie(l); ensure_rust_klv2(l.name); return l

def _collect_chunk(task):
    start, count = task; lex = _lex(); rows = []
    for seed in range(start, start + count):
        g = Game.new(lex, seed=seed); pending = []; plies = 0
        while not g.over:
            v = g.public_view()
            if len(g.history) >= 2 and len(g.bag) >= MIN_BAG:
                f, b = post_reply_features(v, g.history)
                pending.append({"ply": plies, "features": [float(x) for x in f], "base": [float(x) for x in b]})
            g.apply(static_equity_continuation(g)); plies += 1
            if plies > 180: raise RuntimeError("A130 plies")
        for r in pending:
            r["game_seed"] = int(seed)
            r["label"] = 1.0 if (plies - int(r["ply"])) <= 4 else 0.0
            rows.append(r)
    return rows

def _ridge(X, y):
    return np.linalg.solve(X.T @ X + L2 * np.eye(X.shape[1]), X.T @ y)

def train():
    if FREEZE.exists() or WEIGHTS.exists(): raise FileExistsError("A130 frozen exists")
    t0 = time.perf_counter(); rows = []
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_collect_chunk, c) for c in chunks]): rows.extend(f.result())
    X = np.asarray([r["features"] for r in rows]); Xb = np.asarray([r["base"] for r in rows]); y = np.asarray([r["label"] for r in rows])
    w = _ridge(X, y); wb = _ridge(Xb, y)
    p = np.clip(X @ w, 0, 1); pb = np.clip(Xb @ wb, 0, 1)
    payload = {"schema": "mitsake-a130-weights/v1", "experiment": "A130", "weights": w.tolist(), "base_weights": wb.tolist(), "l2": L2, "train_rows": len(rows), "train_brier": float(np.mean((p-y)**2))}
    WEIGHTS.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    freeze = {"schema": "mitsake-a130-freeze/v1", "experiment": "A130", "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True, "weights_file": "mitsake/scrabble_engine/a130_term_weights.json", "weights_sha256": hashlib.sha256(WEIGHTS.read_bytes()).hexdigest(), "l2": L2, "train_rows": len(rows), "seed_bands": {"train_start": TRAIN_START, "train_games": TRAIN_GAMES, "calib_start": CALIB_START, "calib_games": CALIB_GAMES, "block_start": BLOCK_START, "block_end": BLOCK_END, "bootstrap_seed": BOOT}}
    FREEZE.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {"schema": "mitsake-a130-training/v1", "stage": "train", "train_rows": len(rows), "train_brier": payload["train_brier"], "seed_bands": freeze["seed_bands"], "elapsed_seconds": round(time.perf_counter()-t0, 2)}
    TRAIN_EV.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8"); print(json.dumps(summary, indent=2), flush=True)

def holdout():
    if not FREEZE.exists(): raise FileNotFoundError("A130 freeze missing")
    wdata = json.loads(WEIGHTS.read_text(encoding="utf-8")); w = np.asarray(wdata["weights"]); wb = np.asarray(wdata["base_weights"])
    t0 = time.perf_counter(); rows = []
    chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_collect_chunk, c) for c in chunks]): rows.extend(f.result())
    X = np.asarray([r["features"] for r in rows]); Xb = np.asarray([r["base"] for r in rows]); y = np.asarray([r["label"] for r in rows])
    pc = np.clip(X @ w, 0, 1); pb = np.clip(Xb @ wb, 0, 1)
    groups = {}
    for i, r in enumerate(rows):
        g = int(r["game_seed"]); groups.setdefault(g, [[], []])
        groups[g][0].append(float((pc[i]-y[i])**2)); groups[g][1].append(float((pb[i]-y[i])**2))
    seeds = sorted(groups); cg = np.asarray([np.mean(groups[s][0]) for s in seeds]); bg = np.asarray([np.mean(groups[s][1]) for s in seeds]); delta = cg - bg
    rng = np.random.default_rng(BOOT); idx = rng.integers(0, len(seeds), size=(20000, len(seeds))); ci = np.percentile(delta[idx].mean(axis=1), [2.5, 97.5])
    pass1 = bool(ci[1] < 0)
    print(json.dumps({"stage": "calib", "cand_brier": float(cg.mean()), "base_brier": float(bg.mean()), "delta": float(delta.mean()), "ci": [float(ci[0]), float(ci[1])], "pass": pass1, "elapsed_s": round(time.perf_counter()-t0, 1)}), flush=True)
    if not pass1:
        RESULT.write_text(json.dumps({"schema": "mitsake-a130-results/v1", "experiment": "A130", "status": "failed_calibration", "gates": {"termination_brier_lower_ci_upper_lt_0": False}, "termination_brier_candidate": float(cg.mean()), "termination_brier_control": float(bg.mean()), "delta": float(delta.mean()), "ci95": [float(ci[0]), float(ci[1])], "calib_rows": len(rows)}, indent=2) + "\n", encoding="utf-8")
        return
    print("calibration passed; blocked policy follow-up needed", flush=True)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--stage", choices=("train", "holdout"), required=True); a = p.parse_args()
    train() if a.stage == "train" else holdout()
