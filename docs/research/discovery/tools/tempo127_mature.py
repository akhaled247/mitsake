"""TEMPO-127 two-turn setup maturation pricing local screen."""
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
from scrabble_engine.evaluate import equity, leave_value, remaining_letters  # noqa: E402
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
RESULT_PATH = DISCOVERY / "TEMPO127_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1315891001
ROOT_MAX = 1315892200
ROOTS = 60
TRANSFER_START = 1315895001
TRANSFER_GAMES = 40
SEL_START = 1315896001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1315897001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1315900001
EVAL_WORLDS = 16
AGENT_START = 1315910001
BOOT_SEED = 1315920001
MIN_HISTORY = 2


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


def _advance_to_actor(game, actor):
    guard = 0
    while not game.over and int(game.turn) != int(actor) and guard < 10:
        game.apply(static_equity_continuation(game))
        guard += 1


def _follow_setup(game, actor, first_move=None):
    points = 0.0
    live_flags = []
    if first_move is not None and not game.over:
        game.apply(first_move)
    elif first_move is None and not game.over:
        _advance_to_actor(game, actor)
        if not game.over:
            game.apply(static_equity_continuation(game))
    guard = 0
    while len(live_flags) < 2 and not game.over and guard < 20:
        _advance_to_actor(game, actor)
        if game.over:
            break
        mv = static_equity_continuation(game)
        live = bool(mv.kind == "play" and int(mv.score) > 0)
        live_flags.append(live)
        points += float(int(mv.score)) if mv.kind == "play" else 0.0
        game.apply(mv)
        guard += 1
    matured = bool(len(live_flags) == 2 and all(live_flags))
    return {
        "next2": float(points),
        "matured_payoff": float(points if matured else 0.0),
        "expired": float(0.0 if matured else 1.0),
    }


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    return _follow_setup(game, actor, first_move=move)


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        seq = {0: [], 1: []}
        snaps = []
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            if 8 <= bag <= 25 and len(game.history) >= MIN_HISTORY and len(snaps) < TRANSFER_SNAP_PER_GAME:
                hist = [float(s) for s, _live in seq[actor]]
                mean_score = float(statistics.fmean(hist)) if hist else 35.0
                snaps.append({
                    "game_seed": int(seed), "actor": actor, "own_index": int(len(seq[actor])),
                    "view": view, "static_pred": float(2.0 * mean_score),
                })
            mv = static_equity_continuation(game)
            live = bool(mv.kind == "play" and int(mv.score) > 0)
            seq[actor].append((float(int(mv.score)) if mv.kind == "play" else 0.0, live))
            game.apply(mv)
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            idx = int(sn["own_index"])
            nxt = seq[actor][idx + 1:idx + 3]
            matured = bool(len(nxt) == 2 and all(live for _s, live in nxt))
            y = float(sum(s for s, _live in nxt)) if matured else 0.0
            valid.append({
                "game_seed": int(seed), "actor": actor, "view": sn["view"],
                "static_pred": float(sn["static_pred"]), "y": float(y),
                "own_index": int(idx),
            })
        valid.sort(key=lambda r: r["own_index"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_setup(world, int(sn["actor"]), first_move=None)["matured_payoff"])
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "own_index": int(sn["own_index"]),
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
    rows.sort(key=lambda r: (r["game_seed"], r["own_index"]))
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
        bag = int(view.bag_count)
        if 8 <= bag <= 25 and int(view.opponent_rack_size) > 0:
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            if len(support) >= 2:
                floor = int(support[0].score)
                eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                if len(eligible) >= 2:
                    kept_sizes = [int(len(remaining_letters(view.rack, support[i].placements))) for i in eligible]
                    if any(s >= 3 for s in kept_sizes) and any(s <= 2 for s in kept_sizes):
                        all_kept = [int(len(remaining_letters(view.rack, m.placements))) for m in support]
                        return view, support, eligible, _tokens(view.rack), all_kept
        game.apply(static_equity_continuation(game))
    return None


def _eval_move(view, move, actor, eval_seeds):
    spreads, expireds, next2s, matureds = [], [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        expireds.append(traj["expired"])
        next2s.append(traj["next2"])
        matureds.append(traj["matured_payoff"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "expired": float(statistics.fmean(expireds)),
        "next2": float(statistics.fmean(next2s)),
        "matured": float(statistics.fmean(matureds)),
    }


def _root_task(args):
    root_index, seed = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, kept_sizes = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_mat = {}
    sel_next2 = {}
    cand_vals = {}
    cert_vals = {}
    for i in eligible:
        trajs = [_trajectory_after_move(view, support[i], ws, actor) for ws in sel_seeds]
        sel_mat[i] = float(statistics.fmean(t["matured_payoff"] for t in trajs))
        sel_next2[i] = float(statistics.fmean(t["next2"] for t in trajs))
        cand_vals[i] = eqs[i] + sel_mat[i]
        cert_vals[i] = eqs[i] + sel_next2[i]
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    pi = max(eligible, key=lambda i: (cert_vals[i], -i))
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
    cert_pack = pack_for(support[pi])
    ctrl_pack = pack_for(support[bi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "kept_sizes": [int(x) for x in kept_sizes],
        "candidate_index": int(ci), "certain_index": int(pi), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_mat_candidate": float(sel_mat[ci]), "sel_mat_control": float(sel_mat[bi]),
        "sel_next2_candidate": float(sel_next2[ci]), "sel_next2_control": float(sel_next2[bi]),
        "cand": cand_pack, "cert": cert_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "switched_vs_native": bool(_move_key(support[ci]) != _move_key(native)),
        "switched_vs_control": bool(ci != bi),
        "switched_vs_certain": bool(ci != pi),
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
            "schema": "mitsake-tempo127-results/v1", "experiment": "TEMPO-127",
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
        if _root_from_seed(lex, seed) is not None:
            roots.append((len(roots), int(seed)))
        seed += 1
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-tempo127-results/v1", "experiment": "TEMPO-127",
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
        raise RuntimeError("invalid TEMPO127 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_exp = mean_pack("cand", "expired")
    ctrl_exp = mean_pack("ctrl", "expired")
    nat_exp = mean_pack("nat", "expired")
    exp_reduction = float((ctrl_exp - cand_exp) / ctrl_exp) if ctrl_exp > 0 else 0.0
    cand_next2 = mean_pack("cand", "next2")
    ctrl_next2 = mean_pack("ctrl", "next2")
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "expired_reduction_ge_15pct": bool(exp_reduction >= 0.15),
        "next2_not_lower_than_control": bool(cand_next2 >= ctrl_next2),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_expired": float(statistics.fmean(r["cand"]["expired"] for r in sub)) if sub else None,
            "control_expired": float(statistics.fmean(r["ctrl"]["expired"] for r in sub)) if sub else None,
            "candidate_next2": float(statistics.fmean(r["cand"]["next2"] for r in sub)) if sub else None,
            "control_next2": float(statistics.fmean(r["ctrl"]["next2"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-tempo127-results/v1", "experiment": "TEMPO-127",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_expired": cand_exp, "control_expired": ctrl_exp, "native_expired": nat_exp,
        "certain_expired": mean_pack("cert", "expired"),
        "expired_reduction": exp_reduction,
        "candidate_next2": cand_next2, "control_next2": ctrl_next2,
        "native_next2": mean_pack("nat", "next2"), "certain_next2": mean_pack("cert", "next2"),
        "candidate_matured": mean_pack("cand", "matured"),
        "control_matured": mean_pack("ctrl", "matured"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_certain": mean_pack("cert", "spread"), "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_certain": mean_pack("cert", "mp"), "eval_mp_native": mean_pack("nat", "mp"),
        "bag_count_mean": float(statistics.fmean(r["bag_count"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_certain": int(sum(r["switched_vs_certain"] for r in rows)),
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



