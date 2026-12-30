"""A169 Tier 0/1 bounded screening (tiered protocol; fresh seeds)."""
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
    native_max_play_score,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A169_TIER01_RESULTS_2026-12-29.json"

ROOT_START = 1740000001
ROOT_MAX = 1740000300
REQUIRED_ROOTS = 120
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
SEL_START = 1740100001
SEL_WORLDS = 12
EVAL_START = 1740200001
EVAL_WORLDS = 16
AGENT_START = 1740300001
BOOT_SEED = 1740400001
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


def _net_through_reply(view, support_i, actor, ws):
    g = make_public_world(view, ws)
    before = list(g.scores)
    g.apply(support_i)
    adv1 = (g.scores[actor] - before[actor]) - (g.scores[1 - actor] - before[1 - actor])
    if g.over:
        return float(adv1)
    opp = g.public_view()
    reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
    if reply is None:
        reply = static_equity_continuation(g)
    before2 = list(g.scores)
    g.apply(reply)
    adv2 = (g.scores[actor] - before2[actor]) - (g.scores[1 - actor] - before2[1 - actor])
    return float(adv1 + adv2)


def _policy_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    view = _root_from_seed(lex, seed, plies)
    if view is None:
        return {"root_index": root_index, "invalid": True}
    support, eligible = _support_feasible(view)
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    t_sel = time.perf_counter()
    net_vals = {i: 0.0 for i in eligible}
    for i in eligible:
        nets_sel = []
        for ws in sel_seeds:
            g = make_public_world(view, ws); g.apply(support[i])
            if g.over:
                nets_sel.append(0.0); continue
            opp = g.public_view(); opp_avail = float(native_max_play_score(opp.board, opp.rack, opp.lexicon).max_score)
            rep = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if rep is None: rep = static_equity_continuation(g)
            g.apply(rep)
            if g.over:
                nets_sel.append(0.0 - opp_avail); continue
            av = g.public_view(); own_next = float(native_max_play_score(av.board, av.rack, av.lexicon).max_score)
            nets_sel.append(own_next - opp_avail)
        net_vals[i] = eqs[i] + 0.15 * float(statistics.fmean(nets_sel))
    ci = max(eligible, key=lambda i: (net_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    select_ms = (time.perf_counter() - t_sel) * 1000.0
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    spreads, mps, nets, opps = {}, {}, {}, {}
    for i in sorted({ci, bi, ni}):
        ss = []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            sc = finish_terminal_world(g)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([_mp(x) for x in ss]))
        nets_i = []
        opp_i = []
        for ws in eval_seeds:
            g = make_public_world(view, ws); g.apply(support[i])
            if g.over:
                nets_i.append(0.0); opp_i.append(0.0); continue
            opp = g.public_view(); opp_avail = float(native_max_play_score(opp.board, opp.rack, opp.lexicon).max_score)
            rep = native_best_play(opp.board, opp.rack, opp.lexicon).best
            if rep is None: rep = static_equity_continuation(g)
            g.apply(rep)
            if g.over:
                nets_i.append(0.0 - opp_avail); opp_i.append(opp_avail); continue
            av = g.public_view(); own_next = float(native_max_play_score(av.board, av.rack, av.lexicon).max_score)
            nets_i.append(own_next - opp_avail); opp_i.append(opp_avail)
        nets[i] = float(statistics.fmean(nets_i))
        opps[i] = float(statistics.fmean(opp_i))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi],
        "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "netfollow_candidate": nets[ci], "netfollow_control": nets[bi],
        "netfollow_native": nets[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "mp_candidate_minus_native": mps[ci] - mps[ni],
        "netfollow_delta_candidate_minus_control": nets[ci] - nets[bi],
        "rival_candidate": opps[ci], "rival_control": opps[bi], "rival_native": opps[ni],
        "rival_delta_candidate_minus_control": opps[ci] - opps[bi],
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
            "schema": "mitsake-a169-tier01/v1", "experiment": "A169",
            "tier": "Tier 0", "decision": "blocked_tier0_insufficient_roots",
            "tier0": {"valid_roots": len(roots), "required_roots": REQUIRED_ROOTS,
                      "root_band": [ROOT_START, ROOT_MAX], "pass": False},
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return

    prows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_policy_task, r) for r in roots]):
            prows.append(fut.result())
    prows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in prows):
        raise RuntimeError("invalid A169 Tier1 root")
    switches = int(sum(r["switched_vs_native"] for r in prows))
    select_mean = float(statistics.fmean(r["select_ms"] for r in prows))
    slow = int(sum(1 for r in prows if r["select_ms"] > MAX_SELECT_MS))
    ds_n = [float(r["spread_candidate_minus_native"]) for r in prows]
    ds_c = [float(r["spread_candidate_minus_control"]) for r in prows]
    dmp = [float(r["mp_candidate_minus_native"]) for r in prows]
    dnet = [float(r["netfollow_delta_candidate_minus_control"]) for r in prows]
    ds_n_ci = _boot_ci(ds_n, BOOT_SEED)
    ds_c_ci = _boot_ci(ds_c, BOOT_SEED + 1)
    dmp_ci = _boot_ci(dmp, BOOT_SEED + 2)
    dnet_ci = _boot_ci(dnet, BOOT_SEED + 3)
    drival = [float(r["rival_delta_candidate_minus_control"]) for r in prows]
    drival_ci = _boot_ci(drival, BOOT_SEED + 4)
    rival_mean = float(statistics.fmean(drival))
    rival_q25 = float(np.percentile([r["rival_candidate"] for r in prows], 25) - np.percentile([r["rival_control"] for r in prows], 25))
    spread_n_mean = float(statistics.fmean(ds_n))
    spread_c_mean = float(statistics.fmean(ds_c))
    mp_mean = float(statistics.fmean(dmp))
    net_mean = float(statistics.fmean(dnet))
    q25_delta = float(np.percentile([r["netfollow_candidate"] for r in prows], 25)
                      - np.percentile([r["netfollow_control"] for r in prows], 25))
    tier0_pass = bool(
        switches / len(prows) >= 0.01
        and select_mean <= MAX_SELECT_MEAN_MS
        and slow / len(prows) <= MAX_SLOW_FRACTION
    )
    if not tier0_pass:
        decision = "blocked_tier0"
    elif (spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
          and mp_mean > 0.0 and net_mean >= 0.0 and q25_delta >= 0.0 and rival_mean <= 0.0 and rival_q25 <= 0.0):
        decision = "promote_tier2"
    elif (ds_n_ci[1] < MEME_SPREAD or ds_c_ci[1] < 0.0
          or dmp_ci[1] < 0.0 or dnet_ci[1] < 0.0 or drival_ci[0] > 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    result = {
        "schema": "mitsake-a169-tier01/v1", "experiment": "A169",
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
        "netfollow_candidate": float(statistics.fmean(r["netfollow_candidate"] for r in prows)),
        "netfollow_control": float(statistics.fmean(r["netfollow_control"] for r in prows)),
        "netfollow_delta_candidate_minus_control": net_mean,
        "netfollow_delta_ci95": dnet_ci,
        "netfollow_q25_candidate": float(np.percentile([r["netfollow_candidate"] for r in prows], 25)),
        "netfollow_q25_control": float(np.percentile([r["netfollow_control"] for r in prows], 25)),
        "netfollow_q25_delta": q25_delta,
        "rival_candidate": float(statistics.fmean(r["rival_candidate"] for r in prows)),
        "rival_control": float(statistics.fmean(r["rival_control"] for r in prows)),
        "rival_delta_candidate_minus_control": rival_mean,
        "rival_delta_ci95": drival_ci,
        "rival_q25_delta": rival_q25,
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND netfollow_delta mean >= 0 AND lower_quartile_netfollow delta >= 0 AND rival_delta mean <= 0 AND lower_quartile_rival delta <= 0",
        "prune_rule": "Tier0 fail OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR netfollow_delta CI upper < 0 OR rival_delta CI lower > 0",
        "rows": prows,
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
