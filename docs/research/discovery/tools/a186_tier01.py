"""A186 Tier 0/1 bounded screening (tiered protocol; fresh seeds)."""
from __future__ import annotations

import json
from collections import Counter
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
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_best_play,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A186_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a186_vowels_weights.json"

ROOT_START = 1808000001
ROOT_MAX = 1808000300
REQUIRED_ROOTS = 120
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
CALIB_START = 1808100001
CALIB_GAMES = 120
SEL_START = 1808200001
SEL_WORLDS = 12
EVAL_START = 1808300001
EVAL_WORLDS = 16
AGENT_START = 1808400001
BOOT_SEED = 1808500001
MEME_SPREAD = 2.0
MAX_SELECT_MEAN_MS = 2000.0
MAX_SELECT_MS = 4500.0
MAX_SLOW_FRACTION = 0.05


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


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


def _mp(x):
    return 1.0 if x > 0 else (0.5 if x == 0 else 0.0)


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
    v = float(sum(counts.get(vv, 0) for vv in "AEIOU")) / 7.0
    c = float(sum(counts.get(ch, 0) for ch in CONSONANTS)) / 7.0
    s_count = float(counts.get("S", 0)) / 7.0
    blank_count = float(counts.get("?", 0))
    feats.extend([v, c, v * c, v * s_count, v * blank_count])
    return feats


def _support_feasible(view):
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if not support:
        return support, []
    floor = int(support[0].score)
    return support, [i for i, m in enumerate(support) if int(m.score) >= floor]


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
    _support, eligible = _support_feasible(view)
    if len(eligible) < 2:
        return None
    return view


def _collect_chunk(task):
    """Full static games; target = next own static-policy move score."""
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        seq = {0: [], 1: []}
        plies = 0
        while not game.over:
            view = game.public_view()
            a = int(view.player)
            feat = None
            base_feat = None
            if len(game.history) >= 2 and len(game.bag) >= 8:
                _f, _b = post_reply_features(view, game.history)
                feat = _vowel_collapsed_features(view.rack)
                base_feat = _tile_features(view.rack)
            chosen = static_equity_continuation(game)
            seq[a].append({"move_score": int(chosen.score),
                           "features": feat, "base_features": base_feat})
            game.apply(chosen)
            plies += 1
            if plies > 180:
                raise RuntimeError("A186 plies")
        for a in (0, 1):
            for k in range(len(seq[a]) - 1):
                entry = seq[a][k]
                if entry["features"] is None:
                    continue
                rows.append({"game_seed": int(seed),
                             "features": entry["features"],
                             "base": entry["base_features"],
                             "recovery": float(seq[a][k + 1]["move_score"])})
    return rows


def _policy_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    view = _root_from_seed(lex, seed, plies)
    if view is None:
        return {"root_index": root_index, "invalid": True}
    support, eligible = _support_feasible(view)
    actor = int(view.player)
    w = np.asarray(json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))["weights"], dtype=np.float64)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    t_sel = time.perf_counter()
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
            acc += eqs[i] + float(w @ np.asarray(_vowel_collapsed_features(pv.rack), dtype=np.float64))
        vals[i] = acc / SEL_WORLDS
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    select_ms = (time.perf_counter() - t_sel) * 1000.0
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    spreads, mps, lowcounts = {}, {}, {}
    for i in sorted({ci, bi, ni}):
        ss, ls = [], []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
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
        mps[i] = float(statistics.fmean([_mp(x) for x in ss]))
        lowcounts[i] = float(statistics.fmean(ls))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi],
        "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "next2points_candidate": lowcounts[ci], "next2points_control": lowcounts[bi],
        "next2points_native": lowcounts[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "mp_candidate_minus_native": mps[ci] - mps[ni],
        "next2points_delta_candidate_minus_control": lowcounts[ci] - lowcounts[bi],
        "switched_vs_native": bool(ci != ni),
        "select_ms": float(select_ms),
    }


def _boot_ci(vals, seed):
    arr = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    lo, hi = np.percentile(arr[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def main():
    t0 = time.perf_counter()
    lex = _lexicon()
    roots = []
    seed = ROOT_START
    while len(roots) < REQUIRED_ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) < REQUIRED_ROOTS:
        result = {
            "schema": "mitsake-a186-tier01/v1", "experiment": "A186",
            "tier": "Tier 0", "decision": "blocked_tier0_insufficient_roots",
            "tier0": {"valid_roots": len(roots), "required_roots": REQUIRED_ROOTS,
                      "root_band": [ROOT_START, ROOT_MAX], "pass": False},
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return

    wdata = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    w = np.asarray(wdata["weights"], dtype=np.float64)
    wb = np.asarray(wdata["base_weights"], dtype=np.float64)
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
        for fut in as_completed([pool.submit(_collect_chunk, c) for c in chunks]):
            rows.extend(fut.result())
    X = np.asarray([r["features"] for r in rows])
    Xb = np.asarray([r["base"] for r in rows])
    y = np.asarray([r["recovery"] for r in rows])
    pred_c_all = X @ w
    pred_b_all = Xb @ wb
    def _rank_err(pred, actual, rng, npairs):
        n = len(pred)
        if n < 2:
            return 0.0
        ii = rng.integers(0, n, size=npairs)
        jj = rng.integers(0, n, size=npairs)
        mask = ii != jj
        ii, jj = ii[mask], jj[mask]
        da = actual[ii] - actual[jj]
        mask2 = da != 0
        if not np.any(mask2):
            return 0.0
        dp = pred[ii][mask2] - pred[jj][mask2]
        da = da[mask2]
        return float(np.mean(dp * da < 0.0))
    _rng_pool = np.random.default_rng(1808000001)
    pooled_c = _rank_err(pred_c_all, y, _rng_pool, 8192)
    _rng_pool2 = np.random.default_rng(1808000001)
    pooled_b = _rank_err(pred_b_all, y, _rng_pool2, 8192)
    _by_game = {}
    for _idx_r, _r in enumerate(rows):
        _by_game.setdefault(int(_r["game_seed"]), []).append(_idx_r)
    _deltas = []
    for _gi, _g in enumerate(sorted(_by_game)):
        _idxs = _by_game[_g]
        if len(_idxs) < 2:
            continue
        _rng_g = np.random.default_rng(BOOT_SEED + _gi)
        _ec = _rank_err(pred_c_all[_idxs], y[_idxs], _rng_g, 256)
        _rng_g2 = np.random.default_rng(BOOT_SEED + _gi)
        _eb = _rank_err(pred_b_all[_idxs], y[_idxs], _rng_g2, 256)
        _deltas.append(_ec - _eb)
    if _deltas:
        mae_delta = float(np.mean(_deltas))
        mae_ci = _boot_ci(_deltas, BOOT_SEED)
    else:
        mae_delta = 0.0; mae_ci = [0.0, 0.0]
    calib = {
        "games": len(_deltas), "rows": len(rows),
        "ranking_error_candidate": pooled_c, "ranking_error_control": pooled_b,
        "mae_candidate": float(np.mean(np.abs(pred_c_all - y))),
        "mae_control": float(np.mean(np.abs(pred_b_all - y))),
        "mae_delta_per_game_mean": mae_delta,
        "mae_delta_ci95": mae_ci,
    }

    prows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_policy_task, r) for r in roots]):
            prows.append(fut.result())
    prows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in prows):
        raise RuntimeError("invalid A186 Tier1 root")
    switches = int(sum(r["switched_vs_native"] for r in prows))
    select_mean = float(statistics.fmean(r["select_ms"] for r in prows))
    slow = int(sum(1 for r in prows if r["select_ms"] > MAX_SELECT_MS))
    ds_n = [float(r["spread_candidate_minus_native"]) for r in prows]
    ds_c = [float(r["spread_candidate_minus_control"]) for r in prows]
    dmp = [float(r["mp_candidate_minus_native"]) for r in prows]
    dlow = [float(r["next2points_delta_candidate_minus_control"]) for r in prows]
    ds_n_ci = _boot_ci(ds_n, BOOT_SEED)
    ds_c_ci = _boot_ci(ds_c, BOOT_SEED + 1)
    dmp_ci = _boot_ci(dmp, BOOT_SEED + 2)
    dlow_ci = _boot_ci(dlow, BOOT_SEED + 3)
    spread_n_mean = float(statistics.fmean(ds_n))
    spread_c_mean = float(statistics.fmean(ds_c))
    mp_mean = float(statistics.fmean(dmp))
    low_mean = float(statistics.fmean(dlow))
    q25_delta = float(np.percentile([r["next2points_candidate"] for r in prows], 25)
                      - np.percentile([r["next2points_control"] for r in prows], 25))
    tier0_pass = bool(
        switches / len(prows) >= 0.01
        and select_mean <= MAX_SELECT_MEAN_MS
        and slow / len(prows) <= MAX_SLOW_FRACTION
    )
    if not tier0_pass:
        decision = "blocked_tier0"
    elif (mae_delta < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
          and mp_mean > 0.0 and low_mean >= 0.0 and q25_delta >= 0.0):
        decision = "promote_tier2"
    elif (mae_ci[0] > 0.0 or ds_n_ci[1] < MEME_SPREAD or ds_c_ci[1] < 0.0
          or dmp_ci[1] < 0.0 or dlow_ci[1] < 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    result = {
        "schema": "mitsake-a186-tier01/v1", "experiment": "A186",
        "tier": "Tier 0 + Tier 1", "decision": decision,
        "tier0": {
            "valid_roots": len(prows), "required_roots": REQUIRED_ROOTS,
            "root_seed_min": prows[0]["game_seed"], "root_seed_max": prows[-1]["game_seed"],
            "activation_rate": 1.0,
            "switches_vs_native": switches,
            "switch_rate_vs_native": switches / len(prows),
            "select_ms_mean": select_mean,
            "select_ms_max": float(max(r["select_ms"] for r in prows)),
            "slow_roots_gt_4500ms": slow,
            "slow_fraction": slow / len(prows),
            "pass": tier0_pass,
        },
        "calibration": calib,
        "policy_roots": len(prows),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in prows)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in prows)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in prows)),
        "delta_spread_candidate_minus_native": spread_n_mean,
        "delta_spread_native_ci95": ds_n_ci,
        "delta_spread_candidate_minus_control": spread_c_mean,
        "delta_spread_control_ci95": ds_c_ci,
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in prows)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in prows)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in prows)),
        "delta_mp_candidate_minus_native": mp_mean,
        "delta_mp_ci95": dmp_ci,
        "next2points_candidate": float(statistics.fmean(r["next2points_candidate"] for r in prows)),
        "next2points_control": float(statistics.fmean(r["next2points_control"] for r in prows)),
        "next2points_delta_candidate_minus_control": low_mean,
        "next2points_delta_ci95": dlow_ci,
        "next2points_q25_candidate": float(np.percentile([r["next2points_candidate"] for r in prows], 25)),
        "next2points_q25_control": float(np.percentile([r["next2points_control"] for r in prows], 25)),
        "next2points_q25_delta": q25_delta,
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND mae_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND next2points_delta mean >= 0 AND lower_quartile_next2 delta >= 0",
        "prune_rule": "Tier0 fail OR mae_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR next2points_delta CI upper < 0",
        "rows": prows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
