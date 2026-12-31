"""A172 Tier 0/1 bounded screening (tiered protocol; fresh seeds)."""
from __future__ import annotations

import json
import math
import random
from collections import Counter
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
from scrabble_engine.board import PREMIUMS  # noqa: E402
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
RESULT_PATH = DISCOVERY / "A172_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a172_volatility_weights.json"

ROOT_START = 1755000001
ROOT_MAX = 1755000300
REQUIRED_ROOTS = 120
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
CALIB_START = 1755100001
CALIB_GAMES = 120
SEL_START = 1755200001
SEL_WORLDS = 12
EVAL_START = 1755300001
EVAL_WORLDS = 16
AGENT_START = 1755400001
BOOT_SEED = 1755500001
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


Z80 = 1.2815515655446004
ABS_TO_SIGMA = 1.0 / 0.7978845608028654
HIGH_TILES = frozenset("QZJXK")
VOWELS = frozenset("AEIOU")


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
    """Full static games; rows carry margin/future_delta/target and features."""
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
            if len(game.history) >= 2 and len(game.bag) >= 8:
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


def _policy_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    view = _root_from_seed(lex, seed, plies)
    if view is None:
        return {"root_index": root_index, "invalid": True}
    support, eligible = _support_feasible(view)
    actor = int(view.player)
    payload = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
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
            margin = float(int(pv.scores[actor]) - int(pv.scores[1 - actor]))
            _m2, base, ctrl, cand = _state_features(pv, g.history)
            mean_delta, sig_c, _ = _sigma_from_weights(payload, base, ctrl, cand)
            acc += _win_prob(margin, mean_delta, sig_c)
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
            "schema": "mitsake-a172-tier01/v1", "experiment": "A172",
            "tier": "Tier 0", "decision": "blocked_tier0_insufficient_roots",
            "tier0": {"valid_roots": len(roots), "required_roots": REQUIRED_ROOTS,
                      "root_band": [ROOT_START, ROOT_MAX], "pass": False},
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return

    wdata = json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))
    payload = wdata
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
        for fut in as_completed([pool.submit(_collect_chunk, c) for c in chunks]):
            rows.extend(fut.result())
    groups = {}
    cov_c_all = cov_b_all = 0.0
    for r in rows:
        mean_delta, sig_c, sig_b = _sigma_from_weights(payload, r["base"], r["ctrl"], r["cand"])
        d = float(r["future_delta"])
        hit_c = 1.0 if abs(d - mean_delta) <= Z80 * sig_c else 0.0
        hit_b = 1.0 if abs(d - mean_delta) <= Z80 * sig_b else 0.0
        cov_c_all += hit_c; cov_b_all += hit_b
        g = int(r["game_seed"])
        groups.setdefault(g, [[], []])
        groups[g][0].append(hit_c); groups[g][1].append(hit_b)
    seeds_sorted = sorted(groups)
    err_c = np.asarray([abs(float(np.mean(groups[s][0])) - 0.80) for s in seeds_sorted])
    err_b = np.asarray([abs(float(np.mean(groups[s][1])) - 0.80) for s in seeds_sorted])
    delta = err_c - err_b
    coverr_delta = float(delta.mean())
    coverr_ci = _boot_ci(list(delta), BOOT_SEED)
    n_rows = max(1, len(rows))
    calib = {
        "games": len(seeds_sorted), "rows": len(rows),
        "coverage_candidate": cov_c_all / n_rows,
        "coverage_control": cov_b_all / n_rows,
        "coverr_candidate": abs(cov_c_all / n_rows - 0.80),
        "coverr_control": abs(cov_b_all / n_rows - 0.80),
        "coverr_delta_per_game_mean": coverr_delta,
        "coverr_delta_ci95": coverr_ci,
    }

    prows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_policy_task, r) for r in roots]):
            prows.append(fut.result())
    prows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in prows):
        raise RuntimeError("invalid A172 Tier1 root")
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
    elif (coverr_delta < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
          and mp_mean > 0.0 and low_mean >= 0.0 and q25_delta >= 0.0):
        decision = "promote_tier2"
    elif (coverr_ci[0] > 0.0 or ds_n_ci[1] < MEME_SPREAD or ds_c_ci[1] < 0.0
          or dmp_ci[1] < 0.0 or dlow_ci[1] < 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    result = {
        "schema": "mitsake-a172-tier01/v1", "experiment": "A172",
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
        "promote_rule": "Tier0 pass AND coverr_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND next2points_delta mean >= 0 AND lower_quartile_next2 delta >= 0",
        "prune_rule": "Tier0 fail OR coverr_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR next2points_delta CI upper < 0",
        "rows": prows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
