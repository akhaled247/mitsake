"""A178 empirical swing kernel: phase-conditioned future scoring increments."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import sys
import time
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
FREEZE_PATH = DISCOVERY / "A178_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A178_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A178_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a178_collapse_weights.json"

TRAIN_START = 1020000001
TRAIN_GAMES = 300
CALIB_START = 1020100001
CALIB_GAMES = 120
ROOT_START = 1020200001
ROOT_MAX = 1020201000
ROOTS = 60
SEL_START = 1020300001
SEL_WORLDS = 12
EVAL_START = 1020400001
EVAL_WORLDS = 16
AGENT_START = 1020500001
BOOT_SEED = 1020600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
SIGMA = 15.0
MIN_BAG = 8
LEAD_MARGIN = 10.0
SWING_THRESHOLD = 40.0
RISK_LAMBDA = 15.0
MAX_PHASE = 4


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


def _phase(bag_count: int) -> int:
    return min(MAX_PHASE, max(0, int(bag_count) // 10))


def _collapse_features(view):
    actor = int(view.player)
    margin = float(int(view.scores[actor]) - int(view.scores[1 - actor]))
    bag = max(0, int(view.bag_count))
    phase = min(4, bag // 10)
    open_prem = 0
    grid = view.board.grid
    for r in range(15):
        for c in range(15):
            if grid[r][c] is None and PREMIUMS[r][c] in ("DL", "TL", "DW", "TW"):
                open_prem += 1
    return np.asarray([
        margin / 50.0,
        (margin / 50.0) ** 2,
        phase / 4.0,
        float(view.board.tile_count()) / 100.0,
        open_prem / 40.0,
    ], dtype=np.float64)


@lru_cache(maxsize=1)
def _load_weights():
    return json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))


def _pred_risk_from_weights(payload, feats):
    w = np.asarray(payload["weights"], dtype=np.float64)
    return float(np.clip(float(np.asarray(feats, dtype=np.float64) @ w), 0.0, 1.0))


def _pred_risk(feats):
    return _pred_risk_from_weights(_load_weights(), feats)


def _train_chunk(task):
    seed_start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(seed_start, seed_start + count):
        game = Game.new(lex, seed=seed)
        snaps = []
        plies = 0
        while not game.over:
            view = game.public_view()
            a = int(view.player)
            if len(game.history) >= 2 and len(game.bag) >= MIN_BAG:
                feats = _collapse_features(view)
                margin = float(int(view.scores[a]) - int(view.scores[1 - a]))
                if margin > 0.0:
                    snaps.append({
                        "t": len(game.history), "actor": a, "margin": margin,
                        "features": feats,
                    })
            game.apply(static_equity_continuation(game))
            plies += 1
            if plies > 180:
                raise RuntimeError("A178 plies")
        final_scores = game.scores
        for sn in snaps:
            a = int(sn["actor"])
            hist = game.history
            t = int(sn["t"])
            if t >= len(hist):
                max_adverse = 0.0
            else:
                future_margins = [float(hist[k]["scores"][a] - hist[k]["scores"][1 - a]) for k in range(t, len(hist))]
                max_adverse = float(sn["margin"]) - min(future_margins)
            final_margin = float(final_scores[a] - final_scores[1 - a])
            collapse = 1.0 if (max_adverse >= SWING_THRESHOLD and final_margin <= 0.0) else 0.0
            rows.append({
                "game_seed": int(seed), "margin": float(sn["margin"]),
                "max_adverse": max_adverse, "final_margin": final_margin,
                "features": [float(x) for x in sn["features"]],
                "target": collapse,
            })
    return rows


def train():
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A178 model")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            rows.extend(f.result())
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    y = np.asarray([r["target"] for r in rows], dtype=np.float64)
    w = np.linalg.solve(X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1]), X.T @ y)
    payload = {
        "schema": "mitsake-a178-weights/v1", "experiment": "A178",
        "ridge_alpha": RIDGE_ALPHA, "weights": [float(v) for v in w],
        "train_rows": len(rows), "collapse_rate": float(y.mean()) if len(y) else 0.0,
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
    pred = np.clip(X @ w, 0.0, 1.0)
    train_brier = float(np.mean((pred - y) ** 2)) if len(y) else 0.0
    freeze = {
        "schema": "mitsake-a118-model-freeze/v1", "experiment": "A178",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a178_collapse_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "ridge_alpha": RIDGE_ALPHA, "train_rows": len(rows),
        "train_brier": train_brier, "collapse_rate": payload["collapse_rate"],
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
        "experiment": "A178", "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "train_rows": len(rows), "collapse_rate": payload["collapse_rate"],
        "train_brier": train_brier, "seed_bands": freeze["seed_bands"],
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
    actor = int(view.player)
    if float(int(view.scores[actor]) - int(view.scores[1 - actor])) < LEAD_MARGIN:
        return None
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
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    risk_vals = {i: 0.0 for i in eligible}
    for i in eligible:
        rsum = 0.0
        for ws in sel_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            if g.over:
                continue
            opp = g.public_view()
            reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if reply is None:
                reply = static_equity_continuation(g)
            g.apply(reply)
            if g.over:
                continue
            pv = g.public_view()
            actor_pv = int(pv.player)
            m_pv = float(int(pv.scores[actor_pv]) - int(pv.scores[1 - actor_pv]))
            if m_pv > 0.0:
                rsum += _pred_risk(_collapse_features(pv))
        risk_vals[i] = rsum / SEL_WORLDS
    vals = {i: eqs[i] - RISK_LAMBDA * risk_vals[i] for i in eligible}
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, ni})
    spreads, mps, losts = {}, {}, {}
    for i in uniq:
        ss = []
        for ws in eval_seeds:
            g2 = make_public_world(view, ws)
            g2.apply(support[i])
            sc = finish_terminal_world(g2)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([1.0 if s > 0 else (0.5 if s == 0 else 0.0) for s in ss]))
        losts[i] = float(statistics.fmean([1.0 if s <= 0.0 else 0.0 for s in ss]))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "lost_lead_candidate": losts[ci], "lost_lead_control": losts[bi], "lost_lead_native": losts[ni],
        "risk_candidate": risk_vals[ci], "risk_control": risk_vals[bi], "risk_native": risk_vals.get(ni, 0.0),
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "mp_candidate_minus_native": mps[ci] - mps[ni],
        "switched_vs_native": ci != ni,
        "select_ms": (time.perf_counter() - t0) * 1000.0,
    }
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
        raise FileNotFoundError("A178 freeze missing")
    payload = _load_weights()
    t0 = time.perf_counter()
    crows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            crows.extend(f.result())
    risk_preds = [_pred_risk_from_weights(payload, np.asarray(r["features"], dtype=np.float64)) for r in crows]
    risk_ys = [float(r["target"]) for r in crows]
    risk_brier = float(statistics.fmean([(p - y) ** 2 for p, y in zip(risk_preds, risk_ys)])) if crows else 1.0
    print(json.dumps({"stage": "calib", "risk_brier": risk_brier, "rows": len(crows), "collapse_rate": float(statistics.fmean(risk_ys)) if risk_ys else 0.0}), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient A178 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    mpd = [float(r["eval_mp_candidate"]) - float(r["eval_mp_native"]) for r in results]
    lost_c = [float(r["lost_lead_candidate"]) for r in results]
    lost_b = [float(r["lost_lead_control"]) for r in results]
    gates = {
        "lost_leads_candidate_lt_control": bool(statistics.fmean(lost_c) < statistics.fmean(lost_b)),
        "mp_gt_native": bool(statistics.fmean(r["eval_mp_candidate"] for r in results) > statistics.fmean(r["eval_mp_native"] for r in results)),
        "mp_delta_ci_lower_gt_0": bool(_boot_ci(mpd, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {
        "schema": "mitsake-a178-results/v1", "experiment": "A178",
        "status": "passed" if all(gates.values()) else "failed", "gates": gates,
        "holdout_roots": len(results),
        "risk_brier": risk_brier,
        "calib_rows": len(crows),
        "lost_lead_candidate": float(statistics.fmean(lost_c)),
        "lost_lead_control": float(statistics.fmean(lost_b)),
        "lost_lead_native": float(statistics.fmean(r["lost_lead_native"] for r in results)),
        "risk_candidate": float(statistics.fmean(r["risk_candidate"] for r in results)),
        "risk_control": float(statistics.fmean(r["risk_control"] for r in results)),
        "risk_native": float(statistics.fmean(r["risk_native"] for r in results)),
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
