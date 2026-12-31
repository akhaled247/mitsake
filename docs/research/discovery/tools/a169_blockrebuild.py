"""A169 bingo aftermath penalty direct one-reply net selector."""
from __future__ import annotations
import argparse, json, sys, statistics, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.board import PREMIUMS
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.klv2_reader import ensure_rust_klv2
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_max_play_score, native_rank_search_candidates
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation

D = ROOT / "docs" / "research" / "discovery"
RESULT = D / "A169_HOLDOUT_RESULTS_2026-12-28.json"
ROOT_START = 9910200001; ROOT_MAX = 9910200240; ROOTS = 60
SEL_START = 9910300001; SEL_WORLDS = 12
EVAL_START = 9910400001; EVAL_WORLDS = 16
AGENT_START = 9910500001; BOOT = 9910600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)

def _lex():
    l = get_cached_lexicon(str(default_lexicon_path())); _ensure_trie(l); ensure_rust_klv2(l.name); return l

def _champ(seed):
    return SearchAgent(seed=seed, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0, exact_endgame=True, exact_endgame_tile_threshold=6, candidate_pool="equity", reply_eval="max_score", rollout_utility="legacy", reject_score_sacrifice_override=True, total_decision_deadline_ms=5000.0, search_decision_deadline_reserve_ms=250.0, search_cooperative_movegen_deadline=True)

def _key(m):
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))

def _root(lex, seed, plies):
    g = Game.new(lex, seed=seed)
    for _ in range(plies):
        if g.over: return None
        g.apply(static_equity_continuation(g))
    if g.over: return None
    v = g.public_view()
    if v.bag_count < 20 or v.opponent_rack_size <= 0: return None
    sup = [m for m in native_rank_search_candidates(v, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(sup) < 2 or len([m for m in sup if int(m.score) >= int(sup[0].score)]) < 2: return None
    return v, sup

def _task(args):
    ri, seed, plies = args
    lex = _lex(); made = _root(lex, seed, plies)
    if made is None: return {"root_index": ri, "invalid": True}
    v, sup = made; actor = int(v.player); floor = int(sup[0].score)
    eligible = [i for i, m in enumerate(sup) if int(m.score) >= floor]
    eqs = {i: float(equity(v.board, v.rack, sup[i], lexicon_name=v.lexicon.name)) for i in range(len(sup))}
    net_vals = {i: 0.0 for i in eligible}
    selseeds = [SEL_START + ri * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    for i in eligible:
        nets_sel = []
        for ws in selseeds:
            g = make_public_world(v, ws); g.apply(sup[i])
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
    native = _champ(AGENT_START + ri).choose(v)
    ni = next((i for i, m in enumerate(sup) if _key(m) == _key(native)), None)
    if ni is None: raise RuntimeError("native outside support")
    evseeds = [EVAL_START + ri * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, ni}); spreads, mps, nets, opps = {}, {}, {}, {}
    for i in uniq:
        ss, rr, regs_e = [], [], []
        for ws in evseeds:
            g = make_public_world(v, ws); g.apply(sup[i])
            g2 = make_public_world(v, ws); g2.apply(sup[i]); sc = finish_terminal_world(g2)
            ss.append(float(sc[actor] - sc[1 - actor]))
        # eval net through reply on same world separately
        nets_i = []
        opp_i = []
        for ws in evseeds:
            g = make_public_world(v, ws); g.apply(sup[i])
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
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([1.0 if x > 0 else 0.5 if x == 0 else 0.0 for x in ss]))
        nets[i] = float(statistics.fmean(nets_i))
        opps[i] = float(statistics.fmean(opp_i))
    return {"root_index": ri, "game_seed": seed, "invalid": False,
            "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
            "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
            "net_candidate": nets[ci], "net_control": nets[bi], "net_native": nets[ni],
            "rival_candidate": opps[ci], "rival_control": opps[bi], "rival_native": opps[ni],
            "spread_candidate_minus_native": spreads[ci] - spreads[ni],
            "mp_candidate_minus_native": mps[ci] - mps[ni],
            "net_candidate_minus_control": nets[ci] - nets[bi],
            "rival_candidate_minus_control": opps[ci] - opps[bi],
            "switched_vs_native": ci != ni}

def _boot(vals, seed):
    a = np.asarray(vals); rng = np.random.default_rng(seed); idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5]); return [float(lo), float(hi)]

def main():
    lex = _lex(); t0 = time.perf_counter(); roots = []; seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        i = len(roots); plies = PREFIX_PLIES[i % len(PREFIX_PLIES)]
        if _root(lex, seed, plies) is not None: roots.append((i, seed, plies))
        seed += 1
    if len(roots) != ROOTS: raise RuntimeError(f"insufficient roots {len(roots)}")
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_task, r) for r in roots]): rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    cn = [r["spread_candidate_minus_native"] for r in rows]; mpd = [r["mp_candidate_minus_native"] for r in rows]; nd = [r["net_candidate_minus_control"] for r in rows]; rd = [r["rival_candidate_minus_control"] for r in rows]
    gates = {
        "net_followup_gt_control": bool(statistics.fmean(nd) > 0),
        "rival_access_lt_control": bool(statistics.fmean(rd) < 0),
        "spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in rows) > statistics.fmean(r["eval_spread_native"] for r in rows)),
        "spread_ci_lower_gt_0": bool(_boot(cn, BOOT)[0] > 0),
    }
    out = {"schema": "mitsake-a169-results/v1", "experiment": "A169", "status": "passed" if all(gates.values()) else "failed", "gates": gates, "holdout_roots": len(rows),
           "net_candidate": float(statistics.fmean(r["net_candidate"] for r in rows)), "net_control": float(statistics.fmean(r["net_control"] for r in rows)),
           "net_delta": float(statistics.fmean(nd)), "net_delta_ci95": _boot(nd, BOOT),
           "rival_candidate": float(statistics.fmean(r["rival_candidate"] for r in rows)), "rival_control": float(statistics.fmean(r["rival_control"] for r in rows)),
           "rival_delta": float(statistics.fmean(rd)), "rival_delta_ci95": _boot(rd, BOOT),
           "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in rows)),
           "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in rows)),
           "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in rows)),
           "spread_candidate_minus_native": float(statistics.fmean(cn)), "spread_ci95": _boot(cn, BOOT),
           "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
           "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
           "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
           "mp_candidate_minus_native": float(statistics.fmean(mpd)), "mp_ci95": _boot(mpd, BOOT),
           "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)), "rows": rows, "elapsed_seconds": round(time.perf_counter()-t0, 2)}
    RESULT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2), flush=True)

if __name__ == "__main__":
    main()
