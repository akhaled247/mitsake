"""A155 Tier 0/1 bounded screening (tiered protocol; fresh seeds)."""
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
from scrabble_engine.moves import Move, generate_exchanges
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.klv2_reader import ensure_rust_klv2
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation

D = ROOT / "docs" / "research" / "discovery"
RESULT = D / "A155_TIER01_RESULTS_2026-12-29.json"
ROOT_START = 1665000001; ROOT_MAX = 1665000300; ROOTS = 120
SEL_START = 1665100001; SEL_WORLDS = 12
EVAL_START = 1665200001; EVAL_WORLDS = 16
AGENT_START = 1665300001; BOOT = 1665400001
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
    t_sel = time.perf_counter()
    svals = {i: _spread_on(sup[i], sel) for i in eligible}
    s_mean = {i: float(statistics.fmean(svals[i])) for i in eligible}
    ex_actions = []
    if int(v.bag_count) >= 7:
        for i in eligible:
            if len(sup[i].placements) == 1:
                p = sup[i].placements[0]
                tok = "?" if p.is_blank else str(p.letter).upper()
                ex_actions.append(Move(kind="exchange", exchange=(tok,)))
    best_ex = None
    best_ex_mean = -1e18
    for act in ex_actions:
        m = float(statistics.fmean(_spread_on(act, sel)))
        if m > best_ex_mean:
            best_ex_mean = m; best_ex = act
    ci = max(eligible, key=lambda i: (s_mean[i], -i))
    switched = bool(best_ex is not None and best_ex_mean > s_mean[ci] + 1e-9)
    cand_action = best_ex if switched else sup[ci]
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    select_ms = (time.perf_counter() - t_sel) * 1000.0
    native = _champ(AGENT_START + ri).choose(v)
    actions = {"candidate": cand_action, "control": sup[bi], "native": native}
    spreads, mps = {}, {}
    for name, act in actions.items():
        vals = _spread_on(act, evseeds)
        spreads[name] = float(statistics.fmean(vals))
        mps[name] = float(statistics.fmean([1.0 if x > 0 else 0.5 if x == 0 else 0.0 for x in vals]))
    return {"root_index": ri, "game_seed": seed, "invalid": False, "switched_exchange": switched, "fishing_root": bool(ex_actions),
            "eval_spread_candidate": spreads["candidate"], "eval_spread_control": spreads["control"], "eval_spread_native": spreads["native"],
            "eval_mp_candidate": mps["candidate"], "eval_mp_control": mps["control"], "eval_mp_native": mps["native"],
            "spread_candidate_minus_native": spreads["candidate"] - spreads["native"],
            "spread_candidate_minus_control": spreads["candidate"] - spreads["control"],
            "mp_candidate_minus_native": mps["candidate"] - mps["native"], "select_ms": float(select_ms), "switched_vs_native": bool(_key(cand_action) != _key(native))}

def _boot(vals, seed):
    a = np.asarray(vals); rng = np.random.default_rng(seed); idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5]); return [float(lo), float(hi)]

def main():
    lex = _lex(); t0 = time.perf_counter(); roots = []; seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        i = len(roots); plies = PREFIX_PLIES[i % len(PREFIX_PLIES)]
        if _root(lex, seed, plies) is not None: roots.append((i, seed, plies))
        seed += 1
    if len(roots) < ROOTS:
        result = {"schema": "mitsake-a155-tier01/v1", "experiment": "A155", "tier": "Tier 0",
                  "decision": "blocked_tier0_insufficient_roots",
                  "tier0": {"valid_roots": len(roots), "required_roots": ROOTS,
                            "root_band": [ROOT_START, ROOT_MAX], "pass": False},
                  "elapsed_seconds": round(time.perf_counter() - t0, 2)}
        RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_task, r) for r in roots]): rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in rows): raise RuntimeError("invalid A155 Tier1 root")
    switches = int(sum(r["switched_vs_native"] for r in rows))
    ex_switches = int(sum(r["switched_exchange"] for r in rows))
    fish_count = int(sum(r["fishing_root"] for r in rows))
    select_mean = float(statistics.fmean(r["select_ms"] for r in rows))
    slow = int(sum(1 for r in rows if r["select_ms"] > 4500.0))
    ds_n = [float(r["spread_candidate_minus_native"]) for r in rows]
    ds_c = [float(r["spread_candidate_minus_control"]) for r in rows]
    dmp = [float(r["mp_candidate_minus_native"]) for r in rows]
    ds_n_ci = _boot(ds_n, BOOT); ds_c_ci = _boot(ds_c, BOOT + 1); dmp_ci = _boot(dmp, BOOT + 2)
    spread_n_mean = float(statistics.fmean(ds_n)); spread_c_mean = float(statistics.fmean(ds_c)); mp_mean = float(statistics.fmean(dmp))
    sw_margin = [float(r["spread_candidate_minus_control"]) for r in rows if r["fishing_root"]]
    sw_mean = float(statistics.fmean(sw_margin)) if sw_margin else None
    sw_ci = _boot(sw_margin, BOOT + 3) if sw_margin else None
    tier0_pass = bool(switches / len(rows) >= 0.01 and select_mean <= 2000.0 and slow / len(rows) <= 0.05)
    if not tier0_pass:
        decision = "blocked_tier0"
    elif spread_n_mean >= 2.0 and spread_c_mean > 0.0 and mp_mean > 0.0 and fish_count >= 1 and sw_mean is not None and sw_mean > 0.0:
        decision = "promote_tier2"
    elif ds_n_ci[1] < 2.0 or ds_c_ci[1] < 0.0 or dmp_ci[1] < 0.0 or (fish_count >= 4 and sw_ci is not None and sw_ci[1] < 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    result = {"schema": "mitsake-a155-tier01/v1", "experiment": "A155", "tier": "Tier 0 + Tier 1", "decision": decision,
              "tier0": {"valid_roots": len(rows), "required_roots": ROOTS,
                        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
                        "activation_rate": 1.0, "switches_vs_native": switches,
                        "switch_rate_vs_native": switches / len(rows),
                        "exchanged_switches": ex_switches,
                        "select_ms_mean": select_mean, "select_ms_max": float(max(r["select_ms"] for r in rows)),
                        "slow_roots_gt_4500ms": slow, "slow_fraction": slow / len(rows), "pass": tier0_pass},
              "policy_roots": len(rows),
              "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in rows)),
              "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in rows)),
              "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in rows)),
              "delta_spread_candidate_minus_native": spread_n_mean, "delta_spread_native_ci95": ds_n_ci,
              "delta_spread_candidate_minus_control": spread_c_mean, "delta_spread_control_ci95": ds_c_ci,
              "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
              "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
              "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
              "delta_mp_candidate_minus_native": mp_mean, "delta_mp_ci95": dmp_ci,
              "switched_exchange_roots": ex_switches,
              "switched_margin_mean": sw_mean, "switched_margin_ci95": sw_ci,
              "fishing_roots": fish_count, "fishing_margin_mean": sw_mean, "fishing_margin_ci95": sw_ci,
              "meme_spread": 2.0,
              "promote_rule": "Tier0 pass AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND fishing_root_count >= 1 AND fishing_margin mean > 0",
              "prune_rule": "Tier0 fail OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR (fishing_root_count >= 4 AND fishing_margin CI upper < 0)",
              "rows": rows, "elapsed_seconds": round(time.perf_counter() - t0, 2)}
    RESULT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
