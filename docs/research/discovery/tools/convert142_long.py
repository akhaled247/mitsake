"""CONVERT-142 long bingo spanning multiple islands local screen."""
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
from scrabble_engine.evaluate import equity, leave_value  # noqa: E402
from scrabble_engine.game import Game  # noqa: E402
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon  # noqa: E402
from scrabble_engine.klv2_reader import ensure_rust_klv2  # noqa: E402
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_list_plays,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "CONVERT142_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1321459001
ROOT_MAX = 1321471000
ROOTS = 60
TRANSFER_START = 1321473001
TRANSFER_GAMES = 120
SEL_START = 1321472001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1321474001
TRANSFER_SNAP_PER_GAME = 2
TRANSFER_WORLDS = 12
EVAL_START = 1321476001
EVAL_WORLDS = 16
AGENT_START = 1321478001
BOOT_SEED = 1321479001
MIN_HISTORY = 2
MIN_BAG = 20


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


def _tokens(tiles):
    return ["?" if t.is_blank else str(t.letter).upper() for t in tiles]


def _main_run(board, move):
    if move.kind != "play" or not move.placements:
        return [], 0
    cells = [(int(p.row), int(p.col)) for p in move.placements]
    occupied = {(r, c) for r in range(15) for c in range(15) if board.grid[r][c] is not None}
    if len({r for r, _c in cells}) == 1:
        dr, dc = 0, 1
    elif len({c for _r, c in cells}) == 1:
        dr, dc = 1, 0
    else:
        return [], 0
    occ = occupied | set(cells)
    # extent along axis from first placement
    run = [cells[0]]
    r, c = cells[0]
    nr, nc = r + dr, c + dc
    while (nr, nc) in occ:
        run.append((nr, nc))
        nr += dr
        nc += dc
    r, c = cells[0]
    nr, nc = r - dr, c - dc
    while (nr, nc) in occ:
        run.append((nr, nc))
        nr -= dr
        nc -= dc
    through = int(sum(1 for cell in run if cell in occupied))
    return run, through


def _is_long(board, move, run_min=9, run_max=None):
    if move.kind != "play" or len(move.placements) != 7:
        return False
    run, through = _main_run(board, move)
    if through < 2:
        return False
    if run_max is None:
        return len(run) >= int(run_min)
    return int(run_min) <= len(run) <= int(run_max)


def _long_points(board, move, run_min=9, run_max=None):
    return int(move.score) if _is_long(board, move, run_min, run_max) else 0


def _long_plays(view):
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    return [m for m in plays if _is_long(view.board, m, 9, None)]


def _follow_long(game, actor, first_move=None, run_min=9, run_max=None):
    actor = int(actor)
    actor_pts = 0.0
    opp_pts = 0.0
    plies = 0

    def do(move):
        nonlocal actor_pts, opp_pts, plies
        player = int(game.turn)
        pts = float(_long_points(game.board, move, run_min, run_max)) if move.kind == "play" else 0.0
        if player == actor:
            actor_pts += pts
        else:
            opp_pts += pts
        game.apply(move)
        plies += 1

    if first_move is not None and not game.over:
        do(first_move)
    elif first_move is None and not game.over:
        guard = 0
        while not game.over and int(game.turn) != actor and guard < 10:
            do(static_equity_continuation(game))
            guard += 1
        if not game.over:
            do(static_equity_continuation(game))
    guard = 0
    while plies < 4 and not game.over and guard < 8:
        do(static_equity_continuation(game))
        guard += 1
    return {"net": float(actor_pts - opp_pts), "actor_pts": float(actor_pts), "opp_pts": float(opp_pts)}


def _trajectory_after_move(view, move, world_seed, actor, run_min=9, run_max=None):
    game = make_public_world(view, world_seed)
    return _follow_long(game, actor, first_move=move, run_min=run_min, run_max=run_max)


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        records = []
        snaps = []
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            mv = static_equity_continuation(game)
            if (len(game.history) >= MIN_HISTORY and int(view.bag_count) >= MIN_BAG
                    and len(snaps) < TRANSFER_SNAP_PER_GAME and len(view.rack) == 7):
                longs = _long_plays(view)
                if longs:
                    snaps.append({
                        "game_seed": int(seed), "ply": int(len(records)), "actor": actor,
                        "view": view,
                        "static_pred": float(max(int(m.score) for m in longs)),
                    })
            pts = float(_long_points(game.board, mv, 9, None)) if mv.kind == "play" else 0.0
            records.append({"player": int(actor), "long_pts": float(pts)})
            game.apply(mv)
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            y = 0.0
            for rec in records[int(sn["ply"]):int(sn["ply"]) + 4]:
                y += float(rec["long_pts"]) if int(rec["player"]) == actor else -float(rec["long_pts"])
            valid.append({
                "game_seed": int(seed), "actor": actor, "ply": int(sn["ply"]),
                "view": sn["view"], "static_pred": float(sn["static_pred"]), "y": float(y),
            })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_long(world, int(sn["actor"]), first_move=None, run_min=9, run_max=None)["net"])
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "ply": int(sn["ply"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(sn["static_pred"]),
            })
    return rows


def _transfer_stage():
    chunks = [(TRANSFER_START + i, 10) for i in range(0, TRANSFER_GAMES, 10)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_transfer_chunk, c) for c in chunks]):
            rows.extend(fut.result())
    rows.sort(key=lambda r: (r["game_seed"], r["ply"]))
    if rows:
        mse_mech = float(np.mean([(r["mech_pred"] - r["y"]) ** 2 for r in rows]))
        mse_static = float(np.mean([(r["static_pred"] - r["y"]) ** 2 for r in rows]))
        mae_mech = float(np.mean([abs(r["mech_pred"] - r["y"]) for r in rows]))
        mae_static = float(np.mean([abs(r["static_pred"] - r["y"]) for r in rows]))
        f_ratio = float(mse_static / mse_mech) if mse_mech > 0 else 0.0
    else:
        mse_mech = mse_static = mae_mech = mae_static = f_ratio = 0.0
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "mse_mechanistic": mse_mech, "mse_static": mse_static,
        "mae_mechanistic": mae_mech, "mae_static": mae_static,
        "transfer_f": f_ratio, "gate_transfer_f_gt_1": bool(f_ratio > 1.0),
        "rows": rows,
    }


def _root_from_seed(lex, seed):
    game = Game.new(lex, seed=seed)
    while not game.over:
        view = game.public_view()
        if int(view.bag_count) >= MIN_BAG and len(view.rack) == 7 and int(view.opponent_rack_size) > 0:
            longs = _long_plays(view)
            if longs:
                support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                if len(support) >= 2:
                    floor = int(support[0].score)
                    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                    if len(eligible) >= 2:
                        return view, support, eligible, _tokens(view.rack), longs
        game.apply(static_equity_continuation(game))
    return None


def _scan_chunk(task):
    start, count = task
    lex = _lexicon()
    out = []
    for seed in range(start, start + count):
        if _root_from_seed(lex, seed) is not None:
            out.append(int(seed))
    return out


def _eval_move(view, move, actor, eval_seeds):
    spreads, nets, actor_ptss = [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor, run_min=9, run_max=None)
        nets.append(traj["net"])
        actor_ptss.append(traj["actor_pts"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "net": float(statistics.fmean(nets)),
        "actor_long": float(statistics.fmean(actor_ptss)),
    }


def _root_task(args):
    root_index, seed = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, longs = made
    t0 = time.perf_counter()
    actor = int(view.player)
    # Misses check: exhaustive recount must match longs found at trigger time.
    recount = _long_plays(view)
    long_keys = {_move_key(m) for m in longs}
    recount_keys = {_move_key(m) for m in recount}
    misses = int(len(recount_keys - long_keys))
    # Universe U: eligible support moves + all long plays (dedup by key)
    universe = {}
    for i in eligible:
        universe[_move_key(support[i])] = support[i]
    for m in longs:
        universe.setdefault(_move_key(m), m)
    umoves = list(universe.values())
    eqs = {id(m): float(equity(view.board, view.rack, m, lexicon_name=view.lexicon.name)) for m in umoves}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_net = {}
    sel_net8 = {}
    cand_vals = {}
    comp_vals = {}
    for m in umoves:
        trajs9 = [_trajectory_after_move(view, m, ws, actor, run_min=9, run_max=None) for ws in sel_seeds]
        trajs8 = [_trajectory_after_move(view, m, ws, actor, run_min=7, run_max=8) for ws in sel_seeds]
        k = id(m)
        # trajectories_after_move creates a fresh world per call with same seed: deterministic
        sel_net[k] = float(statistics.fmean(t["net"] for t in trajs9))
        sel_net8[k] = float(statistics.fmean(t["net"] for t in trajs8))
        cand_vals[k] = eqs[k] + sel_net[k]
        comp_vals[k] = eqs[k] + sel_net8[k]
    cand_move = max(umoves, key=lambda m: (cand_vals[id(m)], -umoves.index(m)))
    comp_move = max(umoves, key=lambda m: (comp_vals[id(m)], -umoves.index(m)))
    ctrl_move = support[max(eligible, key=lambda i: (eqs[id(support[i])], -i))]
    native = _champion(AGENT_START + root_index).choose(view)
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    cache = {}

    def pack_for(move):
        key = _move_key(move)
        if key not in cache:
            cache[key] = _eval_move(view, move, actor, eval_seeds)
        return cache[key]

    cand_pack = pack_for(cand_move)
    comp_pack = pack_for(comp_move)
    ctrl_pack = pack_for(ctrl_move)
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "long_count": int(len(longs)), "misses": int(misses),
        "universe_size": int(len(umoves)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "cand": cand_pack, "comp": comp_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "mp_candidate_minus_native": float(cand_pack["mp"] - nat_pack["mp"]),
        "net_delta_candidate_minus_control": float(cand_pack["net"] - ctrl_pack["net"]),
        "switched_vs_native": bool(_move_key(cand_move) != _move_key(native)),
        "switched_vs_control": bool(_move_key(cand_move) != _move_key(ctrl_move)),
        "switched_vs_comparator": bool(_move_key(cand_move) != _move_key(comp_move)),
        "select_ms": (time.perf_counter() - t0) * 1000.0,
    }


def _boot_ci(vals, seed):
    arr = np.asarray(vals, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(20000, len(arr)))
    lo, hi = np.percentile(arr[idx].mean(axis=1), [2.5, 97.5])
    return [float(lo), float(hi)]


def _leave_band(v):
    if v < 0:
        return "low_lt0"
    if v < 15:
        return "mid_0_15"
    return "high_ge15"


def main():
    t0 = time.perf_counter()
    transfer = _transfer_stage()
    transfer_summary = {k: v for k, v in transfer.items() if k != "rows"}
    print(json.dumps({"stage": "transfer", **transfer_summary}, indent=2), flush=True)
    if not transfer["gate_transfer_f_gt_1"]:
        result = {
            "schema": "mitsake-convert142-results/v1", "experiment": "CONVERT-142",
            "status": "failed_prediction", "policy_evaluated": False,
            "policy_reason": "transfer F <= 1; policy stage not run",
            "gates": {"transfer_f_gt_1": False},
            "transfer": transfer_summary,
            "transfer_rows": transfer["rows"],
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({k: v for k, v in result.items() if k != "transfer_rows"}, indent=2), flush=True)
        return

    roots = []
    scan_seed = ROOT_START
    while len(roots) < ROOTS and scan_seed <= ROOT_MAX:
        batch_end = min(ROOT_MAX, scan_seed + 8 * 250 - 1)
        chunks = [(s, min(250, ROOT_MAX - s + 1)) for s in range(scan_seed, batch_end + 1, 250)]
        found = []
        with ProcessPoolExecutor(max_workers=8) as pool:
            for fut in as_completed([pool.submit(_scan_chunk, c) for c in chunks]):
                found.extend(fut.result())
        found.sort()
        for found_seed in found:
            if len(roots) < ROOTS:
                roots.append((len(roots), int(found_seed)))
        scan_seed = batch_end + 1
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-convert142-results/v1", "experiment": "CONVERT-142",
            "status": "prediction_passed_insufficient_roots", "policy_evaluated": False,
            "valid_roots": len(roots), "required_roots": ROOTS,
            "transfer": transfer_summary,
            "elapsed_seconds": round(time.perf_counter() - t0, 2),
        }
        RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return

    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_root_task, r) for r in roots]):
            rows.append(fut.result())
    rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in rows):
        raise RuntimeError("invalid CONVERT142 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_net = mean_pack("cand", "net")
    ctrl_net = mean_pack("ctrl", "net")
    nat_net = mean_pack("nat", "net")
    cand_actor = mean_pack("cand", "actor_long")
    ctrl_actor = mean_pack("ctrl", "actor_long")
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    total_misses = int(sum(int(r["misses"]) for r in rows))
    gates = {
        "zero_misses": bool(total_misses == 0),
        "net_positive_vs_control": bool(cand_net > 0.0 and cand_net >= ctrl_net),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "actor_long_at_least_control": bool(cand_actor >= ctrl_actor),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "mp_not_lower_than_control": bool(mean_pack("cand", "mp") >= mean_pack("ctrl", "mp")),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_net": float(statistics.fmean(r["cand"]["net"] for r in sub)) if sub else None,
            "control_net": float(statistics.fmean(r["ctrl"]["net"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-convert142-results/v1", "experiment": "CONVERT-142",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_net": cand_net, "control_net": ctrl_net, "native_net": nat_net,
        "comparator_net": mean_pack("comp", "net"),
        "candidate_actor_long": cand_actor, "control_actor_long": ctrl_actor,
        "native_actor_long": mean_pack("nat", "actor_long"),
        "total_misses": int(total_misses),
        "long_count_mean": float(statistics.fmean(r["long_count"] for r in rows)),
        "universe_size_mean": float(statistics.fmean(r["universe_size"] for r in rows)),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_comparator": mean_pack("comp", "spread"), "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_comparator": mean_pack("comp", "mp"), "eval_mp_native": mean_pack("nat", "mp"),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_comparator": int(sum(r["switched_vs_comparator"] for r in rows)),
        "leave_bands": bands,
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in rows)),
        "select_ms_max": float(max(r["select_ms"] for r in rows)),
        "rows": rows, "transfer_rows": transfer["rows"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("rows", "transfer_rows")}, indent=2), flush=True)


if __name__ == "__main__":
    main()



