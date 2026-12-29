"""TEMPO-123 premium first-use survival pricing local screen."""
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
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "TEMPO123_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1374354001
ROOT_MAX = 1374355200
ROOTS = 60
SEL_START = 1374360001
SEL_WORLDS = 12
TRANSFER_START = 1374365001
TRANSFER_GAMES = 40
TRANSFER_WORLD_START = 1374366001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1374370001
EVAL_WORLDS = 16
AGENT_START = 1374380001
BOOT_SEED = 1374390001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MIN_HISTORY = 2
MIN_BAG = 8
TIER = {"DL": 1, "TL": 3, "DW": 2, "TW": 4}
DISCOUNT = [1.0, 0.9, 0.7, 0.6]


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


def _premium_points(move):
    if move.kind != "play":
        return 0
    total = 0
    for p in move.placements:
        tier = PREMIUMS[int(p.row)][int(p.col)]
        if tier in TIER:
            total += int(TIER[tier])
    return int(total)


def _exposed_count(board):
    count = 0
    for r in range(15):
        for c in range(15):
            if PREMIUMS[r][c] == "" or board.grid[r][c] is not None:
                continue
            if (r, c) == (7, 7):
                count += 1
                continue
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < 15 and 0 <= nc < 15 and board.grid[nr][nc] is not None:
                    count += 1
                    break
    return int(count)


def _follow_4ply(game, actor, first_move=None):
    undisc = 0.0
    disc = 0.0
    actor_pts = 0.0
    opp_pts = 0.0
    ply_idx = 0
    if first_move is not None and not game.over:
        pts = float(_premium_points(first_move))
        undisc += pts
        disc += pts * DISCOUNT[0]
        actor_pts += pts
        game.apply(first_move)
        ply_idx = 1
    while ply_idx < 4 and not game.over:
        player = int(game.turn)
        mv = static_equity_continuation(game)
        pts = float(_premium_points(mv))
        sign = 1.0 if player == int(actor) else -1.0
        undisc += sign * pts
        disc += sign * pts * DISCOUNT[ply_idx]
        if player == int(actor):
            actor_pts += pts
        else:
            opp_pts += pts
        game.apply(mv)
        ply_idx += 1
    return {"undisc": float(undisc), "disc": float(disc),
            "actor_pts": float(actor_pts), "opp_pts": float(opp_pts)}


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    return _follow_4ply(game, actor, first_move=move)


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        ply_points = []
        snaps = []
        ply = 0
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG and len(snaps) < TRANSFER_SNAP_PER_GAME:
                support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                static_pred = float(max((_premium_points(m) for m in support), default=0))
                snaps.append({
                    "game_seed": int(seed), "ply": int(ply), "actor": actor,
                    "view": view, "static_pred": float(static_pred),
                })
            mv = static_equity_continuation(game)
            ply_points.append((actor, float(_premium_points(mv))))
            game.apply(mv)
            ply += 1
            if ply > 180:
                raise RuntimeError("TEMPO123 transfer plies")
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            y = 0.0
            for player, pts in ply_points[int(sn["ply"]):int(sn["ply"]) + 4]:
                y += pts if int(player) == actor else -pts
            valid.append({
                "game_seed": int(sn["game_seed"]), "ply": int(sn["ply"]), "actor": actor,
                "view": sn["view"], "static_pred": float(sn["static_pred"]), "y": float(y),
            })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_4ply(world, int(sn["actor"]), first_move=None)["undisc"])
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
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
    exposed = _exposed_count(view.board)
    if exposed < 3:
        return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    imm = [_premium_points(support[i]) for i in eligible]
    if max(imm) - min(imm) < 2:
        return None
    return view, support, eligible, _tokens(view.rack), int(exposed), [int(_premium_points(m)) for m in support]


def _eval_move(view, move, actor, eval_seeds):
    spreads, nets, actor_ptss = [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        nets.append(traj["undisc"])
        actor_ptss.append(traj["actor_pts"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "net": float(statistics.fmean(nets)),
        "actor_pts": float(statistics.fmean(actor_ptss)),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, exposed, imm_points = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_disc = {}
    cand_vals = {}
    for i in eligible:
        vals = [_trajectory_after_move(view, support[i], ws, actor)["disc"] for ws in sel_seeds]
        sel_disc[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] + sel_disc[i]
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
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
    ctrl_pack = pack_for(support[bi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "exposed_count": int(exposed),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "imm_points": [int(x) for x in imm_points],
        "candidate_index": int(ci), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_disc_candidate": float(sel_disc[ci]), "sel_disc_control": float(sel_disc[bi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "mp_candidate_minus_native": float(cand_pack["mp"] - nat_pack["mp"]),
        "net_delta_candidate_minus_control": float(cand_pack["net"] - ctrl_pack["net"]),
        "switched_vs_native": bool(_move_key(support[ci]) != _move_key(native)),
        "switched_vs_control": bool(ci != bi),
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
            "schema": "mitsake-tempo123-results/v1", "experiment": "TEMPO-123",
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
            "schema": "mitsake-tempo123-results/v1", "experiment": "TEMPO-123",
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
        raise RuntimeError("invalid TEMPO123 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_net = mean_pack("cand", "net")
    ctrl_net = mean_pack("ctrl", "net")
    nat_net = mean_pack("nat", "net")
    net_gain = float(cand_net - ctrl_net)
    cand_actor = mean_pack("cand", "actor_pts")
    ctrl_actor = mean_pack("ctrl", "actor_pts")
    cand_mp = mean_pack("cand", "mp")
    nat_mp = mean_pack("nat", "mp")
    ctrl_mp = mean_pack("ctrl", "mp")
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    mp_delta = [float(r["mp_candidate_minus_native"]) for r in rows]
    mp_ci = _boot_ci(mp_delta, BOOT_SEED)
    gates = {
        "net_gain_ge_1": bool(net_gain >= 1.0),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "actor_pts_at_least_control": bool(cand_actor >= ctrl_actor),
        "mp_gt_native": bool(cand_mp > nat_mp),
        "mp_delta_ci_lower_gt_0": bool(mp_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_net": float(statistics.fmean(r["cand"]["net"] for r in sub)) if sub else None,
            "control_net": float(statistics.fmean(r["ctrl"]["net"] for r in sub)) if sub else None,
            "candidate_mp": float(statistics.fmean(r["cand"]["mp"] for r in sub)) if sub else None,
            "native_mp": float(statistics.fmean(r["nat"]["mp"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-tempo123-results/v1", "experiment": "TEMPO-123",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_net": cand_net, "control_net": ctrl_net, "native_net": nat_net,
        "net_gain": net_gain,
        "candidate_actor_pts": cand_actor, "control_actor_pts": ctrl_actor,
        "native_actor_pts": mean_pack("nat", "actor_pts"),
        "eval_mp_candidate": cand_mp, "eval_mp_control": ctrl_mp, "eval_mp_native": nat_mp,
        "mp_candidate_minus_native": float(statistics.fmean(mp_delta)),
        "mp_candidate_minus_native_ci95": mp_ci,
        "mp_candidate_minus_control": float(cand_mp - ctrl_mp),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(r["spread_candidate_minus_native"] for r in rows)),
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "sel_disc_candidate_mean": float(statistics.fmean(r["sel_disc_candidate"] for r in rows)),
        "sel_disc_control_mean": float(statistics.fmean(r["sel_disc_control"] for r in rows)),
        "exposed_count_mean": float(statistics.fmean(r["exposed_count"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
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
