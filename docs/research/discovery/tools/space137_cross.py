"""SPACE-137 parallel-run simultaneous-cross pricing local screen."""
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
from scrabble_engine.board import PREMIUMS  # noqa: E402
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
from scrabble_engine.tiles import face_value  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "SPACE137_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1323610001
ROOT_MAX = 1323611200
ROOTS = 60
TRANSFER_START = 1323615001
TRANSFER_GAMES = 40
SEL_START = 1323616001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1323617001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1323620001
EVAL_WORLDS = 16
AGENT_START = 1323630001
BOOT_SEED = 1323633001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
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


def _run_cells(board_after, start, dr, dc):
    cells = [start]
    r, c = start
    while True:
        nr, nc = r + dr, c + dc
        if not (0 <= nr < 15 and 0 <= nc < 15) or (nr, nc) not in board_after:
            break
        cells.append((nr, nc))
        r, c = nr, nc
    r, c = start
    while True:
        nr, nc = r - dr, c - dc
        if not (0 <= nr < 15 and 0 <= nc < 15) or (nr, nc) not in board_after:
            break
        cells.append((nr, nc))
        r, c = nr, nc
    return cells


def _parallel_points(board, move):
    if move.kind != "play" or not move.placements:
        return 0
    placements = [(int(p.row), int(p.col)) for p in move.placements]
    placed = {(int(p.row), int(p.col)): (str(p.letter).upper(), bool(p.is_blank)) for p in move.placements}
    board_after = {}
    for r in range(15):
        for c in range(15):
            tile = board.grid[r][c]
            if tile is not None:
                board_after[(r, c)] = (str(tile.letter).upper(), bool(tile.is_blank))
    board_after.update(placed)
    rows = {r for r, _c in placements}
    cols = {c for _r, c in placements}
    if len(placements) >= 2 and len(rows) == 1:
        horiz = True
    elif len(placements) >= 2 and len(cols) == 1:
        horiz = False
    else:
        # Single placement: main direction is the longer run through the cell.
        cell = placements[0]
        horiz = len(_run_cells(board_after, cell, 0, 1)) >= len(_run_cells(board_after, cell, 1, 0))
    dr, dc = (1, 0) if horiz else (0, 1)
    seen = set()
    total = 0
    cross_runs = 0
    for cell in placements:
        run = _run_cells(board_after, cell, dr, dc)
        if len(run) < 2:
            continue
        key = frozenset(run)
        if key in seen:
            continue
        seen.add(key)
        cross_runs += 1
        subtotal = 0
        word_mult = 1
        for (r, c) in run:
            letter, is_blank = board_after[(r, c)]
            val = int(face_value(letter, is_blank))
            if (r, c) in placed:
                tier = PREMIUMS[r][c]
                if tier == "DL":
                    val *= 2
                elif tier == "TL":
                    val *= 3
                elif tier == "DW":
                    word_mult *= 2
                elif tier == "TW":
                    word_mult *= 3
            subtotal += val
        total += int(subtotal * word_mult)
    return int(total) if cross_runs >= 2 else 0


def _feasible_cross(view):
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    best = 0
    for m in plays:
        best = max(best, _parallel_points(view.board, m))
    return int(best)


def _follow_cross(game, actor, first_move=None):
    actor = int(actor)
    actor_cross = 0.0
    opp_cross = 0.0
    records_plies = 0

    def do(move):
        nonlocal actor_cross, opp_cross, records_plies
        player = int(game.turn)
        pts = float(_parallel_points(game.board, move)) if move.kind == "play" else 0.0
        if player == actor:
            actor_cross += pts
        else:
            opp_cross += pts
        game.apply(move)
        records_plies += 1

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
    while records_plies < 4 and not game.over and guard < 8:
        do(static_equity_continuation(game))
        guard += 1
    return {"net": float(actor_cross - opp_cross), "actor_cross": float(actor_cross),
            "opp_cross": float(opp_cross)}


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    return _follow_cross(game, actor, first_move=move)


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
                    and len(snaps) < TRANSFER_SNAP_PER_GAME):
                snaps.append({
                    "game_seed": int(seed), "ply": int(len(records)), "actor": actor,
                    "view": view, "static_pred": float(_feasible_cross(view)),
                })
            pts = float(_parallel_points(view.board, mv)) if mv.kind == "play" else 0.0
            records.append({"player": int(actor), "cross": float(pts)})
            game.apply(mv)
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            y = 0.0
            for rec in records[int(sn["ply"]):int(sn["ply"]) + 4]:
                y += float(rec["cross"]) if int(rec["player"]) == actor else -float(rec["cross"])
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
                preds.append(_follow_cross(world, int(sn["actor"]), first_move=None)["net"])
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "ply": int(sn["ply"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(sn["static_pred"]),
            })
    return rows


def _transfer_stage():
    chunks = [(TRANSFER_START + i, 5) for i in range(0, TRANSFER_GAMES, 5)]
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
    feasible = _feasible_cross(view)
    if feasible < 10:
        return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    return view, support, eligible, _tokens(view.rack), int(feasible)


def _eval_move(view, move, actor, eval_seeds):
    spreads, nets, actor_crosses = [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        nets.append(traj["net"])
        actor_crosses.append(traj["actor_cross"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "net": float(statistics.fmean(nets)),
        "actor_cross": float(statistics.fmean(actor_crosses)),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, feasible = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_net = {}
    sel_actor = {}
    cand_vals = {}
    comp_vals = {}
    for i in eligible:
        trajs = [_trajectory_after_move(view, support[i], ws, actor) for ws in sel_seeds]
        sel_net[i] = float(statistics.fmean(t["net"] for t in trajs))
        sel_actor[i] = float(statistics.fmean(t["actor_cross"] for t in trajs))
        cand_vals[i] = eqs[i] + sel_net[i]
        comp_vals[i] = eqs[i] + sel_actor[i]
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    pi = max(eligible, key=lambda i: (comp_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    cache = {}

    def pack_for(move):
        key = _move_key(move)
        if key not in cache:
            cache[key] = _eval_move(view, move, actor, eval_seeds)
        return cache[key]

    cand_pack = pack_for(support[ci])
    comp_pack = pack_for(support[pi])
    ctrl_pack = pack_for(support[bi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "feasible_cross": int(feasible),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "candidate_index": int(ci), "comparator_index": int(pi), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_net_candidate": float(sel_net[ci]), "sel_net_control": float(sel_net[bi]),
        "cand": cand_pack, "comp": comp_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "net_delta_candidate_minus_control": float(cand_pack["net"] - ctrl_pack["net"]),
        "switched_vs_native": bool(_move_key(support[ci]) != _move_key(native)),
        "switched_vs_control": bool(ci != bi),
        "switched_vs_comparator": bool(ci != pi),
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
            "schema": "mitsake-space137-results/v1", "experiment": "SPACE-137",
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

    lex = _lexicon()
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-space137-results/v1", "experiment": "SPACE-137",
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
        raise RuntimeError("invalid SPACE137 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_net = mean_pack("cand", "net")
    ctrl_net = mean_pack("ctrl", "net")
    nat_net = mean_pack("nat", "net")
    net_gain = float(cand_net - ctrl_net)
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "net_gain_ge_1": bool(net_gain >= 1.0),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "mp_gt_native": bool(mean_pack("cand", "mp") > mean_pack("nat", "mp")),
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
        "schema": "mitsake-space137-results/v1", "experiment": "SPACE-137",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_net": cand_net, "control_net": ctrl_net, "native_net": nat_net,
        "comparator_net": mean_pack("comp", "net"),
        "net_gain": net_gain,
        "candidate_actor_cross": mean_pack("cand", "actor_cross"),
        "control_actor_cross": mean_pack("ctrl", "actor_cross"),
        "feasible_cross_mean": float(statistics.fmean(r["feasible_cross"] for r in rows)),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_comparator": mean_pack("comp", "spread"), "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_comparator": mean_pack("comp", "mp"), "eval_mp_native": mean_pack("nat", "mp"),
        "sel_net_candidate_mean": float(statistics.fmean(r["sel_net_candidate"] for r in rows)),
        "sel_net_control_mean": float(statistics.fmean(r["sel_net_control"] for r in rows)),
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



