"""A185 diminishing suffix inventory: competing inflections penalty screen."""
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
from scrabble_engine.evaluate import equity, remaining_letters  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "A185_HOLDOUT_RESULTS_2026-12-28.json"
ROOT_START = 1160200001
ROOT_MAX = 1160200240
ROOTS = 60
EVAL_START = 1160400001
EVAL_WORLDS = 16
AGENT_START = 1160500001
BOOT_SEED = 1160600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
SUFFIXES = frozenset("SERDY")
SUFFIX_PENALTY = 2.5
REDUNDANT_MIN = 2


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


def _suffix_count(tokens):
    return sum(1 for tok in tokens if tok in SUFFIXES)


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
    suffix_counts = {}
    vals = {}
    for i in range(len(support)):
        toks = remaining_letters(view.rack, support[i].placements)
        suffix_counts[i] = _suffix_count(toks)
        vals[i] = eqs[i] - SUFFIX_PENALTY * float(max(0, suffix_counts[i] - 1))
    ci = max(eligible, key=lambda i: (vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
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
        "candidate_index": int(ci), "control_index": int(bi), "native_index": int(ni),
        "redundant_flag": bool(suffix_counts[bi] >= REDUNDANT_MIN),
        "control_suffix_count": int(suffix_counts[bi]),
        "candidate_suffix_count": int(suffix_counts[ci]),
        "eval_spread_candidate": spreads[ci], "eval_spread_control": spreads[bi], "eval_spread_native": spreads[ni],
        "eval_mp_candidate": mps[ci], "eval_mp_control": mps[bi], "eval_mp_native": mps[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "mp_candidate_minus_control": mps[ci] - mps[bi],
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
        raise RuntimeError(f"insufficient A185 roots {len(roots)}")
    results = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            results.append(f.result())
    results.sort(key=lambda r: r["root_index"])
    red = [r for r in results if r["redundant_flag"]]
    cc = [float(r["spread_candidate_minus_control"]) for r in results]
    cn = [float(r["spread_candidate_minus_native"]) for r in results]
    mpd = [float(r["mp_candidate_minus_control"]) for r in results]
    gates = {
        "redundant_suffix_outcome_gt_control": bool(red and statistics.fmean(r["eval_spread_candidate"] for r in red) > statistics.fmean(r["eval_spread_control"] for r in red)),
        "overall_spread_gt_control": bool(statistics.fmean(r["eval_spread_candidate"] for r in results) > statistics.fmean(r["eval_spread_control"] for r in results)),
        "spread_ci_lower_gt_0": bool(_boot_ci(cc, BOOT_SEED)[0] > 0.0),
        "all_roots_complete": bool(len(results) == ROOTS),
    }
    out = {
        "schema": "mitsake-a185-results/v1", "experiment": "A185",
        "status": "passed" if all(gates.values()) else "failed", "gates": gates,
        "holdout_roots": len(results), "redundant_roots": len(red),
        "redundant_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in red)) if red else 0.0,
        "redundant_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in red)) if red else 0.0,
        "eval_spread_candidate": float(statistics.fmean(r["eval_spread_candidate"] for r in results)),
        "eval_spread_control": float(statistics.fmean(r["eval_spread_control"] for r in results)),
        "eval_spread_native": float(statistics.fmean(r["eval_spread_native"] for r in results)),
        "spread_candidate_minus_control": float(statistics.fmean(cc)),
        "spread_candidate_minus_control_ci95": _boot_ci(cc, BOOT_SEED),
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in results)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in results)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in results)),
        "mp_candidate_minus_control": float(statistics.fmean(mpd)),
        "mp_candidate_minus_control_ci95": _boot_ci(mpd, BOOT_SEED),
        "candidate_suffix_mean": float(statistics.fmean(r["candidate_suffix_count"] for r in results)),
        "control_suffix_mean": float(statistics.fmean(r["control_suffix_count"] for r in results)),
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
