"""A156 bingo aftermath penalty direct one-reply net selector."""
from __future__ import annotations
import argparse, json, sys, statistics, time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake")); sys.path.insert(0, str(ROOT))
from scrabble_engine.agents import SearchAgent
from scrabble_engine.evaluate import equity
from scrabble_engine.game import Game
from scrabble_engine.moves import generate_exchanges
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.klv2_reader import ensure_rust_klv2
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation

D = ROOT / "docs" / "research" / "discovery"
RESULT = D / "A156_HOLDOUT_RESULTS_2026-12-28.json"
ROOT_START = 9780200001; ROOT_MAX = 9780200240; ROOTS = 60
SEL_START = 9780300001; SEL_WORLDS = 12
EVAL_START = 9780400001; EVAL_WORLDS = 16
AGENT_START = 9780500001; BOOT = 9780600001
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
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    exs = generate_exchanges(v.rack, v.bag_count) if int(v.bag_count) >= 7 else []
    ex_move = next((m for m in exs if len(m.exchange) == 7), None)
    margin = int(v.scores[actor] - v.scores[1 - actor])
    switched = bool(margin > 0 and v.board.tile_count() >= 30 and ex_move is not None)
    cand_action = ex_move if switched else sup[bi]
    native = _champ(AGENT_START + ri).choose(v)
    evseeds = [EVAL_START + ri * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    def _eval(act):
        sp, rr = [], []
        for ws in evseeds:
            g = make_public_world(v, ws); g.apply(act)
            if not g.over:
                opp = g.public_view(); rep = native_best_play(opp.board, opp.rack, opp.lexicon).best
                rr.append(float(rep.score if rep is not None else 0))
            else:
                rr.append(0.0)
            g2 = make_public_world(v, ws); g2.apply(act); sc = finish_terminal_world(g2)
            sp.append(float(sc[actor] - sc[1 - actor]))
        mp = [1.0 if x > 0 else 0.5 if x == 0 else 0.0 for x in sp]
        return float(statistics.fmean(sp)), float(statistics.fmean(mp)), float(statistics.fmean(rr))
    sc_sp, sc_mp, sc_rr = _eval(cand_action)
    ct_sp, ct_mp, ct_rr = _eval(sup[bi])
    nt_sp, nt_mp, nt_rr = _eval(native)
    return {"root_index": ri, "game_seed": seed, "invalid": False, "switched_exchange": switched, "fishing_root": False,
            "eval_spread_candidate": sc_sp, "eval_spread_control": ct_sp, "eval_spread_native": nt_sp,
            "eval_mp_candidate": sc_mp, "eval_mp_control": ct_mp, "eval_mp_native": nt_mp,
            "spread_candidate_minus_native": sc_sp - nt_sp, "spread_candidate_minus_control": sc_sp - ct_sp,
            "mp_candidate_minus_native": sc_mp - nt_mp,
            "reply_candidate": sc_rr, "reply_control": ct_rr, "reply_native": nt_rr}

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
    switched = [r for r in rows if r["switched_exchange"]]
    mpd = [r["mp_candidate_minus_native"] for r in rows]
    cn = [r["spread_candidate_minus_native"] for r in rows]
    gates = {
        "reply_scores_candidate_lower_than_control": bool(statistics.fmean(r["reply_candidate"] for r in rows) < statistics.fmean(r["reply_control"] for r in rows)),
        "mp_candidate_gt_native": bool(statistics.fmean(r["eval_mp_candidate"] for r in rows) > statistics.fmean(r["eval_mp_native"] for r in rows)),
    }
    out = {"schema": "mitsake-a156-results/v1", "experiment": "A156", "status": "passed" if all(gates.values()) else "failed", "gates": gates,
           "holdout_roots": len(rows), "switched_exchange_roots": len(switched),
           "reply_candidate": float(statistics.fmean(r["reply_candidate"] for r in rows)),
           "reply_control": float(statistics.fmean(r["reply_control"] for r in rows)),
           "reply_native": float(statistics.fmean(r["reply_native"] for r in rows)),
           "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in rows)),
           "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in rows)),
           "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in rows)),
           "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
           "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
           "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
           "mp_candidate_minus_native": float(statistics.fmean(mpd)), "mp_ci95": _boot(mpd, BOOT),
           "spread_candidate_minus_native": float(statistics.fmean(cn)), "spread_ci95": _boot(cn, BOOT),
           "rows": rows, "elapsed_seconds": round(time.perf_counter()-t0, 2)}
    RESULT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2), flush=True)

if __name__ == "__main__":
    main()
