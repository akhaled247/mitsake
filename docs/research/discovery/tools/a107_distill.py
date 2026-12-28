"""A107 policy-disagreement distillation local screen."""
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
from scrabble_engine.evaluate import equity  # noqa: E402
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
FREEZE_PATH = DISCOVERY / "A107_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "A107_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "A107_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a107_distill_weights.json"

TRAIN_ROOT_START = 9230000001
TRAIN_ROOT_MAX = 9230000120
TRAIN_ROOTS = 60
TRAIN_WORLD_START = 9230100001
HOLDOUT_ROOT_START = 9230200001
HOLDOUT_ROOT_MAX = 9230200120
HOLDOUT_ROOTS = 60
HOLDOUT_WORLD_START = 9230300001
EVAL_WORLD_START = 9230400001
EVAL_WORLDS = 16
AGENT_START = 9230500001
BOOT_SEED = 9230600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
PAIRS_PER_ROOT = 4
WORLD_PAIRS = 2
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


def _reply_agent(seed):
    return SearchAgent(
        seed=seed, candidates=6, trials=1, rollout_depth=1,
        rollout_depth_ms_cap=2500.0, exact_endgame=False,
        candidate_pool="equity", reply_eval="max_score",
        rollout_utility="legacy", reject_score_sacrifice_override=True,
        total_decision_deadline_ms=1000.0,
        search_decision_deadline_reserve_ms=50.0,
        search_cooperative_movegen_deadline=True,
    )


def _move_key(m):
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))


def _mp(spread):
    return 1.0 if spread > 0 else (0.5 if spread == 0 else 0.0)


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
    return view, support


def _static_spread(view, action, world_seed, actor):
    g = make_public_world(view, world_seed)
    g.apply(action)
    sc = finish_terminal_world(g)
    return float(sc[actor] - sc[1 - actor])


def _reply_spread(view, action, world_seed, actor):
    g = make_public_world(view, world_seed)
    g.apply(action)
    agents = [_reply_agent(world_seed * 100), _reply_agent(world_seed * 100 + 1)]
    plies = len(g.history)
    while not g.over:
        cur = g.public_view()
        g.apply(agents[int(cur.player)].choose(cur))
        plies += 1
        if plies > 220:
            raise RuntimeError("A107 reply continuation exceeded plies")
    return float(g.scores[actor] - g.scores[1 - actor])


def _pair_sample(game_seed, n):
    rng = random.Random(game_seed ^ 0xA107)
    all_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    return rng.sample(all_pairs, min(PAIRS_PER_ROOT, len(all_pairs)))


def _train_root(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    actor = int(view.player)
    pairs = _pair_sample(seed, len(support))
    needed = sorted({k for p in pairs for k in p})
    world_seeds = [TRAIN_WORLD_START + root_index * WORLD_PAIRS + w for w in range(WORLD_PAIRS)]
    spreads = {"P1": {}, "P2": {}}
    for i in needed:
        s1 = [_static_spread(view, support[i], ws, actor) for ws in world_seeds]
        s2 = [_reply_spread(view, support[i], ws, actor) for ws in world_seeds]
        spreads["P1"][i] = float(statistics.fmean(s1))
        spreads["P2"][i] = float(statistics.fmean(s2))
    feats = {i: np.asarray(move_features(view, support[i]), dtype=np.float64) for i in needed}
    out_pairs = []
    for i, j in pairs:
        d1 = spreads["P1"][i] - spreads["P1"][j]
        d2 = spreads["P2"][i] - spreads["P2"][j]
        if d1 > 0 and d2 > 0:
            label = 1.0
        elif d1 < 0 and d2 < 0:
            label = -1.0
        else:
            out_pairs.append({"root_index": root_index, "i": i, "j": j, "label": None, "conflict": True})
            continue
        out_pairs.append({
            "root_index": root_index, "i": i, "j": j, "label": label,
            "x": [float(v) for v in (feats[i] - feats[j])],
            "d1": float(d1), "d2": float(d2),
        })
    return {"root_index": root_index, "invalid": False, "game_seed": seed, "pairs": out_pairs,
            "support_scores": [int(m.score) for m in support]}


def train():
    lex = _lexicon()
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing to overwrite A107 model")
    t0 = time.perf_counter()
    roots = []
    seed = TRAIN_ROOT_START
    while len(roots) < TRAIN_ROOTS and seed <= TRAIN_ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != TRAIN_ROOTS:
        raise RuntimeError(f"insufficient A107 train roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(_train_root, r) for r in roots]
        for i, f in enumerate(as_completed(futs), 1):
            results.append(f.result())
            if i % 12 == 0:
                print(json.dumps({"stage": "train", "roots": i, "elapsed_s": round(time.perf_counter() - t0, 1)}), flush=True)
    results.sort(key=lambda r: r["root_index"])
    pair_rows = [p for r in results for p in r["pairs"] if p["label"] is not None]
    if len(pair_rows) < 20:
        raise RuntimeError("insufficient A107 agreed pairs")
    X = np.asarray([p["x"] for p in pair_rows], dtype=np.float64)
    y = np.asarray([p["label"] for p in pair_rows], dtype=np.float64)
    w = np.linalg.solve(X.T @ X + RIDGE_ALPHA * np.eye(X.shape[1]), X.T @ y)
    payload = {
        "schema": "mitsake-a107-weights/v1",
        "experiment": "A107",
        "weights": [float(v) for v in w],
        "ridge_alpha": RIDGE_ALPHA,
        "feature_dim": int(X.shape[1]),
    }
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    total_pairs = sum(len(r["pairs"]) for r in results if not r.get("invalid"))
    freeze = {
        "schema": "mitsake-a107-model-freeze/v1",
        "experiment": "A107",
        "status": "FROZEN_BEFORE_HOLDOUT",
        "frozen": True,
        "weights_file": "mitsake/scrabble_engine/a107_distill_weights.json",
        "weights_sha256": _sha(WEIGHTS_PATH),
        "ridge_alpha": RIDGE_ALPHA,
        "seed_bands": {
            "train_root_start": TRAIN_ROOT_START, "train_root_max": TRAIN_ROOT_MAX,
            "train_roots": len(roots), "train_world_start": TRAIN_WORLD_START,
            "train_world_pairs": WORLD_PAIRS,
            "holdout_root_start": HOLDOUT_ROOT_START, "holdout_root_max": HOLDOUT_ROOT_MAX,
            "holdout_roots": HOLDOUT_ROOTS, "holdout_world_start": HOLDOUT_WORLD_START,
            "eval_world_start": EVAL_WORLD_START, "eval_worlds": EVAL_WORLDS,
            "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED,
        },
        "training": {
            "roots": len(roots), "total_pair_rows": total_pairs,
            "agreed_pairs": len(pair_rows), "abstained_pairs": total_pairs - len(pair_rows),
        },
    }
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {"schema": "mitsake-a107-training-evidence/v1", "stage": "train",
               "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
               "training": freeze["training"], "seed_bands": freeze["seed_bands"],
               "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _holdout_root(args):
    root_index, seed, plies, w = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    actor = int(view.player)
    pairs = _pair_sample(seed, len(support))
    needed = sorted({k for p in pairs for k in p})
    label_worlds = [HOLDOUT_WORLD_START + root_index * WORLD_PAIRS + ww for ww in range(WORLD_PAIRS)]
    spreads = {"P1": {}, "P2": {}}
    for i in needed:
        spreads["P1"][i] = float(statistics.fmean([_static_spread(view, support[i], ws, actor) for ws in label_worlds]))
        spreads["P2"][i] = float(statistics.fmean([_reply_spread(view, support[i], ws, actor) for ws in label_worlds]))
    feats = {i: np.asarray(move_features(view, support[i]), dtype=np.float64) for i in range(len(support))}
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in range(len(support))}
    pair_rows = []
    for i, j in pairs:
        d1 = spreads["P1"][i] - spreads["P1"][j]
        d2 = spreads["P2"][i] - spreads["P2"][j]
        if d1 > 0 and d2 > 0:
            label = 1.0
        elif d1 < 0 and d2 < 0:
            label = -1.0
        else:
            continue
        pred = float(w @ (feats[i] - feats[j]))
        pred_label = 1.0 if pred >= 0 else -1.0
        ctrl_label = 1.0 if eqs[i] >= eqs[j] else -1.0
        pair_rows.append({
            "i": i, "j": j, "label": label,
            "candidate_correct": bool(pred_label == label),
            "control_correct": bool(ctrl_label == label),
        })
    # Policy selection among guard-feasible support actions.
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    scores = {i: float(w @ feats[i]) for i in eligible}
    ci = max(eligible, key=lambda i: (scores[i], -i))
    control_idx = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    # Evaluate unique selected actions on 16 common worlds under P1.
    eval_seeds = [EVAL_WORLD_START + root_index * EVAL_WORLDS + ww for ww in range(EVAL_WORLDS)]
    uniq = sorted({ci, control_idx, ni})
    eval_spread = {}
    eval_mp = {}
    for i in uniq:
        sp = [_static_spread(view, support[i], ws, actor) for ws in eval_seeds]
        eval_spread[i] = float(statistics.fmean(sp))
        eval_mp[i] = float(statistics.fmean([_mp(x) for x in sp]))
    return {
        "root_index": int(root_index), "invalid": False, "game_seed": int(seed),
        "pair_rows": pair_rows,
        "candidate_index": int(ci), "control_index": int(control_idx), "native_index": int(ni),
        "eval_spread_candidate": eval_spread[ci], "eval_spread_control": eval_spread[control_idx],
        "eval_spread_native": eval_spread[ni],
        "eval_mp_candidate": eval_mp[ci], "eval_mp_control": eval_mp[control_idx],
        "eval_mp_native": eval_mp[ni],
        "spread_candidate_minus_native": eval_spread[ci] - eval_spread[ni],
        "spread_candidate_minus_control": eval_spread[ci] - eval_spread[control_idx],
        "mp_candidate_minus_native": eval_mp[ci] - eval_mp[ni],
        "mp_candidate_minus_control": eval_mp[ci] - eval_mp[control_idx],
        "switched_vs_native": ci != ni,
    }


def _cluster_boot_ci(rows, values_per_root, seed):
    arr = np.asarray(values_per_root, dtype=np.float64)
    n = len(arr)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(20000, n))
    lo, hi = np.percentile(arr[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists():
        raise FileNotFoundError("A107 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    w = np.asarray(weights["weights"], dtype=np.float64)
    t0 = time.perf_counter()
    roots = []
    seed = HOLDOUT_ROOT_START
    while len(roots) < HOLDOUT_ROOTS and seed <= HOLDOUT_ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), w))
        seed += 1
    if len(roots) != HOLDOUT_ROOTS:
        raise RuntimeError(f"insufficient A107 holdout roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        futs = [pool.submit(_holdout_root, r) for r in roots]
        for i, f in enumerate(as_completed(futs), 1):
            results.append(f.result())
            if i % 12 == 0:
                print(json.dumps({"stage": "holdout", "roots": i, "elapsed_s": round(time.perf_counter() - t0, 1)}), flush=True)
    results.sort(key=lambda r: r["root_index"])
    # Pair accuracy per root (roots with >=1 agreed holdout pair).
    per_root_acc = []
    pair_count = 0
    cand_total = ctrl_total = 0
    for r in results:
        prs = r["pair_rows"]
        if not prs:
            continue
        pair_count += len(prs)
        cand = sum(1 for p in prs if p["candidate_correct"])
        ctrl = sum(1 for p in prs if p["control_correct"])
        cand_total += cand
        ctrl_total += ctrl
        per_root_acc.append((r["root_index"], cand / len(prs), ctrl / len(prs)))
    acc_delta = [c - b for _, c, b in per_root_acc]
    acc_ci = _cluster_boot_ci(None, acc_delta, BOOT_SEED)
    mp_cn = [float(r["mp_candidate_minus_native"]) for r in results]
    mp_cc = [float(r["mp_candidate_minus_control"]) for r in results]
    sp_cn = [float(r["spread_candidate_minus_native"]) for r in results]
    sp_cc = [float(r["spread_candidate_minus_control"]) for r in results]
    gates = {
        "pair_accuracy_candidate_gt_control": bool(cand_total / max(1, pair_count) > ctrl_total / max(1, pair_count)),
        "pair_accuracy_ci_lower_gt_0": bool(acc_ci[0] > 0.0),
        "mp_candidate_gt_native": bool(statistics.fmean(mp_cn) > 0.0),
        "mp_candidate_gt_control": bool(statistics.fmean(mp_cc) > 0.0),
        "mp_candidate_minus_native_ci_lower_gt_0": bool(_cluster_boot_ci(None, mp_cn, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == HOLDOUT_ROOTS),
    }
    result = {
        "schema": "mitsake-a107-results/v1", "experiment": "A107",
        "status": "passed" if all(gates.values()) else "failed",
        "gates": gates,
        "holdout_roots": len(results),
        "agreed_pairs": pair_count,
        "pair_accuracy_candidate": float(cand_total / max(1, pair_count)),
        "pair_accuracy_control": float(ctrl_total / max(1, pair_count)),
        "pair_accuracy_delta": float(statistics.fmean(acc_delta)) if acc_delta else None,
        "pair_accuracy_delta_ci95": acc_ci,
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)),
        "mp_candidate_minus_native": float(statistics.fmean(mp_cn)),
        "mp_candidate_minus_native_ci95": _cluster_boot_ci(None, mp_cn, BOOT_SEED),
        "mp_candidate_minus_control": float(statistics.fmean(mp_cc)),
        "mp_candidate_minus_control_ci95": _cluster_boot_ci(None, mp_cc, BOOT_SEED),
        "spread_candidate_minus_native": float(statistics.fmean(sp_cn)),
        "spread_candidate_minus_native_ci95": _cluster_boot_ci(None, sp_cn, BOOT_SEED),
        "spread_candidate_minus_control": float(statistics.fmean(sp_cc)),
        "spread_candidate_minus_control_ci95": _cluster_boot_ci(None, sp_cc, BOOT_SEED),
        "switches_vs_native": int(sum(1 for r in results if r["switched_vs_native"])),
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
