"""A153 bingo aftermath penalty direct one-reply net selector."""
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
RESULT = D / "A153_HOLDOUT_RESULTS_2026-12-28.json"
ROOT_START = 9750200001; ROOT_MAX = 9750200240; ROOTS = 60
SEL_START = 9750300001; SEL_WORLDS = 12
EVAL_START = 9750400001; EVAL_WORLDS = 16
AGENT_START = 9750500001; BOOT = 9750600001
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
    sel = [SEL_START + ri * SEL_WORLDS + j for j in range(SEL_WORLDS)]
    evseeds = [EVAL_START + ri * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    def _spread_on(act, seeds):
        vals = []
        for ws in seeds:
            g = make_public_world(v, ws); g.apply(act); sc = finish_terminal_world(g)
            vals.append(float(sc[actor] - sc[1 - actor]))
        return vals
    svals = {i: _spread_on(sup[i], sel) for i in eligible}
    s_mean = {i: float(statistics.fmean(svals[i])) for i in eligible}
    exs = generate_exchanges(v.rack, v.bag_count) if int(v.bag_count) >= 7 else []
    ex_move = exs[0] if exs else None
    ex_sv = _spread_on(ex_move, sel) if ex_move is not None else []
    ex_mean = float(statistics.fmean(ex_sv)) if ex_sv else -1e18
    ci = max(eligible, key=lambda i: (s_mean[i], -i))
    switched = bool(ex_move is not None and ex_mean > s_mean[ci] + 1e-9)
    cand_action = ex_move if switched else sup[ci]
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champ(AGENT_START + ri).choose(v)
    actions = {"candidate": cand_action, "control": sup[bi], "native": native}
    spreads, mps = {}, {}
    for name, act in actions.items():
        vals = _spread_on(act, evseeds)
        spreads[name] = float(statistics.fmean(vals))
        mps[name] = float(statistics.fmean([1.0 if x > 0 else 0.5 if x == 0 else 0.0 for x in vals]))
    def _exch_count(act):
        vals = []
        for ws in evseeds:
            g = make_public_world(v, ws); g.apply(act); finish_terminal_world(g)
            vals.append(float(sum(1 for h in g.history if str(h.get("notation", "")).startswith("EXCH"))))
        return float(statistics.fmean(vals))
    return {"root_index": ri, "game_seed": seed, "invalid": False, "switched_exchange": switched,
            "eval_spread_candidate": spreads["candidate"], "eval_spread_control": spreads["control"], "eval_spread_native": spreads["native"],
            "eval_mp_candidate": mps["candidate"], "eval_mp_control": mps["control"], "eval_mp_native": mps["native"],
            "spread_candidate_minus_native": spreads["candidate"] - spreads["native"],
            "spread_candidate_minus_control": spreads["candidate"] - spreads["control"],
            "mp_candidate_minus_native": mps["candidate"] - mps["native"],
            "exchanges_candidate": _exch_count(cand_action), "exchanges_control": _exch_count(sup[bi])}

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
    sw_margin = [r["spread_candidate_minus_control"] for r in switched]
    cn = [r["spread_candidate_minus_native"] for r in rows]
    mpd = [r["mp_candidate_minus_native"] for r in rows]
    exch_delta = [r["exchanges_candidate"] - r["exchanges_control"] for r in rows]
    gates = {
        "exchanges_not_greater_than_control": bool(statistics.fmean(exch_delta) <= 0),
        "spread_gt_native": bool(statistics.fmean(r["eval_spread_candidate"] for r in rows) > statistics.fmean(r["eval_spread_native"] for r in rows)),
        "spread_ci_lower_gt_0": bool(_boot(cn, BOOT)[0] > 0),
    }
    out = {"schema": "mitsake-a151-results/v1", "experiment": "A153", "status": "passed" if all(gates.values()) else "failed", "gates": gates,
           "holdout_roots": len(rows), "switched_exchange_roots": len(switched),
           "exchanges_candidate": float(statistics.fmean(r["exchanges_candidate"] for r in rows)),
           "exchanges_control": float(statistics.fmean(r["exchanges_control"] for r in rows)),
           "exchanges_delta": float(statistics.fmean(exch_delta)),
           "switched_margin": float(statistics.fmean(sw_margin)) if sw_margin else None,
           "switched_margin_ci95": _boot(sw_margin, BOOT) if sw_margin else None,
           "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in rows)),
           "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in rows)),
           "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in rows)),
           "mp_candidate_minus_native": float(statistics.fmean(mpd)), "mp_ci95": _boot(mpd, BOOT),
           "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
           "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
           "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
           "rows": rows, "elapsed_seconds": round(time.perf_counter()-t0, 2)}
    RESULT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2), flush=True)

if __name__ == "__main__":
    main()
