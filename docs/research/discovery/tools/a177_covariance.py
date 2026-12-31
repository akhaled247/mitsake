"""A177 empirical swing kernel: phase-conditioned future scoring increments."""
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
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "A177_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A177_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A177_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a177_covariance_weights.json"

TRAIN_START = 1000000001
TRAIN_GAMES = 300
CALIB_START = 1000100001
CALIB_GAMES = 120
ROOT_START = 1000200001
ROOT_MAX = 1000200240
ROOTS = 60
SEL_START = 1000300001
SEL_WORLDS = 12
EVAL_START = 1000400001
EVAL_WORLDS = 16
AGENT_START = 1000500001
BOOT_SEED = 1000600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
SIGMA = 15.0
MIN_BAG = 8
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


@lru_cache(maxsize=1)
def _load_weights():
    return json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))


def _phase_model(payload, phase):
    models = payload["phase_models"]
    key = str(int(phase))
    if key not in models:
        key = min(models.keys(), key=lambda k: abs(int(k) - int(phase)))
    return models[key]


def _pred_win(margin: float, phase: int) -> float:
    payload = _load_weights()
    m = _phase_model(payload, phase)
    x = 1.702 * (float(margin) + float(m["mean_delta"])) / math.sqrt(max(25.0, float(m["var_delta"])))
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
                seq[a].append({
                    "margin": float(int(view.scores[a]) - int(view.scores[1 - a])),
                    "phase": _phase(int(view.bag_count)),
                    "own_score": float(int(view.scores[a])),
                    "rival_score": float(int(view.scores[1 - a])),
                })
            game.apply(static_equity_continuation(game))
            plies += 1
            if plies > 180:
                raise RuntimeError("A177 plies")
        final_scores = game.scores
        for a in (0, 1):
            fa, fo = final_scores[a], final_scores[1 - a]
            target = 1.0 if fa > fo else (0.5 if fa == fo else 0.0)
            for entry in seq[a]:
                own_future = float(fa) - entry["own_score"]
                rival_future = float(fo) - entry["rival_score"]
                rows.append({
                    "game_seed": int(seed), "margin": entry["margin"],
                    "phase": int(entry["phase"]),
                    "own_future": own_future, "rival_future": rival_future,
                    "future_delta": own_future - rival_future,
                    "target": target,
                })
    return rows


def train():
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A177 model")
    t0 = time.perf_counter()
    chunks = [(TRAIN_START + i, 50) for i in range(0, TRAIN_GAMES, 50)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            rows.extend(f.result())
    phase_models = {}
    for p in range(MAX_PHASE + 1):
        prs = [r for r in rows if int(r["phase"]) == p]
        if not prs:
            continue
        own = np.asarray([r["own_future"] for r in prs], dtype=np.float64)
        riv = np.asarray([r["rival_future"] for r in prs], dtype=np.float64)
        delta = own - riv
        mo, mr = float(own.mean()), float(riv.mean())
        vo, vr = float(np.var(own)), float(np.var(riv))
        cov = float(np.mean((own - mo) * (riv - mr)))
        phase_models[str(p)] = {
            "n": len(prs), "mean_own": mo, "mean_rival": mr,
            "var_own": vo, "var_rival": vr, "cov": cov,
            "mean_delta": float(delta.mean()),
            "var_delta": max(25.0, vo + vr - 2.0 * cov),
            "var_independent": max(25.0, vo + vr),
        }
    payload = {
        "schema": "mitsake-a177-weights/v1", "experiment": "A177",
        "phase_models": phase_models, "train_rows": len(rows),
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
    train_briers = []
    for r in rows:
        m = phase_models.get(str(int(r["phase"])))
        if m is None:
            continue
        x = 1.702 * (float(r["margin"]) + float(m["mean_delta"])) / math.sqrt(m["var_delta"])
        pwin = 1.0 / (1.0 + math.exp(-max(-60.0, min(60.0, x))))
        train_briers.append((pwin - r["target"]) ** 2)
    train_brier = float(statistics.fmean(train_briers)) if train_briers else 0.0
    freeze = {
        "schema": "mitsake-a118-model-freeze/v1", "experiment": "A177",
        "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a177_covariance_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "train_rows": len(rows), "train_brier": train_brier,
        "seed_bands": {
            "train_start": TRAIN_START, "train_games": TRAIN_GAMES,
            "calib_start": CALIB_START, "calib_games": CALIB_GAMES,
            "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
            "selection_start": SEL_START, "selection_worlds": SEL_WORLDS,
            "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
            "selection_worlds": SEL_WORLDS, "eval_worlds": EVAL_WORLDS,
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {
        "schema": "mitsake-a118-training-evidence/v1", "stage": "train",
        "experiment": "A177", "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
        "train_rows": len(rows), "train_brier": train_brier,
        "phase_rows": {k: int(v["n"]) for k, v in phase_models.items()},
        "phase_covariance": {k: {"cov": v["cov"], "var_delta": v["var_delta"], "var_independent": v["var_independent"]} for k, v in phase_models.items()},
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
            acc += _pred_win(margin, _phase(int(pv.bag_count)))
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
        raise FileNotFoundError("A177 freeze missing")
    payload = _load_weights()
    t0 = time.perf_counter()
    crows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
        for f in as_completed([pool.submit(_train_chunk, c) for c in chunks]):
            crows.extend(f.result())
    cand_nll, ctrl_nll = [], []
    var_c_list, var_i_list = [], []
    for r in crows:
        m = _phase_model(payload, int(r["phase"]))
        d = float(r["future_delta"])
        vc = max(25.0, float(m["var_delta"]))
        vi = max(25.0, float(m["var_independent"]))
        mu = float(m["mean_delta"])
        cand_nll.append(0.5 * (math.log(2.0 * math.pi * vc) + (d - mu) ** 2 / vc))
        ctrl_nll.append(0.5 * (math.log(2.0 * math.pi * vi) + (d - mu) ** 2 / vi))
        var_c_list.append(vc); var_i_list.append(vi)
    nll_c = float(statistics.fmean(cand_nll)) if crows else 0.0
    nll_b = float(statistics.fmean(ctrl_nll)) if crows else 0.0
    print(json.dumps({
        "stage": "calib", "cand_nll": nll_c, "ctrl_nll": nll_b,
        "rows": len(crows), "mean_var_candidate": float(statistics.fmean(var_c_list)) if crows else 0.0,
        "mean_var_independent": float(statistics.fmean(var_i_list)) if crows else 0.0,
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
        raise RuntimeError(f"insufficient A177 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    mpd = [float(r["eval_mp_candidate"]) - float(r["eval_mp_native"]) for r in results]
    gates = {
        "differential_variance_nll_lower_than_control": bool(nll_c < nll_b),
        "mp_gt_native": bool(statistics.fmean(r["eval_mp_candidate"] for r in results) > statistics.fmean(r["eval_mp_native"] for r in results)),
        "mp_delta_ci_lower_gt_0": bool(_boot_ci(mpd, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    result = {
        "schema": "mitsake-a177-results/v1", "experiment": "A177",
        "status": "passed" if all(gates.values()) else "failed", "gates": gates,
        "holdout_roots": len(results),
        "differential_nll_candidate": nll_c, "differential_nll_control": nll_b,
        "calib_mean_var_candidate": float(statistics.fmean(var_c_list)) if crows else 0.0,
        "calib_mean_var_independent": float(statistics.fmean(var_i_list)) if crows else 0.0,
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
