"""O1 simulation-budget allocation screen (flags/configs only, no engine changes).

Per NEURAL_RESET_O1_ALLOCATION_PREREG_2026-12-31.md (Amendment 1:
first 240 valid roots in 1880000001-1880000600): 240 root positions,
arms A (depth-2 uniform allocation), B (identical + sequential halving),
C (depth-1 champion court reference). Each arm chooses on the root view;
chosen moves are evaluated over 16 common worlds (terminal spread/MP,
static continuation). Promotion: B-A spread clustered CI lower >= +2.0
(MEME) AND B-C spread mean > 0 AND B-A MP mean > 0. Wave-wise stop rules
and CPU/wall metering included. --smoke uses local seeds only.
"""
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

from scrabble_engine.agents import SearchAgent  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import finish_terminal_world, make_public_world, static_equity_continuation  # noqa: E402

ROOT_START = 1880000001
ROOT_MAX = 1880000600
ROOTS = 240
EVAL_START = 1880100001
EVAL_WORLDS = 16
BOOT_SEED = 1880200001
AGENT_SEED_BASE = 1880300001
SMOKE_SEED_START = 1882000001
SMOKE_EVAL_START = 1882100001
SMOKE_AGENT_BASE = 1882300001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
WAVE = 40
CPU_CAP_S = 3600.0


def _lexicon():
    lex = get_cached_lexicon(str(default_lexicon_path()))
    _ensure_trie(lex)
    ensure_rust_klv2(lex.name)
    return lex


def _agent(seed, arm):
    kw = dict(
        seed=seed, exact_endgame=True, exact_endgame_tile_threshold=6,
        candidate_pool="equity", reply_eval="max_score",
        rollout_utility="legacy", reject_score_sacrifice_override=True,
        total_decision_deadline_ms=1000.0,
        search_decision_deadline_reserve_ms=100.0,
        search_cooperative_movegen_deadline=True,
    )
    if arm == "A":
        return SearchAgent(candidates=12, trials=8, rollout_depth=2, rollout_depth_ms_cap=2500.0,
                           search_depth2_allocator="uniform", depth2_sequential_halving=False, **kw)
    if arm == "B":
        return SearchAgent(candidates=12, trials=8, rollout_depth=2, rollout_depth_ms_cap=2500.0,
                           search_depth2_allocator="uniform", depth2_sequential_halving=True, **kw)
    return SearchAgent(candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0, **kw)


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
    if len([m for m in support if int(m.score) >= floor]) < 2:
        return None
    return view


def _task(args):
    idx, seed, plies, eval_start, agent_base = args
    lex = _lexicon()
    cpu0 = time.process_time()
    view = _root_from_seed(lex, seed, plies)
    if view is None:
        return {"root_index": idx, "invalid": True, "cpu_s": float(time.process_time() - cpu0)}
    actor = int(view.player)
    chosen = {}
    walls = {}
    overs = {}
    for ai, arm in enumerate(("A", "B", "C")):
        ag = _agent(agent_base + idx * 4 + ai, arm)
        t0 = time.perf_counter()
        mv = ag.choose(view)
        walls[arm] = (time.perf_counter() - t0) * 1000.0
        st = ag.last_stats
        overs[arm] = float(getattr(st, "decision_deadline_overrun_ms", 0.0) or 0.0) if st is not None else 0.0
        chosen[arm] = mv
    eval_seeds = [eval_start + idx * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    def _key(mv):
        return f"{mv.kind}:{mv.main_word}@{mv.row},{mv.col}:{mv.placement_key()}:{mv.exchange}"
    keys = {arm: _key(mv) for arm, mv in chosen.items()}
    out = {"root_index": idx, "seed": seed, "invalid": False, "choose_ms": walls, "overrun_ms": overs,
           "choice_keys": keys, "same_choice_b_vs_a": keys["B"] == keys["A"],
           "same_choice_b_vs_c": keys["B"] == keys["C"]}
    for arm, mv in chosen.items():
        ss = []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(mv)
            sc = finish_terminal_world(g)
            ss.append(float(sc[actor] - sc[1 - actor]))
        out[f"spread_{arm}"] = float(statistics.fmean(ss))
        out[f"mp_{arm}"] = float(statistics.fmean([1.0 if s > 0 else (0.5 if s == 0 else 0.0) for s in ss]))
    out["cpu_s"] = float(time.process_time() - cpu0)
    return out


def _boot_ci(vals, seed=BOOT_SEED, n_boot=20000):
    v = np.asarray(vals, dtype=np.float64)
    if len(v) == 0:
        return None
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(v), size=(n_boot, len(v)))
    draws = v[idx].mean(axis=1)
    return [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true", help="local seeds only, <=4 roots; never touches screen seed bands")
    ap.add_argument("--roots", type=int, default=ROOTS)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.smoke:
        if args.roots > 4:
            ap.error("--smoke caps roots at 4")
        seed_start = SMOKE_SEED_START
    else:
        if args.roots != ROOTS:
            ap.error("official screen requires --roots 240 exactly")
        seed_start = ROOT_START
    wall0 = time.perf_counter()
    parent_cpu0 = time.process_time()
    lex = _lexicon()
    tasks = []
    seed = seed_start
    max_seed = seed_start + (600 if not args.smoke else 4000)
    while len(tasks) < args.roots and seed < max_seed:
        idx = len(tasks)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            ev = SMOKE_EVAL_START if args.smoke else EVAL_START
            ab = SMOKE_AGENT_BASE if args.smoke else AGENT_SEED_BASE
            tasks.append((idx, int(seed), int(plies), int(ev), int(ab)))
        seed += 1
    parent_prefilter_cpu_s = float(time.process_time() - parent_cpu0)
    if len(tasks) != args.roots:
        raise RuntimeError(f"insufficient O1 roots {len(tasks)}")
    rows = []
    stopped_reason = None
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for wave_start in range(0, len(tasks), WAVE):
            wave = tasks[wave_start:wave_start + WAVE]
            for f in as_completed([pool.submit(_task, t) for t in wave]):
                rows.append(f.result())
            cpu_sum = sum(r.get("cpu_s", 0.0) for r in rows)
            max_over = max((max(r["overrun_ms"].values()) for r in rows if not r.get("invalid")), default=0.0)
            if max_over > 0.0:
                stopped_reason = f"clock_gate_overrun_{max_over:.3f}ms_gt_0ms"
                break
            if cpu_sum > CPU_CAP_S:
                stopped_reason = f"cap_cpu_{cpu_sum:.0f}s_gt_3600s"
                break
            if not args.smoke and len(rows) >= WAVE:
                proj = cpu_sum * args.roots / len(rows)
                if proj > CPU_CAP_S:
                    stopped_reason = f"projection_cpu_{proj:.0f}s_gt_cap_after_{len(rows)}_roots"
                    break
    rows.sort(key=lambda r: r["root_index"])
    valid = [r for r in rows if not r.get("invalid")]
    def delta(key_a, key_b):
        return [float(r[key_a]) - float(r[key_b]) for r in valid]
    d_ba = delta("spread_B", "spread_A")
    d_bc = delta("spread_B", "spread_C")
    dmp_ba = delta("mp_B", "mp_A")
    ci_ba = _boot_ci(d_ba)
    mean_ba = float(statistics.fmean(d_ba)) if d_ba else None
    mean_bc = float(statistics.fmean(d_bc)) if d_bc else None
    mean_mp = float(statistics.fmean(dmp_ba)) if dmp_ba else None
    clock_gate_pass = bool(max((max(r["overrun_ms"].values()) for r in valid), default=0.0) == 0.0)
    if not clock_gate_pass:
        decision = "clock_gate_fail"
    elif stopped_reason is not None:
        decision = "stopped_cap"
    elif ci_ba is not None and ci_ba[0] >= 2.0 and mean_bc is not None and mean_bc > 0 and mean_mp is not None and mean_mp > 0:
        decision = "promote_panel"
    elif (ci_ba is not None and ci_ba[1] < 2.0) or (mean_ba is not None and mean_ba <= 0):
        decision = "prune"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-o1-screen/v1",
        "roots_requested": args.roots, "roots_valid": len(valid),
        "smoke": bool(args.smoke), "seed_start": seed_start,
        "decision": decision, "stopped_reason": stopped_reason,
        "spread_b_minus_a_mean": mean_ba, "spread_b_minus_a_ci95": ci_ba,
        "spread_b_minus_c_mean": mean_bc, "spread_b_minus_c_ci95": _boot_ci(d_bc),
        "mp_b_minus_a_mean": mean_mp, "mp_b_minus_a_ci95": _boot_ci(dmp_ba),
        "spread_a_mean": float(statistics.fmean(r["spread_A"] for r in valid)) if valid else None,
        "spread_b_mean": float(statistics.fmean(r["spread_B"] for r in valid)) if valid else None,
        "spread_c_mean": float(statistics.fmean(r["spread_C"] for r in valid)) if valid else None,
        "max_overrun_ms": float(max((max(r["overrun_ms"].values()) for r in valid), default=0.0)),
        "clock_gate_pass": clock_gate_pass,
        "clock_gate_rule": "max_overrun_ms must equal 0 (prereg); any >0 stops and forbids promotion",
        "parent_prefilter_cpu_seconds": parent_prefilter_cpu_s,
        "metering_note": "cpu_seconds_worker_sum covers worker tasks; parent_prefilter_cpu_seconds covers parent root scan separately (not in worker sum)",
        "eval_seed_start": int(SMOKE_EVAL_START if args.smoke else EVAL_START),
        "agent_seed_base": int(SMOKE_AGENT_BASE if args.smoke else AGENT_SEED_BASE),
        "switch_rate_b_vs_a": (float(statistics.fmean([0.0 if r["same_choice_b_vs_a"] else 1.0 for r in valid])) if valid else None),
        "switch_rate_b_vs_c": (float(statistics.fmean([0.0 if r["same_choice_b_vs_c"] else 1.0 for r in valid])) if valid else None),
        "stop_check_cadence": "evaluated after each wave of 40 roots (in-flight wave completes before stop)",
        "cpu_seconds_worker_sum": float(sum(r.get("cpu_s", 0.0) for r in rows)),
        "cpu_core_hours_worker_sum": float(sum(r.get("cpu_s", 0.0) for r in rows)) / 3600.0,
        "wall_seconds": float(time.perf_counter() - wall0),
        "rows": valid,
    }
    args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
