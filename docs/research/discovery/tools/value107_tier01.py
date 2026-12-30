"""VALUE-107 Tier 0/1 bounded screening: agreeing-pair ranking distillation."""
from __future__ import annotations

import json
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
from scrabble_engine.evaluate import equity, leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "VALUE107_TIER01_RESULTS_2026-12-29.json"
ROOT_START = 1855000001
ROOT_MAX = 1855000300
ROOTS = 120
TRAIN_ROOTS = 60
CALIB_ROOT_START = 1855100001
CALIB_ROOT_MAX = 1855100300
CALIB_ROOTS = 120
SEL_START = 1855200001
SEL_WORLDS = 8
EVAL_START = 1855300001
EVAL_WORLDS = 16
AGENT_START = 1855400001
BOOT_SEED = 1855500001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RIDGE = 10.0


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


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


def _action_features(view, move):
    toks = remaining_letters(view.rack, move.placements)
    lv = float(leave_value(toks, lexicon_name=view.lexicon.name))
    eq = float(equity(view.board, view.rack, move, lexicon_name=view.lexicon.name))
    occupied = {(r, c) for r in range(15) for c in range(15) if view.board.grid[r][c] is not None}
    cells = {(int(p.row), int(p.col)) for p in move.placements}
    occupied |= cells
    hooks = 0
    for (r, c) in cells:
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < 15 and 0 <= nc < 15 and (nr, nc) not in occupied:
                hooks += 1
    return np.asarray([eq / 50.0, float(move.score) / 50.0, lv / 20.0,
                       float(len(move.placements)) / 7.0, float(hooks) / 20.0], dtype=np.float64)


def _root_pairs(args):
    idx, seed, plies = args
    lex = _lexicon(); made = _root_from_seed(lex, seed, plies)
    if made is None: return {"root_index": idx, "invalid": True}
    view, support = made; actor = int(view.player)
    feats = [_action_features(view, m) for m in support]
    st = []; rep = []
    worlds = [SEL_START + idx * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    for move in support:
        sa = []; sb = []
        for ws in worlds:
            g = make_public_world(view, ws); g.apply(move)
            sc = finish_terminal_world(g)
            sa.append(float(sc[actor] - sc[1 - actor]))
            g2 = make_public_world(view, ws); g2.apply(move)
            if not g2.over:
                opp = g2.public_view(); reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
                if reply is None: reply = static_equity_continuation(g2)
                g2.apply(reply)
            sc2 = finish_terminal_world(g2) if not g2.over else g2.scores
            sb.append(float(sc2[actor] - sc2[1 - actor]))
        st.append(float(statistics.fmean(sa)))
        rep.append(float(statistics.fmean(sb)))
    pairs = []
    for i in range(len(support)):
        for j in range(i + 1, len(support)):
            agree = (st[i] > st[j] and rep[i] > rep[j]) or (st[i] < st[j] and rep[i] < rep[j])
            if agree:
                label = 1 if st[i] > st[j] else -1
            else:
                label = 0
            avg_diff = (st[i] + rep[i]) - (st[j] + rep[j])
            ctrl_label = 1 if avg_diff > 0 else (-1 if avg_diff < 0 else 0)
            pairs.append({"i": i, "j": j, "agree": bool(agree), "label": int(label), "ctrl_label": int(ctrl_label)})
    return {"root_index": int(idx), "root_seed": int(seed), "invalid": False,
            "features": [f.tolist() for f in feats], "pairs": pairs,
            "support_scores": [int(m.score) for m in support],
            "score_static": st, "score_reply": rep, "actor": actor}


def _boot_ci(values, seed):
    arr = np.asarray(values, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    draws = arr[idx].mean(axis=1)
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return [float(lo), float(hi)]


def _policy_root(args):
    idx, seed, plies, w_cand_list, w_ctrl_list = args
    lex = _lexicon(); made = _root_from_seed(lex, seed, plies)
    if made is None: return {"root_index": idx, "invalid": True}
    view, support = made; actor = int(view.player)
    w_cand = np.asarray(w_cand_list, dtype=np.float64); w_ctrl = np.asarray(w_ctrl_list, dtype=np.float64)
    t_sel = time.perf_counter()
    feats = [_action_features(view, m) for m in support]
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    sc = {i: float(w_cand @ feats[i]) for i in eligible}
    sb = {i: float(w_ctrl @ feats[i]) for i in eligible}
    ci_ = max(eligible, key=lambda i: (sc[i], -i)); bi_ = max(eligible, key=lambda i: (sb[i], -i))
    select_ms_val = (time.perf_counter() - t_sel) * 1000.0
    native = _champion(AGENT_START + idx).choose(view)
    ni_ = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni_ is None: raise RuntimeError("native outside support")
    seeds = [EVAL_START + idx * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    mean_mp = []; mean_spread = []
    for mv in support:
        ss = []; mps = []
        for ws in seeds:
            g = make_public_world(view, ws); g.apply(mv)
            sc2 = finish_terminal_world(g); sp = float(sc2[actor] - sc2[1 - actor]); ss.append(sp)
            mps.append(1.0 if sp > 0 else (0.5 if sp == 0 else 0.0))
        mean_spread.append(float(statistics.fmean(ss))); mean_mp.append(float(statistics.fmean(mps)))
    return {"root_index": int(idx), "root_seed": int(seed), "invalid": False,
            "eval_mp_candidate": mean_mp[ci_], "eval_mp_control": mean_mp[bi_], "eval_mp_native": mean_mp[ni_],
            "eval_spread_candidate": mean_spread[ci_], "eval_spread_control": mean_spread[bi_], "eval_spread_native": mean_spread[ni_],
            "regret_candidate": float(max(mean_mp) - mean_mp[ci_]), "regret_control": float(max(mean_mp) - mean_mp[bi_]),
            "switched_vs_native": ci_ != ni_, "switched_vs_control": ci_ != bi_,
            "select_ms": float(select_ms_val)}


def _fit_rank(rows, use_agree_only):
    X = []; y = []
    for r in rows:
        F = np.asarray(r["features"], dtype=np.float64)
        for p in r["pairs"]:
            if use_agree_only:
                if not p["agree"]: continue
                lab = p["label"]
            else:
                lab = p["ctrl_label"]
            if lab == 0: continue
            X.append(F[p["i"]] - F[p["j"]]); y.append(float(lab))
    X = np.asarray(X); y = np.asarray(y)
    w = np.linalg.solve(X.T @ X + RIDGE * np.eye(X.shape[1]), X.T @ y)
    return w


def _pair_accuracy(rows, w):
    correct = total = 0
    for r in rows:
        F = np.asarray(r["features"], dtype=np.float64)
        for p in r["pairs"]:
            if p["agree"]:
                total += 1
                s = float(w @ (F[p["i"]] - F[p["j"]]))
                pred = 1 if s > 0 else (-1 if s < 0 else 0)
                if pred == p["label"]: correct += 1
    return (correct / total) if total else 0.0, total


def main():
    lex = _lexicon(); t0 = time.perf_counter()
    calib_roots = []; seed = CALIB_ROOT_START
    while len(calib_roots) < CALIB_ROOTS and seed <= CALIB_ROOT_MAX:
        idx = len(calib_roots); plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            calib_roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(calib_roots) != CALIB_ROOTS:
        raise RuntimeError(f"insufficient VALUE107 calib roots {len(calib_roots)}")
    calib_rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_pairs, r) for r in calib_roots]):
            calib_rows.append(f.result())
    calib_rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in calib_rows) or len(calib_rows) != CALIB_ROOTS:
        raise RuntimeError("invalid VALUE107 calib root")
    train_rows = calib_rows[:TRAIN_ROOTS]; test_rows = calib_rows[TRAIN_ROOTS:]
    w_cand = _fit_rank(train_rows, True); w_ctrl = _fit_rank(train_rows, False)
    cand_acc, cand_pairs = _pair_accuracy(test_rows, w_cand)
    ctrl_acc, ctrl_pairs = _pair_accuracy(test_rows, w_ctrl)
    all_pairs = sum(len(r["pairs"]) for r in test_rows)
    coverage = float(cand_pairs / all_pairs) if all_pairs else 0.0
    eps = 1e-9
    f_transfer = float((cand_acc + eps) * (1.0 - ctrl_acc + eps) / ((1.0 - cand_acc + eps) * (ctrl_acc + eps)))
    _deltas = []
    for _r in test_rows:
        _ac, _nc = _pair_accuracy([_r], w_cand); _ab, _nb = _pair_accuracy([_r], w_ctrl)
        if _nc > 0:
            _deltas.append(float(_ac - _ab))
    acc_delta = float(statistics.fmean(_deltas)) if _deltas else 0.0
    acc_ci = _boot_ci(_deltas, BOOT_SEED) if _deltas else [0.0, 0.0]
    calibration = {
        "roots": CALIB_ROOTS, "train_roots": TRAIN_ROOTS, "test_roots": len(test_rows),
        "agree_pairs": int(cand_pairs), "all_pairs": int(all_pairs), "coverage": coverage,
        "candidate_accuracy": float(cand_acc), "control_accuracy": float(ctrl_acc),
        "accuracy_gain_pooled": float(cand_acc - ctrl_acc),
        "acc_delta_per_root_mean": acc_delta, "acc_delta_ci95": acc_ci,
        "transfer_f": f_transfer,
        "candidate_weights": [float(x) for x in w_cand], "control_weights": [float(x) for x in w_ctrl],
    }
    print(json.dumps({"stage": "calib", "candidate_accuracy": float(cand_acc), "control_accuracy": float(ctrl_acc), "coverage": coverage, "delta": acc_delta}), flush=True)
    roots = []; seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots); plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies), [float(x) for x in w_cand], [float(x) for x in w_ctrl]))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient VALUE107 roots {len(roots)}")
    rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_policy_root, r) for r in roots]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in rows) or len(rows) != ROOTS:
        raise RuntimeError("invalid VALUE107 policy root")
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
    if (tier0_pass and acc_delta > 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and reg_mean <= 0.0 and reg_q25_delta <= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or acc_ci[1] < 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0 or reg_ci[0] > 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-value107-tier01/v1", "experiment": "VALUE-107", "tier": "Tier 0 + Tier 1",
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
        "promote_rule": "Tier0 pass AND acc_delta mean > 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND regret_delta mean <= 0 AND lower_quartile_regret delta <= 0",
        "prune_rule": "Tier0 fail OR acc_delta CI upper < 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR regret_delta CI lower > 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
