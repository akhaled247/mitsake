"""VALUE-106 Tier 0/1 bounded screening: separate next-two-turn gross heads vs single net head."""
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
HOLDOUT_PATH = DISCOVERY / "VALUE106_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = DISCOVERY / "VALUE106_GROSS_WEIGHTS_2026-12-28.json"
TRAIN_DECISIONS_PATH = DISCOVERY / "VALUE106_TRAINING_DECISIONS_2026-12-28.jsonl.gz"
TRAIN_ROWS_PATH = DISCOVERY / "VALUE106_TRAINING_ROWS_2026-12-28.jsonl.gz"

TRAIN_START = 1850600001
TRAIN_GAMES = 300
CALIB_START = 1850100001
CALIB_GAMES = 120
ROOT_START = 1850000001
ROOT_MAX = 1850000300
ROOTS = 120
SEL_START = 1850200001
SEL_WORLDS = 12
EVAL_START = 1850300001
EVAL_WORLDS = 16
AGENT_START = 1850400001
BOOT_SEED = 1850500001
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
    select_ms_val = (time.perf_counter() - t0) * 1000.0
    native = _champion(AGENT_START + idx).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None: raise RuntimeError("native outside support")
    return {"root_index": int(idx), "root_seed": int(seed), "invalid": False,
            "candidate_index": int(bc), "baseline_index": int(bb), "native_index": int(ni),
            "select_ms": float(select_ms_val)}


def _eval_root(args):
    idx, seed, plies = args
    lex = _lexicon(); made = _root_from_seed(lex, seed, plies)
    if made is None: return {"root_index": idx, "invalid": True}
    view, support = made; actor = int(view.player)
    seeds = [EVAL_START + idx * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    out = []
    for mv in support:
        ss = []
        mps = []
        for ws in seeds:
            g = make_public_world(view, ws); g.apply(mv)
            sc = finish_terminal_world(g); sp = float(sc[actor] - sc[1 - actor]); ss.append(sp)
            mps.append(1.0 if sp > 0 else (0.5 if sp == 0 else 0.0))
        out.append({"mean_spread": float(statistics.fmean(ss)), "mean_mp": float(statistics.fmean(mps))})
    return {"root_index": int(idx), "invalid": False, "evaluation": out}


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64); rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def main():
    lex = _lexicon()
    if not FREEZE_PATH.exists() or not WEIGHTS_PATH.exists():
        raise FileNotFoundError("VALUE106 freeze/weights missing")
    weights = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    rows_cal = _collect_calib(lex, list(range(CALIB_START, CALIB_START + CALIB_GAMES)))
    ev = _eval_heads(weights, rows_cal)
    _wown = np.asarray(weights["own_weights"], dtype=np.float64)
    _wopp = np.asarray(weights["opp_weights"], dtype=np.float64)
    _wnet = np.asarray(weights["net_control_weights"], dtype=np.float64)
    _grouped = {}
    for _r in rows_cal:
        _X = np.asarray(_r["features"], dtype=np.float64)
        _xa = np.concatenate(([1.0], _X))
        _xc = np.concatenate(([1.0], _control_features(_X[None, :])[0]))
        _y = float(_r["net"])
        _ec = abs(float((_wown - _wopp) @ _xa) - _y)
        _eb = abs(float(_wnet @ _xc) - _y)
        _grouped.setdefault(int(_r["game_seed"]), []).append(_ec - _eb)
    _deltas = [float(statistics.fmean(_grouped[k])) for k in sorted(_grouped)]
    mae_delta = float(statistics.fmean(_deltas)); mae_ci = _boot_ci(_deltas, BOOT_SEED)
    calibration = {
        "games": int(ev["games"]), "rows": int(ev["rows"]),
        "own_mae_candidate": float(ev["own_mae_candidate"]), "own_mae_base": float(ev["own_mae_base"]),
        "own_reduction": float(ev["own_reduction"]),
        "opp_mae_candidate": float(ev["opp_mae_candidate"]), "opp_mae_base": float(ev["opp_mae_base"]),
        "opp_reduction": float(ev["opp_reduction"]),
        "net_mae_candidate": float(ev["net_mae_candidate"]), "net_mae_control": float(ev["net_mae_control"]),
        "mae_delta_per_game_mean": mae_delta, "mae_delta_ci95": mae_ci,
        "transfer_f": float(ev["transfer_f"]),
    }
    print(json.dumps({"stage": "calib", "net_mae_candidate": calibration["net_mae_candidate"], "net_mae_control": calibration["net_mae_control"], "delta": mae_delta, "rows": calibration["rows"]}), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient VALUE106 roots {len(roots)}")
    selected = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_selection_root, r) for r in roots]):
            selected.append(f.result())
    selected.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in selected) or len(selected) != ROOTS:
        raise RuntimeError("invalid VALUE106 selection root")
    evaluated = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_eval_root, r) for r in roots]):
            evaluated.append(f.result())
    evaluated.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in evaluated) or len(evaluated) != ROOTS:
        raise RuntimeError("invalid VALUE106 eval root")
    ev_by = {r["root_index"]: r["evaluation"] for r in evaluated}
    rows = []
    for sel in selected:
        idx = sel["root_index"]
        evl = ev_by[idx]
        mean_mp = [float(x["mean_mp"]) for x in evl]
        mean_spread = [float(x["mean_spread"]) for x in evl]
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
        "schema": "mitsake-value106-tier01/v1", "experiment": "VALUE-106", "tier": "Tier 0 + Tier 1",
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
