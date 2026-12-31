"""RECOVERY-111 time-to-normal-score recovery pricing local screen."""
from __future__ import annotations

import argparse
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
from scrabble_engine.evaluate import equity, leave_value  # noqa: E402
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
RESULT_PATH = DISCOVERY / "RECOVERY111_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1325326001
ROOT_END = 1325330000
ROOTS = 60
SEL_START = 1325350001
SEL_WORLDS = 12
EVAL_START = 1325360001
EVAL_WORLDS = 16
AGENT_START = 1325365001
BOOT_SEED = 1325366001
PREFIX_PLIES = (1, 3, 5)
RECOVERY_THRESHOLD = 25
WEAK_MAX = 20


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
    return (m.kind, tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in m.placements)), tuple(sorted(m.exchange)))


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
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    max_score = int(native_max_play_score(view.board, view.rack, view.lexicon).max_score)
    if max_score > WEAK_MAX:
        return None
    return view, support, eligible


def _scan_chunk(task):
    start, count = task
    lex = _lexicon()
    out = []
    for seed in range(start, start + count):
        if seed > ROOT_END:
            break
        plies = PREFIX_PLIES[(seed - ROOT_START) % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            out.append((int(seed), int(plies)))
    return out


def _find_roots():
    roots = []
    start = ROOT_START
    while start <= ROOT_END and len(roots) < ROOTS:
        chunks = [(s, min(75, ROOT_END - s + 1)) for s in range(start, min(ROOT_END, start + 600 - 1) + 1, 75)]
        with ProcessPoolExecutor(max_workers=8) as pool:
            futs = [pool.submit(_scan_chunk, c) for c in chunks]
            found = []
            for f in as_completed(futs):
                found.extend(f.result())
        found.sort(key=lambda x: x[0])
        roots.extend(found)
        start += 600
    return roots[:ROOTS]


def _foregone_and_time(view, support, i, sel_seeds, actor):
    fore_list = []
    time_list = []
    for ws in sel_seeds:
        g = make_public_world(view, ws)
        g.apply(support[i])
        fore = 0.0
        rec = 4
        for t in (1, 2, 3):
            while not g.over and int(g.turn) != actor:
                rep = native_best_play(g.public_view().board, g.public_view().rack, g.public_view().lexicon).best
                if rep is None:
                    rep = static_equity_continuation(g)
                g.apply(rep)
            if g.over:
                break
            pv = g.public_view()
            mx = int(native_max_play_score(pv.board, pv.rack, pv.lexicon).max_score)
            if mx >= RECOVERY_THRESHOLD:
                rec = t
                break
            mv = static_equity_continuation(g)
            score_t = int(mv.score) if mv.kind == "play" else 0
            fore += max(0.0, float(RECOVERY_THRESHOLD - score_t))
            g.apply(mv)
        fore_list.append(fore)
        time_list.append(float(rec))
    return float(statistics.fmean(fore_list)), float(statistics.fmean(time_list))


def _low_metrics_world(g, actor):
    # g already has root action applied; loop next 3 actor turns with static replies
    scores = []
    for _ in range(3):
        while not g.over and int(g.turn) != actor:
            g.apply(static_equity_continuation(g))
        if g.over:
            break
        mv = static_equity_continuation(g)
        scores.append(int(mv.score) if mv.kind == "play" else 0)
        g.apply(mv)
    return scores


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in range(len(support))}
    scores = {i: int(support[i].score) for i in range(len(support))}
    rack_tokens = ["?" if t.is_blank else t.letter for t in view.rack]
    init_leave = float(leave_value(rack_tokens, lexicon_name=view.lexicon.name))
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    fore_mean, rec_mean, cand_vals = {}, {}, {}
    for i in eligible:
        fore, rec = _foregone_and_time(view, support, i, sel_seeds, actor)
        fore_mean[i] = fore
        rec_mean[i] = rec
        cand_vals[i] = eqs[i] - fore
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    si = max(eligible, key=lambda i: (scores[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    if ni is None:
        raise RuntimeError("native outside support")
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    uniq = sorted({ci, bi, si, ni})
    spreads, mps, cons, count_means, post_cons = {}, {}, {}, {}, {}
    for i in uniq:
        ss, cs, cnt_list, pc = [], [], [], []
        for ws in eval_seeds:
            gsp = make_public_world(view, ws)
            gsp.apply(support[i])
            sc = finish_terminal_world(gsp)
            ss.append(float(int(sc[actor]) - int(sc[1 - actor])))
            gl = make_public_world(view, ws)
            gl.apply(support[i])
            actor_scores = [int(support[i].score) if support[i].kind == "play" else 0]
            actor_scores.extend(_low_metrics_world(gl, actor))
            run = 0
            for s in actor_scores:
                if s < 20:
                    run += 1
                else:
                    break
            prun = 0
            for s in actor_scores[1:]:
                if s < 20:
                    prun += 1
                else:
                    break
            cs.append(run)
            cnt_list.append(sum(1 for s in actor_scores if s < 20))
            pc.append(prun)
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([_mp(v) for v in ss]))
        cons[i] = float(statistics.fmean(cs))
        post_cons[i] = float(statistics.fmean(pc))
        count_means[i] = float(statistics.fmean(cnt_list))
    def _pack(i):
        return {
            "spread": spreads[i], "mp": mps[i], "consecutive_sub20": cons[i],
            "post_root_consecutive_sub20": post_cons[i], "sub20_count": count_means[i],
        }
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": init_leave,
        "support_scores": [int(m.score) for m in support],
        "eligible_count": len(eligible),
        "candidate_index": int(ci), "control_index": int(bi),
        "score_control_index": int(si), "native_index": int(ni),
        "candidate_foregone": float(fore_mean[ci]),
        "candidate_recovery_turns": float(rec_mean[ci]),
        "control_foregone": float(fore_mean[bi]),
        "control_recovery_turns": float(rec_mean[bi]),
        "cand": _pack(ci), "ctrl": _pack(bi), "sc": _pack(si), "nat": _pack(ni),
        "spread_candidate_minus_native": spreads[ci] - spreads[ni],
        "spread_candidate_minus_control": spreads[ci] - spreads[bi],
        "spread_candidate_minus_score_control": spreads[ci] - spreads[si],
        "consecutive_delta_candidate_minus_control": cons[ci] - cons[bi],
        "switched_vs_native": ci != ni,
        "select_ms": (time.perf_counter() - t0) * 1000.0,
    }


def _boot_ci(vals, seed):
    a = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(20000, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def _leave_band(v):
    if v < 0:
        return "low_lt0"
    if v < 15:
        return "mid_0_15"
    return "high_ge15"


def main():
    lex = _lexicon()
    t0 = time.perf_counter()
    found = _find_roots()
    if len(found) != ROOTS:
        out = {"schema": "mitsake-recovery111-results/v1", "experiment": "RECOVERY-111",
               "status": "infeasible_roots", "valid_roots": len(found), "required_roots": ROOTS}
        RESULT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2)); return
    tasks = [(idx, seed, plies) for idx, (seed, plies) in enumerate(found)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in tasks]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    cand_run = float(statistics.fmean(r["cand"]["consecutive_sub20"] for r in rows))
    ctrl_run = float(statistics.fmean(r["ctrl"]["consecutive_sub20"] for r in rows))
    sc_run = float(statistics.fmean(r["sc"]["consecutive_sub20"] for r in rows))
    nat_run = float(statistics.fmean(r["nat"]["consecutive_sub20"] for r in rows))
    cand_count = float(statistics.fmean(r["cand"]["sub20_count"] for r in rows))
    ctrl_count = float(statistics.fmean(r["ctrl"]["sub20_count"] for r in rows))
    cand_spread = float(statistics.fmean(r["cand"]["spread"] for r in rows))
    ctrl_spread = float(statistics.fmean(r["ctrl"]["spread"] for r in rows))
    sc_spread = float(statistics.fmean(r["sc"]["spread"] for r in rows))
    nat_spread = float(statistics.fmean(r["nat"]["spread"] for r in rows))
    run_reduction = float((ctrl_run - cand_run) / ctrl_run) if ctrl_run > 0 else 0.0
    transfer_f = float((ctrl_run + 1e-9) / (cand_run + 1e-9))
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cc = [float(r["spread_candidate_minus_control"]) for r in rows]
    csc = [float(r["spread_candidate_minus_score_control"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    cc_ci = _boot_ci(cc, BOOT_SEED)
    csc_ci = _boot_ci(csc, BOOT_SEED)
    gates = {
        "consecutive_sub20_reduction_ge_10pct": bool(run_reduction >= 0.10),
        "transfer_f_gt_1": bool(transfer_f > 1.0),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "low_scores_not_greater_than_control": bool(cand_count <= ctrl_count),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for b in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == b]
        bands[b] = {
            "roots": len(sub),
            "candidate_consecutive_sub20": float(statistics.fmean(r["cand"]["consecutive_sub20"] for r in sub)) if sub else None,
            "control_consecutive_sub20": float(statistics.fmean(r["ctrl"]["consecutive_sub20"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-recovery111-results/v1", "experiment": "RECOVERY-111",
        "status": "passed" if all(gates.values()) else "failed",
        "gates": gates, "holdout_roots": len(rows), "root_seed_min": rows[0]["game_seed"],
        "root_seed_max": rows[-1]["game_seed"],
        "candidate_consecutive_sub20": cand_run, "control_consecutive_sub20": ctrl_run,
        "score_control_consecutive_sub20": sc_run, "native_consecutive_sub20": nat_run,
        "consecutive_sub20_reduction": run_reduction, "transfer_f": transfer_f,
        "candidate_sub20_count": cand_count, "control_sub20_count": ctrl_count,
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_score_control": sc_spread, "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(cc)),
        "spread_candidate_minus_control_ci95": cc_ci,
        "spread_candidate_minus_score_control": float(statistics.fmean(csc)),
        "spread_candidate_minus_score_control_ci95": csc_ci,
        "eval_mp_candidate": float(statistics.fmean(r["cand"]["mp"] for r in rows)),
        "eval_mp_control": float(statistics.fmean(r["ctrl"]["mp"] for r in rows)),
        "eval_mp_score_control": float(statistics.fmean(r["sc"]["mp"] for r in rows)),
        "eval_mp_native": float(statistics.fmean(r["nat"]["mp"] for r in rows)),
        "candidate_foregone_mean": float(statistics.fmean(r["candidate_foregone"] for r in rows)),
        "control_foregone_mean": float(statistics.fmean(r["control_foregone"] for r in rows)),
        "candidate_recovery_turns_mean": float(statistics.fmean(r["candidate_recovery_turns"] for r in rows)),
        "control_recovery_turns_mean": float(statistics.fmean(r["control_recovery_turns"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["candidate_index"] != r["control_index"] for r in rows)),
        "leave_bands": bands,
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in rows)),
        "select_ms_max": float(max(r["select_ms"] for r in rows)),
        "rows": rows, "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
