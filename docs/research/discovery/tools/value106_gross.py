"""VALUE-106 separate next-two-turn gross heads vs single net head."""
from __future__ import annotations

import argparse
import hashlib
import json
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

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
FREEZE_PATH = DISCOVERY / "VALUE106_MODEL_FREEZE_2026-12-28.json"
TRAIN_PATH = DISCOVERY / "VALUE106_TRAINING_EVIDENCE_2026-12-28.json"
HOLDOUT_PATH = DISCOVERY / "VALUE106_HOLDOUT_RESULTS_2026-12-28.json"
WEIGHTS_PATH = DISCOVERY / "VALUE106_GROSS_WEIGHTS_2026-12-28.json"
TRAIN_DECISIONS_PATH = DISCOVERY / "VALUE106_TRAINING_DECISIONS_2026-12-28.jsonl.gz"
TRAIN_ROWS_PATH = DISCOVERY / "VALUE106_TRAINING_ROWS_2026-12-28.jsonl.gz"

TRAIN_START = 1270000001
TRAIN_GAMES = 300
CALIB_START = 1270100001
CALIB_GAMES = 120
ROOT_START = 1270200001
ROOT_MAX = 1270200240
ROOTS = 80
SEL_START = 1270300001
SEL_WORLDS = 12
EVAL_START = 1270400001
EVAL_WORLDS = 16
AGENT_START = 1270500001
BOOT_SEED = 1270600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE_ALPHA = 10.0
MIN_BAG = 8
MIN_HISTORY = 2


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
    return SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1,
                       rollout_depth_ms_cap=2500.0, exact_endgame=True,
                       exact_endgame_tile_threshold=6, candidate_pool="equity",
                       reply_eval="max_score", rollout_utility="legacy",
                       reject_score_sacrifice_override=True,
                       total_decision_deadline_ms=5000.0,
                       search_decision_deadline_reserve_ms=250.0,
                       search_cooperative_movegen_deadline=True)


def _move_key(m):
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))


def _fit_ridge(X, y):
    Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
    pen = np.eye(Xa.shape[1]) * RIDGE_ALPHA
    pen[0, 0] = 0.0
    return np.linalg.solve(Xa.T @ Xa + pen, Xa.T @ y)


def _control_features(X):
    return np.concatenate((X, X * X), axis=1)


def _targets_from_history(history, ply_index, actor):
    future = history[ply_index:]
    own = [float(h.get("score", 0) or 0) for h in future if int(h.get("player", -1)) == actor][:2]
    opp = [float(h.get("score", 0) or 0) for h in future if int(h.get("player", -1)) == 1 - actor][:2]
    own_g = float(sum(own))
    opp_g = float(sum(opp))
    return own_g, opp_g, own_g - opp_g


def _play_records(lex, seed, randomized=True):
    game = Game.new(lex, seed=seed)
    rng = random.Random(seed ^ 0x56303631)
    recs = []
    decisions = []
    ply = 0
    while not game.over:
        view = game.public_view()
        actor = int(view.player)
        if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
            feat, base = post_reply_features(view, game.history)
            recs.append({"game_seed": int(seed), "ply_index": len(game.history), "actor": actor,
                         "features": [float(x) for x in feat], "base_features": [float(x) for x in base]})
        if randomized and int(view.bag_count) >= 20:
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            if support:
                floor = int(support[0].score)
                guarded = [m for m in support if int(m.score) >= floor]
                if len(guarded) >= 2:
                    idx = rng.randrange(len(guarded)); mv = guarded[idx]; prop = 1.0 / len(guarded); rand = True
                else:
                    idx = 0; mv = support[0]; prop = 1.0; rand = False
                decisions.append({"game_seed": int(seed), "ply": ply, "actor": actor,
                                  "guarded_count": len(guarded), "chosen_index": idx,
                                  "propensity": prop, "randomized": rand})
                game.apply(mv); ply += 1; continue
        game.apply(static_equity_continuation(game)); ply += 1
        if ply > 180:
            raise RuntimeError("VALUE106 plies")
    for r in recs:
        og, pg, net = _targets_from_history(game.history, int(r["ply_index"]), int(r["actor"]))
        r["own_gross"] = og; r["opp_gross"] = pg; r["net"] = net
    return recs, decisions


def train():
    if FREEZE_PATH.exists() or WEIGHTS_PATH.exists():
        raise FileExistsError("refusing overwrite VALUE106")
    lex = _lexicon(); t0 = time.perf_counter()
    rows = []; decisions = []; used = []
    for seed in range(TRAIN_START, TRAIN_START + TRAIN_GAMES * 2):
        if len(used) >= TRAIN_GAMES: break
        r, d = _play_records(lex, seed, True)
        rows.extend(r); decisions.extend(d); used.append(int(seed))
        if len(used) % 100 == 0:
            print(json.dumps({"stage": "train", "games": len(used), "rows": len(rows), "elapsed_s": round(time.perf_counter() - t0, 1)}), flush=True)
    if len(used) != TRAIN_GAMES: raise RuntimeError("insufficient VALUE106 games")
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    Xc = _control_features(X)
    own = np.asarray([r["own_gross"] for r in rows], dtype=np.float64)
    opp = np.asarray([r["opp_gross"] for r in rows], dtype=np.float64)
    net = np.asarray([r["net"] for r in rows], dtype=np.float64)
    w_own = _fit_ridge(X, own); w_opp = _fit_ridge(X, opp); w_net = _fit_ridge(Xc, net)
    payload = {"schema": "mitsake-value106-weights/v1", "experiment": "VALUE106",
               "own_weights": [float(v) for v in w_own], "opp_weights": [float(v) for v in w_opp],
               "net_control_weights": [float(v) for v in w_net], "ridge_alpha": RIDGE_ALPHA,
               "mean_own_gross": float(own.mean()), "mean_opp_gross": float(opp.mean())}
    WEIGHTS_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with __import__("gzip").open(TRAIN_ROWS_PATH, "wt", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r, sort_keys=True) + "\n")
    with __import__("gzip").open(TRAIN_DECISIONS_PATH, "wt", encoding="utf-8") as f:
        for d in decisions: f.write(json.dumps(d, sort_keys=True) + "\n")
    freeze = {"schema": "mitsake-value106-model-freeze/v1", "experiment": "VALUE106",
              "status": "FROZEN_BEFORE_HOLDOUT", "frozen": True,
              "weights_file": "docs/research/discovery/VALUE106_GROSS_WEIGHTS_2026-12-28.json",
              "weights_sha256": _sha(WEIGHTS_PATH), "ridge_alpha": RIDGE_ALPHA,
              "seed_bands": {"train_start": used[0], "train_last": used[-1], "train_games": len(used),
                             "calib_start": CALIB_START, "calib_games": CALIB_GAMES,
                             "root_start": ROOT_START, "root_max": ROOT_MAX, "roots": ROOTS,
                             "selection_start": SEL_START, "selection_worlds": SEL_WORLDS,
                             "eval_start": EVAL_START, "eval_worlds": EVAL_WORLDS,
                             "agent_start": AGENT_START, "bootstrap_seed": BOOT_SEED},
              "training": {"rows": len(rows), "decisions_logged": len(decisions),
                           "randomized_decisions": int(sum(d["randomized"] for d in decisions))}}
    FREEZE_PATH.write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    summary = {"schema": "mitsake-value106-training-evidence/v1", "stage": "train",
               "experiment": "VALUE106", "freeze": str(FREEZE_PATH.relative_to(ROOT)).replace("\\", "/"),
               "training": freeze["training"], "seed_bands": freeze["seed_bands"],
               "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    TRAIN_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


def _collect_calib(lex, seeds):
    rows = []
    for seed in seeds:
        r, _ = _play_records(lex, seed, False)
        rows.extend(r)
    return rows


def _eval_heads(weights, rows):
    X = np.asarray([r["features"] for r in rows], dtype=np.float64)
    Xc = _control_features(X)
    own = np.asarray([r["own_gross"] for r in rows], dtype=np.float64)
    opp = np.asarray([r["opp_gross"] for r in rows], dtype=np.float64)
    net = np.asarray([r["net"] for r in rows], dtype=np.float64)
    w_own = np.asarray(weights["own_weights"]); w_opp = np.asarray(weights["opp_weights"])
    w_net = np.asarray(weights["net_control_weights"])
    Xa = np.concatenate((np.ones((len(X), 1)), X), axis=1)
    Xca = np.concatenate((np.ones((len(Xc), 1)), Xc), axis=1)
    pred_own = Xa @ w_own; pred_opp = Xa @ w_opp
    pred_net = pred_own - pred_opp
    pred_ctrl = Xca @ w_net
    mae_own = float(np.mean(np.abs(pred_own - own)))
    mae_opp = float(np.mean(np.abs(pred_opp - opp)))
    mean_own = np.full_like(own, float(weights["mean_own_gross"]))
    mean_opp = np.full_like(opp, float(weights["mean_opp_gross"]))
    base_own = float(np.mean(np.abs(mean_own - own)))
    base_opp = float(np.mean(np.abs(mean_opp - opp)))
    mae_net_c = float(np.mean(np.abs(pred_net - net)))
    mae_net_ctrl = float(np.mean(np.abs(pred_ctrl - net)))
    sse_c = float(np.mean((pred_net - net) ** 2))
    sse_ctrl = float(np.mean((pred_ctrl - net) ** 2))
    f_transfer = float(sse_ctrl / sse_c) if sse_c > 0 else 0.0
    return {"rows": len(rows), "games": len(set(int(r["game_seed"]) for r in rows)),
            "own_mae_candidate": mae_own, "own_mae_base": base_own,
            "own_reduction": float((base_own - mae_own) / base_own) if base_own else 0.0,
            "opp_mae_candidate": mae_opp, "opp_mae_base": base_opp,
            "opp_reduction": float((base_opp - mae_opp) / base_opp) if base_opp else 0.0,
            "net_mae_candidate": mae_net_c, "net_mae_control": mae_net_ctrl,
            "net_mae_delta": float(mae_net_c - mae_net_ctrl),
            "transfer_f": f_transfer}


def _root_from_seed(lex, seed, plies):
    game = Game.new(lex, seed=seed)
    for _ in range(plies):
        if game.over: return None
        game.apply(static_equity_continuation(game))
    if game.over: return None
    view = game.public_view()
    if int(view.bag_count) < 20 or int(view.opponent_rack_size) <= 0: return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2 or len([m for m in support if int(m.score) >= int(support[0].score)]) < 2: return None
    return view, support


def _value_net(view, weights, control=False):
    feat, base = post_reply_features(view, [])
    if control:
        xc = _control_features(np.asarray(feat, dtype=np.float64)[None, :])[0]
        return float(np.asarray(weights["net_control_weights"]) @ np.concatenate(([1.0], xc)))
    xa = np.concatenate(([1.0], np.asarray(feat, dtype=np.float64)))
    return float(np.asarray(weights["own_weights"]) @ xa - np.asarray(weights["opp_weights"]) @ xa)


def _selection_root(args):
    idx, seed, plies = args
    lex = _lexicon(); made = _root_from_seed(lex, seed, plies)
    if made is None: return {"root_index": idx, "invalid": True}
    view, support = made; actor = int(view.player); t0 = time.perf_counter()
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sel = [SEL_START + idx * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    vc = {i: 0.0 for i in eligible}; vb = {i: 0.0 for i in eligible}
    for i in eligible:
        ac = ab = 0.0
        for ws in sel:
            g = make_public_world(view, ws); g.apply(support[i])
            if not g.over:
                opp = g.public_view(); rep = native_best_play(opp.board, opp.rack, opp.lexicon).best
                if rep is None: rep = static_equity_continuation(g)
                g.apply(rep)
            if g.over:
                sp = float(g.scores[actor] - g.scores[1 - actor]); ac += sp; ab += sp
            else:
                pv = g.public_view(); ac += _value_net(pv, weights, False); ab += _value_net(pv, weights, True)
        vc[i] = ac / SEL_WORLDS; vb[i] = ab / SEL_WORLDS
    bc = max(eligible, key=lambda i: (vc[i], -i)); bb = max(eligible, key=lambda i: (vb[i], -i))
    native = _champion(AGENT_START + idx).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None: raise RuntimeError("native outside support")
    return {"root_index": int(idx), "root_seed": int(seed), "invalid": False,
            "candidate_index": int(bc), "baseline_index": int(bb), "native_index": int(ni),
            "select_ms": (time.perf_counter() - t0) * 1000.0}


def _eval_root(args):
    idx, seed, plies = args
    lex = _lexicon(); made = _root_from_seed(lex, seed, plies)
    if made is None: return {"root_index": idx, "invalid": True}
    view, support = made; actor = int(view.player)
    seeds = [EVAL_START + idx * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    out = []
    for mv in support:
        ss = []
        for ws in seeds:
            g = make_public_world(view, ws); g.apply(mv)
            sc = finish_terminal_world(g); ss.append(float(sc[actor] - sc[1 - actor]))
        out.append(float(statistics.fmean(ss)))
    return {"root_index": int(idx), "invalid": False, "evaluation": out}


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64); rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def holdout():
    lex = _lexicon()
    if not FREEZE_PATH.exists(): raise FileNotFoundError("VALUE106 freeze missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    rows = _collect_calib(lex, list(range(CALIB_START, CALIB_START + CALIB_GAMES)))
    ev = _eval_heads(weights, rows)
    print(json.dumps({"stage": "prediction", **ev}, indent=2), flush=True)
    pred_gates = {
        "own_gross_mae_reduction_2pct": bool(ev["own_reduction"] >= 0.02),
        "opp_gross_mae_reduction_2pct": bool(ev["opp_reduction"] >= 0.02),
        "net_mae_lt_control": bool(ev["net_mae_delta"] < 0.0),
        "transfer_f_gt_1": bool(ev["transfer_f"] > 1.0),
    }
    if not all(pred_gates.values()):
        result = {"schema": "mitsake-value106-holdout-results/v1", "experiment": "VALUE-106",
                  "status": "failed_prediction", "gates": pred_gates, "prediction": ev,
                  "policy_evaluated": False, "policy_reason": "prediction gates failed; frozen root stage not run",
                  "elapsed_seconds": round(time.perf_counter() - t0, 2)}
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True); return
    roots = []; seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots); plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None: roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        result = {"schema": "mitsake-value106-holdout-results/v1", "experiment": "VALUE-106",
                  "status": "prediction_passed_insufficient_roots", "prediction": ev,
                  "valid_roots": len(roots), "required_roots": ROOTS}
        HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True); return
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_selection_root, r) for r in roots]): selected.append(f.result())
    selected.sort(key=lambda r: r["root_index"])
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_eval_root, r) for r in roots]): evaluated.append(f.result())
    evaluated.sort(key=lambda r: r["root_index"])
    ev_by = {r["root_index"]: r["evaluation"] for r in evaluated}
    out = []
    for s in selected:
        means = ev_by[s["root_index"]]; ci, bi, ni = s["candidate_index"], s["baseline_index"], s["native_index"]
        out.append({**s, "eval_spread_candidate": means[ci], "eval_spread_baseline": means[bi],
                    "eval_spread_native": means[ni],
                    "spread_candidate_minus_native": means[ci] - means[ni],
                    "spread_candidate_minus_baseline": means[ci] - means[bi],
                    "switched_vs_native": ci != ni})
    cn = [float(r["spread_candidate_minus_native"]) for r in out]
    cb = [float(r["spread_candidate_minus_baseline"]) for r in out]
    gates = dict(pred_gates)
    gates.update({"eval_spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in out) > statistics.fmean(r["eval_spread_native"] for r in out)),
                  "paired_spread_ci_lower_gt_0": bool(_boot_ci(cn, BOOT_SEED)[0] > 0.0),
                  "all_roots_complete": bool(len(out) == ROOTS)})
    result = {"schema": "mitsake-value106-holdout-results/v1", "experiment": "VALUE-106",
              "status": "passed" if all(gates.values()) else "failed_policy", "gates": gates,
              "prediction": ev, "policy_evaluated": True, "holdout_roots": len(out),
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
              "rows": out, "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    HOLDOUT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--stage", choices=("train", "holdout"), required=True)
    a = ap.parse_args()
    if a.stage == "train": train()
    else: holdout()


if __name__ == "__main__":
    main()
