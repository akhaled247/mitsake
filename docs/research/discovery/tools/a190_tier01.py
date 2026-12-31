"""A190 Tier 0/1 bounded screening: maximum matching of leave tiles to 2-letter partners."""
from __future__ import annotations

import json
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "mitsake"))
sys.path.insert(0, str(ROOT))

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.evaluate import equity, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_best_play, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A190_TIER01_RESULTS_2026-12-29.json"
ROOT_START = 1825000001
ROOT_MAX = 1825000300
ROOTS = 120
EVAL_START = 1825200001
EVAL_WORLDS = 16
AGENT_START = 1825300001
BOOT_SEED = 1825400001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MATCH_BETA = 1.5
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"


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


@lru_cache(maxsize=2)
def _compat(lex_name: str):
    lex = _lexicon()
    words2 = set()
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for a in letters:
        for b in letters:
            w = a + b
            if lex.contains(w):
                words2.add(w)
    all_words = words2 | {a + b for a in letters for b in letters if b + a in words2}
    mat = {}
    for a in ALPHABET:
        for b in ALPHABET:
            if a != "?" and b != "?":
                ok = (a + b in words2) or (b + a in words2)
            elif a == "?" and b == "?":
                ok = bool(words2)
            elif a == "?":
                ok = any(b in w for w in words2)
            else:
                ok = any(a in w for w in words2)
            mat[(a, b)] = bool(ok)
    return mat


def _max_matching(tokens, lex_name):
    toks = tuple(tokens)
    mat = _compat(lex_name)
    n = len(toks)
    from functools import lru_cache as _lc

    @_lc(maxsize=None)
    def solve(mask):
        if mask == 0:
            return 0
        i = (mask & -mask).bit_length() - 1
        rest = mask & ~(1 << i)
        best = solve(rest)
        m = rest
        while m:
            j = (m & -m).bit_length() - 1
            if mat.get((toks[i], toks[j]), False):
                best = max(best, 1 + solve(rest & ~(1 << j)))
            m &= m - 1
        return best

    return solve((1 << n) - 1)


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


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support = made
    t0 = time.perf_counter()
    actor = int(view.player)
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in range(len(support))}
    t_sel = time.perf_counter()
    vals = {}
    match_cur = {}
    iso_cur = {}
    for i in range(len(support)):
        toks = remaining_letters(view.rack, support[i].placements)
        m = _max_matching(toks, view.lexicon.name)
        match_cur[i] = m
        iso_cur[i] = len(toks) - 2 * m
        vals[i] = eqs[i] + MATCH_BETA * float(m)
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    select_ms_val = (time.perf_counter() - t_sel) * 1000.0
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, ni})
    spreads, mps, isolated = {}, {}, {}
    for i in uniq:
        ss, isos = [], []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            if not g.over:
                opp = g.public_view()
                rep = native_best_play(opp.board, opp.rack, opp.lexicon).best
                if rep is None:
                    rep = static_equity_continuation(g)
                g.apply(rep)
            if not g.over:
                av = g.public_view()
                mv = static_equity_continuation(g)
                ltoks = remaining_letters(av.rack, mv.placements)
                m = _max_matching(ltoks, view.lexicon.name)
                isos.append(float(len(ltoks) - 2 * m))
            else:
                isos.append(0.0)
            g2 = make_public_world(view, ws)
            g2.apply(support[i])
            sc = finish_terminal_world(g2)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([1.0 if s > 0 else (0.5 if s == 0 else 0.0) for s in ss]))
        isolated[i] = float(statistics.fmean(isos))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "isolated_candidate": isolated[ci], "isolated_control": isolated[bi], "isolated_native": isolated[ni],
        "match_candidate": float(match_cur[ci]), "match_control": float(match_cur[bi]),
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "switched_vs_control": ci != bi,
        "switched_vs_native": ci != ni,
        "select_ms": float(select_ms_val),
    }


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def main():
    lex = _lexicon()
    t0 = time.perf_counter()
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient A190 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    mpd = [float(r["eval_mp_candidate"]) - float(r["eval_mp_native"]) for r in results]
    iso_d = [float(r["isolated_candidate"]) - float(r["isolated_control"]) for r in results]
    sel = [float(r["select_ms"]) for r in results]
    slow = int(sum(1 for v in sel if v > 4500.0))
    tier0_pass = bool(len(results) == ROOTS and float(statistics.fmean(sel)) <= 2000.0 and slow / max(1, len(results)) <= 0.05 and sum(1 for r in results if r["switched_vs_native"]) / len(results) >= 0.01)
    tier0 = {
        "valid_roots": len(results), "required_roots": ROOTS,
        "root_seed_min": int(roots[0][1]), "root_seed_max": int(roots[-1][1]),
        "activation_rate": 1.0,
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in results)),
        "switch_rate_vs_native": float(sum(r["switched_vs_native"] for r in results)) / len(results),
        "select_ms_mean": float(statistics.fmean(sel)), "select_ms_max": float(max(sel)),
        "slow_roots_gt_4500ms": slow, "slow_fraction": slow / len(results),
        "pass": tier0_pass,
    }
    spread_n_mean = float(statistics.fmean(cn)); spread_c_mean = float(statistics.fmean(cc)); mp_mean = float(statistics.fmean(mpd))
    spread_n_ci = _boot_ci(cn, BOOT_SEED); spread_c_ci = _boot_ci(cc, BOOT_SEED); mp_ci = _boot_ci(mpd, BOOT_SEED)
    iso_mean = float(statistics.fmean(iso_d)); iso_ci = _boot_ci(iso_d, BOOT_SEED)
    iso_q25_delta = float(np.percentile([r["isolated_candidate"] for r in results], 25) - np.percentile([r["isolated_control"] for r in results], 25))
    MEME_SPREAD = 2.0
    if (tier0_pass and iso_mean < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and iso_q25_delta <= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or iso_ci[0] > 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-a190-tier01/v1", "experiment": "A190", "tier": "Tier 0 + Tier 1",
        "decision": decision, "tier0": tier0, "policy_roots": len(results),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in results)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in results)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in results)),
        "delta_spread_candidate_minus_native": spread_n_mean, "delta_spread_native_ci95": spread_n_ci,
        "delta_spread_candidate_minus_control": spread_c_mean, "delta_spread_control_ci95": spread_c_ci,
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)),
        "delta_mp_candidate_minus_native": mp_mean, "delta_mp_ci95": mp_ci,
        "isolated_candidate": float(statistics.fmean(r["isolated_candidate"] for r in results)),
        "isolated_control": float(statistics.fmean(r["isolated_control"] for r in results)),
        "isolated_delta_candidate_minus_control": iso_mean, "isolated_delta_ci95": iso_ci,
        "isolated_q25_candidate": float(np.percentile([r["isolated_candidate"] for r in results], 25)),
        "isolated_q25_control": float(np.percentile([r["isolated_control"] for r in results], 25)),
        "isolated_q25_delta": iso_q25_delta,
        "match_candidate": float(statistics.fmean(r["match_candidate"] for r in results)),
        "match_control": float(statistics.fmean(r["match_control"] for r in results)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in results)),
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND isolated_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND lower_quartile_isolated delta <= 0",
        "prune_rule": "Tier0 fail OR isolated_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
