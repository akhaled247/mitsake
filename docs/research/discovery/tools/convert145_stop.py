"""CONVERT-145 two-decision fishing stopping policy local screen."""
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
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import (
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "CONVERT145_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1345225001
ROOT_MAX = 1345226200
ROOTS = 60
TRANSFER_START = 1345230001
TRANSFER_GAMES = 120
SEL_START = 1345231001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1345232001
TRANSFER_SNAP_PER_GAME = 2
TRANSFER_WORLDS = 12
EVAL_START = 1345240001
EVAL_WORLDS = 16
AGENT_START = 1345250001
BOOT_SEED = 1345260001
MIN_HISTORY = 2
MIN_BAG = 20
FISH_MARGIN = 5.0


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


def _spent(move):
    if move.kind == "play":
        return int(len(move.placements))
    if move.kind == "exchange":
        return int(len(move.exchange))
    return 0


def _advance_to(game, player):
    guard = 0
    while not game.over and int(game.turn) != int(player) and guard < 10:
        game.apply(static_equity_continuation(game))
        guard += 1


def _decision_move(game, policy):
    view = game.public_view()
    if policy == "break":
        return static_equity_continuation(game)
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if not support:
        return static_equity_continuation(game)
    eqs = [(float(equity(view.board, view.rack, m, lexicon_name=view.lexicon.name)), m) for m in support]
    best_eq = max(e for e, _m in eqs)
    one_tile = [(e, m) for e, m in eqs if len(m.placements) == 1]
    if not one_tile:
        return static_equity_continuation(game)
    one_tile.sort(key=lambda x: -x[0])
    best_one_eq, best_one = one_tile[0]
    if policy == "refish":
        return best_one
    # stopping: fish only when near-best
    if best_one_eq >= best_eq - FISH_MARGIN:
        return best_one
    return static_equity_continuation(game)


def _follow_policy(game, actor, first_move=None, policy="stopping"):
    actor = int(actor)
    if first_move is not None and not game.over:
        game.apply(first_move)
    elif first_move is None and not game.over:
        _advance_to(game, actor)
        if not game.over:
            game.apply(static_equity_continuation(game))
    net = 0.0
    actor_points = 0.0
    # opponent reply 1
    if not game.over:
        _advance_to(game, 1 - actor)
    if not game.over:
        mv = static_equity_continuation(game)
        net -= float(int(mv.score)) if mv.kind == "play" else 0.0
        game.apply(mv)
    # decision 1
    if not game.over:
        _advance_to(game, actor)
    if not game.over:
        mv = _decision_move(game, policy)
        pts = float(int(mv.score)) if mv.kind == "play" else 0.0
        actor_points += pts
        net += pts
        game.apply(mv)
    # opponent reply 2
    if not game.over:
        _advance_to(game, 1 - actor)
    if not game.over:
        mv = static_equity_continuation(game)
        net -= float(int(mv.score)) if mv.kind == "play" else 0.0
        game.apply(mv)
    # decision 2: always break (static)
    if not game.over:
        _advance_to(game, actor)
    if not game.over:
        mv = static_equity_continuation(game)
        pts = float(int(mv.score)) if mv.kind == "play" else 0.0
        actor_points += pts
        net += pts
        game.apply(mv)
    return {"net": float(net), "actor_points": float(actor_points)}


def _trajectory_after_move(view, move, world_seed, actor, policy):
    game = make_public_world(view, world_seed)
    return _follow_policy(game, actor, first_move=move, policy=policy)


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        records = []
        seq_spent = {0: [], 1: []}
        snaps = []
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            prev_spent = int(seq_spent[actor][-1]) if seq_spent[actor] else None
            if (len(game.history) >= MIN_HISTORY and bag >= MIN_BAG and len(view.rack) == 7
                    and len(snaps) < TRANSFER_SNAP_PER_GAME):
                support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                if any(len(m.placements) == 1 for m in support):
                    snaps.append({
                        "game_seed": int(seed), "ply": int(len(records)), "actor": actor,
                        "view": view,
                    })
            mv = static_equity_continuation(game)
            records.append({"player": int(actor), "score": int(mv.score) if mv.kind == "play" else 0})
            seq_spent[actor].append(int(_spent(mv)))
            game.apply(mv)
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            y = 0.0
            for rec in records[int(sn["ply"]):int(sn["ply"]) + 4]:
                y += float(rec["score"]) if int(rec["player"]) == actor else -float(rec["score"])
            valid.append({
                "game_seed": int(seed), "actor": actor, "ply": int(sn["ply"]),
                "view": sn["view"], "y": float(y),
            })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            mech_preds = []
            break_preds = []
            for w in range(TRANSFER_WORLDS):
                mech_preds.append(_follow_policy(make_public_world(sn["view"], base + w), int(sn["actor"]), first_move=None, policy="stopping")["net"])
                break_preds.append(_follow_policy(make_public_world(sn["view"], base + w), int(sn["actor"]), first_move=None, policy="break")["net"])
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "ply": int(sn["ply"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(mech_preds)),
                "static_pred": float(statistics.fmean(break_preds)),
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
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            if len(support) >= 2:
                floor = int(support[0].score)
                eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                if len(eligible) >= 2 and any(len(support[i].placements) == 1 for i in eligible):
                    return view, support, eligible, _tokens(view.rack)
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


def _eval_move_policy(view, move, actor, eval_seeds, policy):
    spreads, nets = [], []
    for ws in eval_seeds:
        g = make_public_world(view, ws)
        traj = _follow_policy(g, actor, first_move=move, policy=policy)
        nets.append(traj["net"])
        scores = finish_terminal_world(g)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "net": float(statistics.fmean(nets)),
    }


def _root_task(args):
    root_index, seed = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_stop = {}
    sel_refish = {}
    sel_break = {}
    cand_vals = {}
    refish_vals = {}
    for i in eligible:
        stop_vals = [_trajectory_after_move(view, support[i], ws, actor, "stopping")["net"] for ws in sel_seeds]
        refish_vals_list = [_trajectory_after_move(view, support[i], ws, actor, "refish")["net"] for ws in sel_seeds]
        break_vals = [_trajectory_after_move(view, support[i], ws, actor, "break")["net"] for ws in sel_seeds]
        sel_stop[i] = float(statistics.fmean(stop_vals))
        sel_refish[i] = float(statistics.fmean(refish_vals_list))
        sel_break[i] = float(statistics.fmean(break_vals))
        cand_vals[i] = eqs[i] + sel_stop[i]
        refish_vals[i] = eqs[i] + sel_refish[i]
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    pi = max(eligible, key=lambda i: (refish_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]

    def pack_for(move, policy):
        return _eval_move_policy(view, move, actor, eval_seeds, policy)

    cand_pack = pack_for(support[ci], "stopping")
    refish_pack = pack_for(support[pi], "refish")
    ctrl_pack = pack_for(support[bi], "break")
    nat_pack = pack_for(native, "break")
    # Fixed-policy returns of the candidate action itself (for the +2 gate):
    cand_refish_pack = pack_for(support[ci], "refish")
    cand_break_pack = pack_for(support[ci], "break")
    return {
        "root_index": int(root_index), "game_seed": int(seed),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "candidate_index": int(ci), "refish_index": int(pi), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_stop_candidate": float(sel_stop[ci]), "sel_stop_control": float(sel_stop[bi]),
        "sel_refish_candidate": float(sel_refish[ci]), "sel_break_candidate": float(sel_break[ci]),
        "cand": cand_pack, "refish": refish_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "cand_refish": cand_refish_pack, "cand_break": cand_break_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "mp_candidate_minus_native": float(cand_pack["mp"] - nat_pack["mp"]),
        "switched_vs_native": bool(_move_key(support[ci]) != _move_key(native)),
        "switched_vs_control": bool(ci != bi),
        "switched_vs_refish": bool(ci != pi),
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
            "schema": "mitsake-convert145-results/v1", "experiment": "CONVERT-145",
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
            "schema": "mitsake-convert145-results/v1", "experiment": "CONVERT-145",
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
        raise RuntimeError("invalid CONVERT145 root in tasks")

    def rmean(key, sub=None):
        data = rows if sub is None else sub
        return float(statistics.fmean(float(r[key]) for r in data)) if data else 0.0

    def pmean(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_net = pmean("cand", "net")
    cand_refish_net = pmean("cand_refish", "net")
    cand_break_net = pmean("cand_break", "net")
    gain_vs_refish = float(cand_net - cand_refish_net)
    gain_vs_break = float(cand_net - cand_break_net)
    cand_spread = pmean("cand", "spread")
    ctrl_spread = pmean("ctrl", "spread")
    nat_spread = pmean("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "gain_vs_refish_ge_2": bool(gain_vs_refish >= 2.0),
        "gain_vs_break_ge_2": bool(gain_vs_break >= 2.0),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "mp_gt_native": bool(pmean("cand", "mp") > pmean("nat", "mp")),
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
        "schema": "mitsake-convert145-results/v1", "experiment": "CONVERT-145",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_net": cand_net,
        "candidate_action_refish_net": cand_refish_net,
        "candidate_action_break_net": cand_break_net,
        "refish_action_net": pmean("cand_refish", "net"),
        "gain_vs_refish": gain_vs_refish, "gain_vs_break": gain_vs_break,
        "control_net": pmean("ctrl", "net"), "native_net": pmean("nat", "net"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_refish": pmean("refish", "spread"), "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": pmean("cand", "mp"),
        "eval_mp_control": pmean("ctrl", "mp"),
        "eval_mp_refish": pmean("refish", "mp"), "eval_mp_native": pmean("nat", "mp"),
        "sel_stop_candidate_mean": float(statistics.fmean(r["sel_stop_candidate"] for r in rows)),
        "sel_stop_control_mean": float(statistics.fmean(r["sel_stop_control"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_refish": int(sum(r["switched_vs_refish"] for r in rows)),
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



