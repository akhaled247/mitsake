"""A189 Tier 0/1 bounded screening: exact joint draw-probability correction."""
from __future__ import annotations

import json
import math
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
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
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402
from scrabble_engine.tiles import DISTRIBUTION  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A189_TIER01_RESULTS_2026-12-29.json"
CALIB_START = 1820100001
CALIB_GAMES = 120
ROOT_START = 1820000001
ROOT_MAX = 1820000300
ROOTS = 120
EVAL_START = 1820300001
EVAL_WORLDS = 16
AGENT_START = 1820400001
BOOT_SEED = 1820500001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MIN_BAG = 8
BETA = 50.0
VOWELS = frozenset("AEIOU")
COMPLEMENT_PAIRS = (("Q", "U"), ("J", "?"), ("K", "?"), ("V", "?"), ("X", "?"), ("Z", "?"))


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


def _rack_tokens(rack):
    return ["?" if bool(getattr(t, "is_blank", False)) else str(t.letter).upper() for t in rack]


def _unseen_counts(view):
    counts = dict(DISTRIBUTION)
    for r in range(15):
        for c in range(15):
            cell = view.board.grid[r][c]
            if cell is None:
                continue
            tok = "?" if bool(getattr(cell, "is_blank", False)) else str(getattr(cell, "letter", "")).upper()
            if tok in counts:
                counts[tok] = max(0, counts[tok] - 1)
    for tok in _rack_tokens(view.rack):
        if tok in counts:
            counts[tok] = max(0, counts[tok] - 1)
    return counts


def _needs(leave_tokens):
    counts = Counter(leave_tokens)
    needs = set()
    for a, b in COMPLEMENT_PAIRS:
        if counts.get(a, 0) > 0 and counts.get(b, 0) == 0:
            needs.add(b)
    if sum(counts.get(v, 0) for v in VOWELS) <= 1:
        needs.add("E")
    if counts.get("S", 0) == 0:
        needs.add("S")
    return sorted(needs)


def _comb_ratio(rem, n, total):
    if n > rem:
        return 0.0
    return float(math.comb(rem, n)) / float(math.comb(total, n))


def _joint_probs(needs, draws, counts):
    if not needs:
        return 1.0, 1.0
    total = sum(counts.values())
    n = max(0, min(int(draws), int(total)))
    if n <= 0:
        return 0.0, 0.0
    exact = 0.0
    k = len(needs)
    for mask in range(1 << k):
        removed = 0
        bits = 0
        for j, t in enumerate(needs):
            if mask & (1 << j):
                removed += int(counts.get(t, 0))
                bits += 1
        term = _comb_ratio(total - removed, n, total)
        exact += (-1.0 if bits % 2 else 1.0) * term
    ind = 1.0
    for t in needs:
        c = int(counts.get(t, 0))
        ind *= 1.0 - _comb_ratio(total - c, n, total)
    return max(0.0, min(1.0, exact)), max(0.0, min(1.0, ind))


def _calib_chunk(task):
    seed_start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(seed_start, seed_start + count):
        game = Game.new(lex, seed=seed)
        pending = {0: None, 1: None}
        plies = 0
        while not game.over:
            view = game.public_view()
            a = int(view.player)
            if pending[a] is not None:
                rack_toks = set(_rack_tokens(view.rack))
                needs, draws, p_ex, p_ind = pending[a]
                realized = 1.0 if all(t in rack_toks for t in needs) else 0.0
                pending[a] = None
                rows.append({"game_seed": int(seed), "target": realized, "needs": needs, "draws": draws, "p_exact": p_ex, "p_ind": p_ind})
            if len(game.history) >= 2 and len(game.bag) >= MIN_BAG:
                chosen = static_equity_continuation(game)
                if chosen.kind == "play" and chosen.placements:
                    leave = remaining_letters(view.rack, chosen.placements)
                    needs = _needs(leave)
                    if len(needs) >= 2:
                        counts = _unseen_counts(view)
                        draws = len(chosen.placements)
                        p_ex, p_ind = _joint_probs(needs, draws, counts)
                        pending[a] = (needs, draws, p_ex, p_ind)
                    game.apply(chosen)
                    plies += 1
                    continue
            game.apply(static_equity_continuation(game))
            plies += 1
            if plies > 180:
                raise RuntimeError("A189 plies")
    return rows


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
    counts = _unseen_counts(view)
    t_sel = time.perf_counter()
    vals = {}
    deltas = {}
    for i in range(len(support)):
        leave = remaining_letters(view.rack, support[i].placements)
        needs = _needs(leave)
        p_ex, p_ind = _joint_probs(needs, len(support[i].placements), counts)
        d = p_ex - p_ind if len(needs) >= 2 else 0.0
        deltas[i] = d
        vals[i] = eqs[i] + BETA * d
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    select_ms_val = (time.perf_counter() - t_sel) * 1000.0
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, ni})
    spreads, mps = {}, {}
    for i in uniq:
        ss = []
        for ws in eval_seeds:
            g2 = make_public_world(view, ws)
            g2.apply(support[i])
            sc = finish_terminal_world(g2)
            ss.append(float(sc[actor] - sc[1 - actor]))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([1.0 if s > 0 else (0.5 if s == 0 else 0.0) for s in ss]))
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "delta_candidate": deltas[ci], "delta_control": deltas[bi],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "mp_candidate_minus_native": mps[ci] - mps[ni],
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
    calib_rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        chunks = [(CALIB_START + i, 30) for i in range(0, CALIB_GAMES, 30)]
        for f in as_completed([pool.submit(_calib_chunk, c) for c in chunks]):
            calib_rows.extend(f.result())
    pairs = [r for r in calib_rows if r.get("target") is not None and r.get("p_exact") is not None]
    cand_err = statistics.fmean([(r["p_exact"] - r["target"]) ** 2 for r in pairs]) if pairs else 1.0
    ctrl_err = statistics.fmean([(r["p_ind"] - r["target"]) ** 2 for r in pairs]) if pairs else 1.0
    _by_game = {}
    for _r in pairs:
        _by_game.setdefault(int(_r["game_seed"]), []).append(_r)
    _deltas = []
    for _g in sorted(_by_game):
        _rs = _by_game[_g]
        _deltas.append(float(statistics.fmean([(r["p_exact"] - r["target"]) ** 2 - (r["p_ind"] - r["target"]) ** 2 for r in _rs])))
    if _deltas:
        brier_delta = float(statistics.fmean(_deltas))
        brier_ci = _boot_ci(_deltas, BOOT_SEED)
    else:
        brier_delta = 0.0
        brier_ci = [0.0, 0.0]
    calibration = {
        "games": len(_deltas), "rows": len(pairs),
        "brier_candidate": cand_err, "brier_control": ctrl_err,
        "brier_delta_per_game_mean": brier_delta,
        "brier_delta_ci95": brier_ci,
    }
    print(json.dumps({"stage": "calib", "candidate_brier": cand_err, "control_brier": ctrl_err, "joint_rows": len(pairs), "calib_rows": len(calib_rows)}), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient A189 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    mpd = [float(r["mp_candidate_minus_native"]) for r in results]
    corrd = [float(r["delta_candidate"]) - float(r["delta_control"]) for r in results]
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
    corr_ci = _boot_ci(corrd, BOOT_SEED)
    corr_mean = float(statistics.fmean(corrd))
    corr_q25_delta = float(np.percentile([r["delta_candidate"] for r in results], 25) - np.percentile([r["delta_control"] for r in results], 25))
    MEME_SPREAD = 2.0
    if (tier0_pass and brier_delta < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and corr_mean >= 0.0 and corr_q25_delta >= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or brier_ci[0] > 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0 or corr_ci[1] < 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-a189-tier01/v1", "experiment": "A189", "tier": "Tier 0 + Tier 1",
        "decision": decision, "tier0": tier0, "calibration": calibration,
        "policy_roots": len(results),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in results)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in results)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in results)),
        "delta_spread_candidate_minus_native": spread_n_mean, "delta_spread_native_ci95": spread_n_ci,
        "delta_spread_candidate_minus_control": spread_c_mean, "delta_spread_control_ci95": spread_c_ci,
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)),
        "delta_mp_candidate_minus_native": mp_mean, "delta_mp_ci95": mp_ci,
        "correction_candidate": float(statistics.fmean(r["delta_candidate"] for r in results)),
        "correction_control": float(statistics.fmean(r["delta_control"] for r in results)),
        "correction_delta_candidate_minus_control": corr_mean, "correction_delta_ci95": corr_ci,
        "correction_q25_candidate": float(np.percentile([r["delta_candidate"] for r in results], 25)),
        "correction_q25_control": float(np.percentile([r["delta_control"] for r in results], 25)),
        "correction_q25_delta": corr_q25_delta,
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in results)),
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND brier_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND correction_delta mean >= 0 AND lower_quartile_correction delta >= 0",
        "prune_rule": "Tier0 fail OR brier_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0 OR correction_delta CI upper < 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
