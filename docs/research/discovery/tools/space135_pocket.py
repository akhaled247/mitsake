"""SPACE-135 sealed-pocket reopening pricing local screen."""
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
RESULT_PATH = DISCOVERY / "SPACE135_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1324305001
ROOT_MAX = 1324310999
ROOTS = 60
TRANSFER_START = 1324310001
TRANSFER_GAMES = 40
SEL_START = 1324311001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1324312001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1324320001
EVAL_WORLDS = 16
AGENT_START = 1324325001
BOOT_SEED = 1324328001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MOBILITY_WEIGHT = 0.05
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


def _pocket_cells(board):
    grid = board.grid
    cells = set()
    for r in range(15):
        for c in range(15):
            if grid[r][c] is not None:
                continue
            occ = 0
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < 15 and 0 <= nc < 15 and grid[nr][nc] is not None:
                    occ += 1
            if occ >= 3:
                cells.add((r, c))
    return frozenset(cells)


def _pocket_points(move, pocket_set):
    if move.kind != "play" or not pocket_set:
        return 0
    if any((int(p.row), int(p.col)) in pocket_set for p in move.placements):
        return int(move.score)
    return 0


def _is_bridge(move, pocket_set):
    if move.kind != "play":
        return False
    for p in move.placements:
        r, c = int(p.row), int(p.col)
        if (r, c) in pocket_set:
            return True
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (r + dr, c + dc) in pocket_set:
                return True
    return False


def _follow_pocket(game, actor, pocket_set, first_move=None):
    actor = int(actor)
    actor_pocket = 0.0
    opp_pocket = 0.0
    actor_next_pocket = 0.0
    mobility_next = 0.0
    actor_turns_seen = 0
    if first_move is not None and not game.over:
        pts = float(_pocket_points(first_move, pocket_set))
        actor_pocket += pts
        actor_turns_seen += 1
        game.apply(first_move)
    elif first_move is None and not game.over:
        if int(game.turn) == actor:
            mv = static_equity_continuation(game)
            actor_pocket += float(_pocket_points(mv, pocket_set))
            actor_turns_seen += 1
            game.apply(mv)
    plies = 0
    while plies < 3 and not game.over:
        player = int(game.turn)
        if player == actor:
            mobility_next = float(len(native_list_plays(game.public_view().board, game.public_view().rack, game.public_view().lexicon)))
        mv = static_equity_continuation(game)
        pts = float(_pocket_points(mv, pocket_set))
        if player == actor:
            actor_pocket += pts
            actor_turns_seen += 1
            if actor_turns_seen == 2:
                actor_next_pocket = pts
        else:
            opp_pocket += pts
        game.apply(mv)
        plies += 1
    if mobility_next == 0.0 and not game.over and int(game.turn) == actor:
        mobility_next = float(len(native_list_plays(game.public_view().board, game.public_view().rack, game.public_view().lexicon)))
    return {"actor_pocket": float(actor_pocket), "opp_pocket": float(opp_pocket),
            "net": float(actor_pocket - opp_pocket), "actor_next_pocket": float(actor_next_pocket),
            "mobility_next": float(mobility_next)}


def _trajectory_after_move(view, move, world_seed, actor, pocket_set):
    game = make_public_world(view, world_seed)
    return _follow_pocket(game, actor, pocket_set, first_move=move)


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
            pocket = _pocket_cells(view.board)
            mv = static_equity_continuation(game)
            if (len(game.history) >= MIN_HISTORY and int(view.bag_count) >= MIN_BAG
                    and pocket and len(snaps) < TRANSFER_SNAP_PER_GAME):
                snaps.append({
                    "game_seed": int(seed), "ply": int(len(records)), "actor": actor,
                    "view": view, "pocket": pocket,
                })
            placement_cells = tuple((int(p.row), int(p.col)) for p in mv.placements) if mv.kind == "play" else ()
            records.append({
                "player": int(actor),
                "score": int(mv.score) if mv.kind == "play" else 0,
                "cells": placement_cells,
            })
            game.apply(mv)
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            pocket = sn["pocket"]
            y = 0.0
            seen_actor = 0
            for rec in records[int(sn["ply"]):]:
                if int(rec["player"]) != actor:
                    continue
                seen_actor += 1
                if seen_actor == 2:
                    if any(cell in pocket for cell in rec["cells"]):
                        y = float(rec["score"])
                    break
            valid.append({
                "game_seed": int(seed), "actor": actor, "ply": int(sn["ply"]),
                "view": sn["view"], "pocket": pocket, "y": float(y),
                "static_pred": float(10.0 * len(pocket)),
            })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_pocket(world, int(sn["actor"]), sn["pocket"], first_move=None)["actor_next_pocket"])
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
    pocket = _pocket_cells(view.board)
    if not pocket:
        return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    bridges = [_is_bridge(support[i], pocket) for i in eligible]
    if not (any(bridges) and not all(bridges)):
        return None
    root_mobility = int(len(native_list_plays(view.board, view.rack, view.lexicon)))
    return view, support, eligible, _tokens(view.rack), pocket, int(root_mobility)


def _eval_move(view, move, actor, pocket, eval_seeds):
    spreads, nets, actor_ps, opp_ps = [], [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor, pocket)
        nets.append(traj["net"])
        actor_ps.append(traj["actor_pocket"])
        opp_ps.append(traj["opp_pocket"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "net": float(statistics.fmean(nets)),
        "actor_pocket": float(statistics.fmean(actor_ps)),
        "opp_pocket": float(statistics.fmean(opp_ps)),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, pocket, root_mobility = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_net = {}
    sel_mob = {}
    cand_vals = {}
    comp_vals = {}
    for i in eligible:
        trajs = [_trajectory_after_move(view, support[i], ws, actor, pocket) for ws in sel_seeds]
        sel_net[i] = float(statistics.fmean(t["net"] for t in trajs))
        sel_mob[i] = float(statistics.fmean(t["mobility_next"] for t in trajs))
        cand_vals[i] = eqs[i] + sel_net[i]
        comp_vals[i] = eqs[i] + MOBILITY_WEIGHT * (sel_mob[i] - float(root_mobility))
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
            cache[key] = _eval_move(view, move, actor, pocket, eval_seeds)
        return cache[key]

    cand_pack = pack_for(support[ci])
    comp_pack = pack_for(support[pi])
    ctrl_pack = pack_for(support[bi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "pocket_count": int(len(pocket)), "root_mobility": int(root_mobility),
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
            "schema": "mitsake-space135-results/v1", "experiment": "SPACE-135",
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
            "schema": "mitsake-space135-results/v1", "experiment": "SPACE-135",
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
        raise RuntimeError("invalid SPACE135 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_net = mean_pack("cand", "net")
    ctrl_net = mean_pack("ctrl", "net")
    nat_net = mean_pack("nat", "net")
    net_gain = float(cand_net - ctrl_net)
    cand_actor = mean_pack("cand", "actor_pocket")
    ctrl_actor = mean_pack("ctrl", "actor_pocket")
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "net_gain_ge_1": bool(net_gain >= 1.0),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "actor_pocket_at_least_control": bool(cand_actor >= ctrl_actor),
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
        "schema": "mitsake-space135-results/v1", "experiment": "SPACE-135",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_net": cand_net, "control_net": ctrl_net, "native_net": nat_net,
        "comparator_net": mean_pack("comp", "net"),
        "net_gain": net_gain,
        "candidate_actor_pocket": cand_actor, "control_actor_pocket": ctrl_actor,
        "native_actor_pocket": mean_pack("nat", "actor_pocket"),
        "candidate_opp_pocket": mean_pack("cand", "opp_pocket"),
        "control_opp_pocket": mean_pack("ctrl", "opp_pocket"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_comparator": mean_pack("comp", "spread"), "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_comparator": mean_pack("comp", "mp"), "eval_mp_native": mean_pack("nat", "mp"),
        "pocket_count_mean": float(statistics.fmean(r["pocket_count"] for r in rows)),
        "root_mobility_mean": float(statistics.fmean(r["root_mobility"] for r in rows)),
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



