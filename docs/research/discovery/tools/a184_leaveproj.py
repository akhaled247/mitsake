"""A184 leave table projection: sparse long-leaf projection onto subset marginals."""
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
from scrabble_engine.evaluate import equity, leave_value, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A184_HOLDOUT_RESULTS_2026-12-28.json"
ROOT_START = 1150200001
ROOT_MAX = 1150200240
ROOTS = 60
EVAL_START = 1150400001
EVAL_WORLDS = 16
AGENT_START = 1150500001
BOOT_SEED = 1150600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
TOKENS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ?"
PROJECT_MIN_LEN = 4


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
def _marginals(lex_name: str):
    singles = {t: float(leave_value([t], lexicon_name=lex_name)) for t in TOKENS}
    pairs = {}
    for i, a in enumerate(TOKENS):
        for b in TOKENS[i:]:
            pairs[(a, b)] = float(leave_value([a, b], lexicon_name=lex_name)) - singles[a] - singles[b]
    return singles, pairs


def _projected_leave_tokens(tokens: tuple[str, ...], lex_name: str) -> float:
    toks = tuple(sorted(tokens))
    if len(toks) < PROJECT_MIN_LEN:
        return float(leave_value(list(toks), lexicon_name=lex_name))
    singles, pairs = _marginals(lex_name)
    base = sum(singles[t] for t in toks)
    if len(toks) < 2:
        return float(base)
    vals = []
    for i in range(len(toks)):
        for j in range(i + 1, len(toks)):
            a, b = toks[i], toks[j]
            key = (a, b) if a <= b else (b, a)
            vals.append(pairs.get(key, 0.0))
    return float(base + statistics.fmean(vals))


@lru_cache(maxsize=50000)
def _projected_leave(tokens: tuple[str, ...], lex_name: str) -> float:
    return _projected_leave_tokens(tokens, lex_name)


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
    proj_vals = {}
    leave_lens = {}
    for i in range(len(support)):
        toks = tuple(sorted(remaining_letters(view.rack, support[i].placements)))
        leave_lens[i] = len(toks)
        proj_vals[i] = float(int(support[i].score)) + float(_projected_leave(toks, view.lexicon.name))
    ci = max(eligible, key=lambda i: (proj_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + j for j in range(EVAL_WORLDS)]
    uniq = sorted(set(eligible) | {ci, bi, ni})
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
    oracle_spread = max(spreads[i] for i in eligible)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "invalid": False,
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "candidate_word_len": int(len(support[ci].placements)),
        "candidate_leave_len": int(leave_lens[ci]),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "oracle_spread": oracle_spread,
        "sparse_regret_candidate": oracle_spread - spreads[ci],
        "sparse_regret_control": oracle_spread - spreads[bi],
        "regret_candidate_minus_control": (oracle_spread - spreads[ci]) - (oracle_spread - spreads[bi]),
        "mp_candidate_minus_control": mps[ci] - mps[bi],
        "mp_candidate_minus_native": mps[ci] - mps[ni],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "switched_vs_control": ci != bi,
        "switched_vs_native": ci != ni,
        "select_ms": (time.perf_counter() - t0) * 1000.0,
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
        raise RuntimeError(f"insufficient A184 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    regd = [float(r["regret_candidate_minus_control"]) for r in results]
    mpdc = [float(r["mp_candidate_minus_control"]) for r in results]
    mpdn = [float(r["mp_candidate_minus_native"]) for r in results]
    gates = {
        "sparse_leave_regret_lt_control": bool(statistics.fmean(r["sparse_regret_candidate"] for r in results) < statistics.fmean(r["sparse_regret_control"] for r in results)),
        "mp_candidate_gt_control": bool(statistics.fmean(r["eval_mp_candidate"] for r in results) > statistics.fmean(r["eval_mp_control"] for r in results)),
        "mp_delta_ci_lower_gt_0": bool(_boot_ci(mpdc, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    out = {
        "schema": "mitsake-a184-results/v1", "experiment": "A184",
        "status": "passed" if all(gates.values()) else "failed", "gates": gates,
        "holdout_roots": len(results),
        "sparse_regret_candidate": float(statistics.fmean(r["sparse_regret_candidate"] for r in results)),
        "sparse_regret_control": float(statistics.fmean(r["sparse_regret_control"] for r in results)),
        "sparse_regret_delta_candidate_minus_control": float(statistics.fmean(regd)),
        "sparse_regret_delta_ci95": _boot_ci(regd, BOOT_SEED),
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in results)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in results)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)),
        "mp_candidate_minus_control": float(statistics.fmean(mpdc)),
        "mp_candidate_minus_control_ci95": _boot_ci(mpdc, BOOT_SEED),
        "mp_candidate_minus_native": float(statistics.fmean(mpdn)),
        "mp_candidate_minus_native_ci95": _boot_ci(mpdn, BOOT_SEED),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in results)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in results)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in results)),
        "select_ms_max": float(max(r["select_ms"] for r in results)),
        "rows": results, "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
