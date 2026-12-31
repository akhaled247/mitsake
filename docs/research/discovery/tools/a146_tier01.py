"""A146 Tier 0/1 bounded screening (tiered protocol; fresh seeds)."""
from __future__ import annotations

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
from scrabble_engine.evaluate import equity  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_best_play,
    native_list_plays,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)
from scrabble_engine.value_conversion_model import post_reply_features  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A146_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a146_blankless_weights.json"

CENSUS_START = 1615000001
CENSUS_GAMES = 1000
STREAM_BASE = 1615100001
TRIGGER_MIN = 20
CALIB_START = 1615200001
CALIB_GAMES = 120
SCAN_START = 1615300001
SCAN_MAX = 1615308000
POLICY_ROOTS = 60
SEL_START = 1615400001
SEL_WORLDS = 12
EVAL_START = 1615500001
EVAL_WORLDS = 16
AGENT_START = 1615600001
BOOT_SEED = 1615700001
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


def _preselected_root(lex, seed, rng):
    actor = rng.randrange(2)
    own_turn = 2 + rng.randrange(6)
    game = Game.new(lex, seed=seed)
    own_seen = 0
    while not game.over:
        view = game.public_view()
        if int(view.player) == actor:
            own_seen += 1
            if own_seen == own_turn:
                return view, actor, own_turn
        game.apply(static_equity_continuation(game))
    return None, actor, own_turn


def _support_feasible(view):
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if not support:
        return support, []
    floor = int(support[0].score)
    return support, [i for i, m in enumerate(support) if int(m.score) >= floor]


def _has_blankless(view):
    return any(
        m.kind == "play" and len(m.placements) == 7
        and not any(p.is_blank for p in m.placements)
        for m in native_list_plays(view.board, view.rack, view.lexicon)
    )


def _census_chunk(task):
    start_index, count = task
    lex = _lexicon()
    counts = {"unreached": 0, "bag_lt20": 0, "no_blankless": 0,
              "no_two_feasible": 0, "opportunity": 0}
    for offset in range(count):
        i = start_index + offset
        seed = CENSUS_START + i
        rng = random.Random(STREAM_BASE + i)
        view, _actor, _turn = _preselected_root(lex, seed, rng)
        if view is None:
            counts["unreached"] += 1
            continue
        if int(view.bag_count) < 20:
            counts["bag_lt20"] += 1
            continue
        if not _has_blankless(view):
            counts["no_blankless"] += 1
            continue
        _support, eligible = _support_feasible(view)
        if len(eligible) < 2:
            counts["no_two_feasible"] += 1
            continue
        counts["opportunity"] += 1
    return counts


def _collect_chunk(task):
    """Full static games; label = any bingo on actor's next two own moves."""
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
                f, b = post_reply_features(view, game.history)
                feat = [float(v) for v in f]
                base_feat = [float(v) for v in b]
            chosen = static_equity_continuation(game)
            seq[a].append({
                "bingo": 1.0 if (len(chosen.placements) == 7 and not any(p.is_blank for p in chosen.placements)) else 0.0,
                "features": feat, "base_features": base_feat,
            })
            game.apply(chosen)
            plies += 1
            if plies > 180:
                raise RuntimeError("A146 plies")
        for a in (0, 1):
            for k in range(len(seq[a]) - 2):
                entry = seq[a][k]
                if entry["features"] is None:
                    continue
                target = 1.0 if (seq[a][k + 1]["bingo"] > 0 or seq[a][k + 2]["bingo"] > 0) else 0.0
                rows.append({"game_seed": int(seed),
                             "features": entry["features"],
                             "base": entry["base_features"],
                             "label": float(target)})
    return rows


def _scan_chunk(task):
    start, count = task
    lex = _lexicon()
    found = []
    for seed in range(start, start + count):
        rng = random.Random(seed)
        view, _actor, _turn = _preselected_root(lex, seed, rng)
        if view is None or int(view.bag_count) < 20:
            continue
        if not _has_blankless(view):
            continue
        _support, eligible = _support_feasible(view)
        if len(eligible) < 2:
            continue
        found.append(int(seed))
    return found


def _policy_task(args):
    root_index, seed = args
    lex = _lexicon()
    rng = random.Random(seed)
    view, actor, _turn = _preselected_root(lex, seed, rng)
    if view is None:
        return {"root_index": root_index, "invalid": True}
    support, eligible = _support_feasible(view)
    if len(eligible) < 2:
        return {"root_index": root_index, "invalid": True}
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
            feat, _ = post_reply_features(pv, g.history)
            pred = float(w @ np.asarray(feat, dtype=np.float64))
            acc += pred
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
                    if len(mv.placements) == 7 and not any(p.is_blank for p in mv.placements):
                        low += 1.0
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
        "blanklessconv_candidate": lowcounts[ci], "blanklessconv_control": lowcounts[bi],
        "blanklessconv_native": lowcounts[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "mp_candidate_minus_native": mps[ci] - mps[ni],
        "blanklessconv_delta_candidate_minus_control": lowcounts[ci] - lowcounts[bi],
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
    counts = {"unreached": 0, "bag_lt20": 0, "no_blankless": 0,
              "no_two_feasible": 0, "opportunity": 0}
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(i, 100) for i in range(0, CENSUS_GAMES, 100)]
        for fut in as_completed([pool.submit(_census_chunk, c) for c in chunks]):
            c = fut.result()
            for k in counts:
                counts[k] += int(c[k])
    tier0 = {
        "games": CENSUS_GAMES, "status_counts": counts,
        "opportunity_count": int(counts["opportunity"]),
        "opportunity_rate": counts["opportunity"] / CENSUS_GAMES,
        "trigger_min": TRIGGER_MIN,
        "trigger_passed": bool(counts["opportunity"] >= TRIGGER_MIN),
        "pass": bool(counts["opportunity"] >= TRIGGER_MIN),
    }
    if not tier0["trigger_passed"]:
        result = {
            "schema": "mitsake-a146-tier01/v1", "experiment": "A146",
            "tier": "Tier 0", "decision": "blocked_tier0_opportunity_infeasible",
            "tier0": tier0,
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
    y = np.asarray([r["label"] for r in rows])
    groups = {}
    for i, r in enumerate(rows):
        g = int(r["game_seed"])
        groups.setdefault(g, [[], []])
        groups[g][0].append(float((float(X[i] @ w) - y[i]) ** 2))
        groups[g][1].append(float((float(Xb[i] @ wb) - y[i]) ** 2))
    seeds_sorted = sorted(groups)
    cg = np.asarray([np.mean(groups[s][0]) for s in seeds_sorted])
    bg = np.asarray([np.mean(groups[s][1]) for s in seeds_sorted])
    delta = cg - bg
    brier_delta = float(delta.mean())
    brier_ci = _boot_ci(list(delta), BOOT_SEED)
    calib = {
        "games": len(seeds_sorted), "rows": len(rows),
        "brier_candidate": float(np.mean((X @ w - y) ** 2)),
        "brier_control": float(np.mean((Xb @ wb - y) ** 2)),
        "brier_delta_per_game_mean": brier_delta,
        "brier_delta_ci95": brier_ci,
    }

    found = []
    scan = SCAN_START
    while len(found) < POLICY_ROOTS and scan <= SCAN_MAX:
        batch_end = min(SCAN_MAX, scan + 8 * 250 - 1)
        chunks = [(s, min(250, SCAN_MAX - s + 1)) for s in range(scan, batch_end + 1, 250)]
        got = []
        with ProcessPoolExecutor(max_workers=8) as pool:
            for fut in as_completed([pool.submit(_scan_chunk, c) for c in chunks]):
                got.extend(fut.result())
        got.sort()
        for s in got:
            if len(found) < POLICY_ROOTS:
                found.append((len(found), int(s)))
        scan = batch_end + 1
    if len(found) < POLICY_ROOTS:
        result = {
            "schema": "mitsake-a146-tier01/v1", "experiment": "A146",
            "tier": "Tier 0 + Tier 1 (calibration)", "decision": "blocked_tier1_insufficient_blankless_roots",
            "tier0": tier0, "calibration": calib,
            "policy_roots_found": len(found),
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    prows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_policy_task, r) for r in found]):
            prows.append(fut.result())
    prows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in prows):
        raise RuntimeError("invalid A146 policy root")
    switches = int(sum(r["switched_vs_native"] for r in prows))
    select_mean = float(statistics.fmean(r["select_ms"] for r in prows))
    slow = int(sum(1 for r in prows if r["select_ms"] > MAX_SELECT_MS))
    ds_n = [float(r["spread_candidate_minus_native"]) for r in prows]
    ds_c = [float(r["spread_candidate_minus_control"]) for r in prows]
    dmp = [float(r["mp_candidate_minus_native"]) for r in prows]
    dlow = [float(r["blanklessconv_delta_candidate_minus_control"]) for r in prows]
    ds_n_ci = _boot_ci(ds_n, BOOT_SEED)
    ds_c_ci = _boot_ci(ds_c, BOOT_SEED + 1)
    dmp_ci = _boot_ci(dmp, BOOT_SEED + 2)
    dlow_ci = _boot_ci(dlow, BOOT_SEED + 3)
    spread_n_mean = float(statistics.fmean(ds_n))
    spread_c_mean = float(statistics.fmean(ds_c))
    mp_mean = float(statistics.fmean(dmp))
    low_mean = float(statistics.fmean(dlow))
    q25_delta = float(np.percentile([r["blanklessconv_candidate"] for r in prows], 25)
                      - np.percentile([r["blanklessconv_control"] for r in prows], 25))
    tier0_pass = bool(
        switches / len(prows) >= 0.01
        and select_mean <= MAX_SELECT_MEAN_MS
        and slow / len(prows) <= MAX_SLOW_FRACTION
    )
    if not tier0_pass:
        decision = "blocked_tier0"
    elif (brier_delta < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
          and mp_mean > 0.0 and low_mean >= 0.0 and q25_delta >= 0.0):
        decision = "promote_tier2"
    elif (brier_ci[0] > 0.0 or ds_n_ci[1] < MEME_SPREAD or ds_c_ci[1] < 0.0
          or dmp_ci[1] < 0.0 or dlow_ci[1] < 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    result = {
        "schema": "mitsake-a146-tier01/v1", "experiment": "A146",
        "tier": "Tier 0 + Tier 1", "decision": decision,
        "tier0": {
            **tier0,
            "policy_roots": len(prows),
            "root_seed_min": prows[0]["game_seed"], "root_seed_max": prows[-1]["game_seed"],
            "activation_rate": 1.0,
            "switches_vs_native": switches,
            "switch_rate_vs_native": switches / len(prows),
            "select_ms_mean": select_mean,
            "select_ms_max": float(max(r["select_ms"] for r in prows)),
            "slow_roots_gt_4500ms": slow,
            "slow_fraction": slow / len(prows),
            "pass": bool(tier0["trigger_passed"] and tier0_pass),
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
        "blanklessconv_candidate": float(statistics.fmean(r["blanklessconv_candidate"] for r in prows)),
        "blanklessconv_control": float(statistics.fmean(r["blanklessconv_control"] for r in prows)),
        "blanklessconv_delta_candidate_minus_control": low_mean,
        "blanklessconv_delta_ci95": dlow_ci,
        "blanklessconv_q25_candidate": float(np.percentile([r["blanklessconv_candidate"] for r in prows], 25)),
        "blanklessconv_q25_control": float(np.percentile([r["blanklessconv_control"] for r in prows], 25)),
        "blanklessconv_q25_delta": q25_delta,
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND brier_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND blanklessconv_delta mean >= 0 AND lower_quartile_next2 delta >= 0",
        "prune_rule": "Tier0 fail OR brier_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR blanklessconv_delta CI upper < 0",
        "rows": prows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
