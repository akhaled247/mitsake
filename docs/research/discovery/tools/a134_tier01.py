"""A134 Tier 0/1 bounded screening (tiered protocol; fresh seeds)."""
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
RESULT_PATH = DISCOVERY / "A134_TIER01_RESULTS_2026-12-29.json"
WEIGHTS_PATH = ROOT / "mitsake" / "scrabble_engine" / "a134_cross_weights.json"

ROOT_START = 1555000001
ROOT_MAX = 1555000300
ROOTS = 120
SEL_START = 1555100001
SEL_WORLDS = 12
EVAL_START = 1555200001
EVAL_WORLDS = 16
AGENT_START = 1555300001
BOOT_SEED = 1555400001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RECOVERY_PENALTY = 3.0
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


def _cut_value(view):
    grid = view.board.grid
    count = 0
    for r in range(2, 13):
        for c in range(2, 13):
            if grid[r][c] is not None:
                continue
            for dr, dc in ((0, 1), (1, 0)):
                r2, c2 = r + dr, c + dc
                if not (0 <= r2 < 15 and 0 <= c2 < 15) or grid[r2][c2] is not None:
                    continue
                occ1 = sum(grid[r + rr][c + cc] is not None for rr, cc in ((1,0),(-1,0),(0,1),(0,-1)))
                occ2 = sum(grid[r2 + rr][c2 + cc] is not None for rr, cc in ((1,0),(-1,0),(0,1),(0,-1)))
                if occ1 >= 2 and occ2 >= 2:
                    count += 1
    return count / 10.0


def _task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    actor = int(view.player)
    w = np.asarray(json.loads(WEIGHTS_PATH.read_text(encoding="utf-8"))["weights"], dtype=np.float64)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in range(len(support))}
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
            fv_list = [float(v) for v in feat] + [_cut_value(pv)]
            pred = float(w @ np.asarray(fv_list, dtype=np.float64))
            acc += eqs[i] + pred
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
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        plies = PREFIX_PLIES[len(roots) % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((len(roots), int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-a134-tier01/v1", "experiment": "A134",
            "tier": "Tier 0", "status": "blocked_insufficient_roots",
            "decision": "blocked",
            "tier0": {"valid_roots": len(roots), "required_roots": ROOTS,
                      "scanned_seeds": int(seed - ROOT_START)},
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_task, r) for r in roots]):
            rows.append(fut.result())
    rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in rows):
        raise RuntimeError("invalid A134 Tier1 root")
    switches = int(sum(r["switched_vs_native"] for r in rows))
    select_mean = float(statistics.fmean(r["select_ms"] for r in rows))
    slow = int(sum(1 for r in rows if r["select_ms"] > MAX_SELECT_MS))
    slow_frac = slow / len(rows)
    tier0_pass = bool(
        switches / len(rows) >= 0.01
        and select_mean <= MAX_SELECT_MEAN_MS
        and slow_frac <= MAX_SLOW_FRACTION
    )
    ds_n = [float(r["spread_candidate_minus_native"]) for r in rows]
    ds_c = [float(r["spread_candidate_minus_control"]) for r in rows]
    dmp = [float(r["mp_candidate_minus_native"]) for r in rows]
    dlow = [float(r["next2points_delta_candidate_minus_control"]) for r in rows]
    ds_n_ci = _boot_ci(ds_n, BOOT_SEED)
    ds_c_ci = _boot_ci(ds_c, BOOT_SEED + 1)
    dlow_ci = _boot_ci(dlow, BOOT_SEED + 2)
    spread_n_mean = float(statistics.fmean(ds_n))
    spread_c_mean = float(statistics.fmean(ds_c))
    low_mean = float(statistics.fmean(dlow))
    mp_mean = float(statistics.fmean(dmp))
    dmp_ci = _boot_ci(dmp, BOOT_SEED + 3)
    q25_delta = float(np.percentile([r["next2points_candidate"] for r in rows], 25) - np.percentile([r["next2points_control"] for r in rows], 25))
    if not tier0_pass:
        decision = "blocked_tier0"
    elif spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0 and mp_mean > 0.0 and low_mean >= 0.0 and q25_delta >= 0.0:
        decision = "promote_tier2"
    elif ds_n_ci[1] < MEME_SPREAD or ds_c_ci[1] < 0.0 or dmp_ci[1] < 0.0 or dlow_ci[1] < 0.0:
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    result = {
        "schema": "mitsake-a134-tier01/v1", "experiment": "A134",
        "tier": "Tier 0 + Tier 1", "decision": decision,
        "tier0": {
            "valid_roots": len(rows), "required_roots": ROOTS,
            "activation_rate": 1.0,
            "switches_vs_native": switches,
            "switch_rate_vs_native": switches / len(rows),
            "select_ms_mean": select_mean,
            "select_ms_max": float(max(r["select_ms"] for r in rows)),
            "slow_roots_gt_4500ms": slow,
            "slow_fraction": slow_frac,
            "pass": tier0_pass,
        },
        "roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in rows)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in rows)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in rows)),
        "delta_spread_candidate_minus_native": spread_n_mean,
        "delta_spread_native_ci95": ds_n_ci,
        "delta_spread_candidate_minus_control": spread_c_mean,
        "delta_spread_control_ci95": ds_c_ci,
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
        "delta_mp_candidate_minus_native": mp_mean,
        "delta_mp_ci95": dmp_ci,
        "next2points_candidate": float(statistics.fmean(r["next2points_candidate"] for r in rows)),
        "next2points_control": float(statistics.fmean(r["next2points_control"] for r in rows)),
        "next2points_delta_candidate_minus_control": low_mean,
        "next2points_delta_ci95": dlow_ci,
        "next2points_q25_candidate": float(np.percentile([r["next2points_candidate"] for r in rows], 25)),
        "next2points_q25_control": float(np.percentile([r["next2points_control"] for r in rows], 25)),
        "next2points_q25_delta": float(q25_delta),
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND next2points_delta mean >= 0 AND lower_quartile_next2 delta >= 0",
        "prune_rule": "Tier0 fail OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR next2points_delta CI upper < 0",
        "rows": rows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
