"""TEMPO-125 rival refill denial at low bag local screen."""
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
RESULT_PATH = DISCOVERY / "TEMPO125_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1349741001
ROOT_MAX = 1349742200
ROOTS = 60
TRANSFER_START = 1349745001
TRANSFER_GAMES = 40
SEL_START = 1349746001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1349747001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1349750001
EVAL_WORLDS = 16
AGENT_START = 1349760001
BOOT_SEED = 1349770001
SHORTFALL_CHARGE = 2.0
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


def _draw_count(move):
    if move.kind == "play":
        return int(len(move.placements))
    if move.kind == "exchange":
        return int(len(move.exchange))
    return 0


def _do_move(game, move):
    player = int(game.turn)
    bag_before = int(len(game.bag))
    used = int(_draw_count(move))
    game.apply(move)
    if move.kind == "play":
        drawn = int(bag_before - len(game.bag))
    elif move.kind == "exchange":
        drawn = int(used if bag_before >= 7 else 0)
    else:
        drawn = 0
    shortfall = int(max(0, used - drawn)) if move.kind == "play" else 0
    score = int(move.score) if move.kind == "play" else 0
    return {"player": int(player), "score": int(score), "shortfall": int(shortfall)}


def _follow_deny(game, actor, first_move=None):
    records = []
    if first_move is not None and not game.over:
        records.append(_do_move(game, first_move))
    while len(records) < 4 and not game.over:
        records.append(_do_move(game, static_equity_continuation(game)))
    opp = 1 - int(actor)
    opp_next2 = float(sum(r["score"] for r in records if int(r["player"]) == opp))
    own_shortfall = 0.0
    own_next_points = 0.0
    actor_records = [r for r in records if int(r["player"]) == int(actor)]
    if len(actor_records) >= 2:
        own_shortfall = float(actor_records[1]["shortfall"])
        own_next_points = float(actor_records[1]["score"])
    return {"opp_next2": float(opp_next2), "own_shortfall": float(own_shortfall),
            "own_next_points": float(own_next_points)}


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        records = []
        snaps = []
        scores_by = {0: [], 1: []}
        ply = 0
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            if 7 <= bag <= 14 and len(game.history) >= MIN_HISTORY and len(snaps) < TRANSFER_SNAP_PER_GAME:
                hist = scores_by[1 - actor]
                opp_mean = float(statistics.fmean(hist)) if hist else 35.0
                snaps.append({
                    "game_seed": int(seed), "ply": int(ply), "actor": actor,
                    "view": view, "static_pred": float(2.0 * opp_mean),
                })
            mv = static_equity_continuation(game)
            rec = _do_move(game, mv)
            records.append(rec)
            scores_by[int(rec["player"])].append(float(rec["score"]))
            ply += 1
            if ply > 180:
                raise RuntimeError("TEMPO125 transfer plies")
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            opp_future = [float(r["score"]) for r in records[int(sn["ply"]):] if int(r["player"]) != actor]
            y = float(sum(opp_future[:2]))
            valid.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": actor,
                "view": sn["view"], "static_pred": float(sn["static_pred"]), "y": float(y),
            })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_deny(world, int(sn["actor"]), first_move=None)["opp_next2"])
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


def _root_from_seed(lex, seed):
    game = Game.new(lex, seed=seed)
    while not game.over:
        view = game.public_view()
        bag = int(view.bag_count)
        if 7 <= bag <= 14 and int(view.opponent_rack_size) > 0:
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            if len(support) >= 2:
                floor = int(support[0].score)
                eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                if len(eligible) >= 2:
                    return view, support, eligible, _tokens(view.rack)
        game.apply(static_equity_continuation(game))
    return None


def _eval_move(view, move, actor, eval_seeds):
    spreads, opp_next2s, shortfalls, own_nexts = [], [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _follow_deny(make_public_world(view, ws), actor, first_move=move)
        opp_next2s.append(traj["opp_next2"])
        shortfalls.append(traj["own_shortfall"])
        own_nexts.append(traj["own_next_points"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "opp_next2": float(statistics.fmean(opp_next2s)),
        "own_shortfall": float(statistics.fmean(shortfalls)),
        "own_next_points": float(statistics.fmean(own_nexts)),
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
    sel_opp = {}
    sel_short = {}
    cand_vals = {}
    for i in eligible:
        trajs = [_follow_deny(make_public_world(view, ws), actor, first_move=support[i]) for ws in sel_seeds]
        sel_opp[i] = float(statistics.fmean(t["opp_next2"] for t in trajs))
        sel_short[i] = float(statistics.fmean(t["own_shortfall"] for t in trajs))
        cand_vals[i] = eqs[i] - sel_opp[i] - SHORTFALL_CHARGE * sel_short[i]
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
        "root_index": int(root_index), "game_seed": int(seed),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "draw_counts": [int(_draw_count(m)) for m in support],
        "candidate_index": int(ci), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_opp_candidate": float(sel_opp[ci]), "sel_opp_control": float(sel_opp[bi]),
        "sel_short_candidate": float(sel_short[ci]), "sel_short_control": float(sel_short[bi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "opp_delta_candidate_minus_control": float(cand_pack["opp_next2"] - ctrl_pack["opp_next2"]),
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
            "schema": "mitsake-tempo125-results/v1", "experiment": "TEMPO-125",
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
            "schema": "mitsake-tempo125-results/v1", "experiment": "TEMPO-125",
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
        raise RuntimeError("invalid TEMPO125 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_opp = mean_pack("cand", "opp_next2")
    ctrl_opp = mean_pack("ctrl", "opp_next2")
    nat_opp = mean_pack("nat", "opp_next2")
    opp_reduction = float(ctrl_opp - cand_opp)
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "opp_reduction_ge_1": bool(opp_reduction >= 1.0),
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
            "candidate_opp": float(statistics.fmean(r["cand"]["opp_next2"] for r in sub)) if sub else None,
            "control_opp": float(statistics.fmean(r["ctrl"]["opp_next2"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-tempo125-results/v1", "experiment": "TEMPO-125",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_opp_next2": cand_opp, "control_opp_next2": ctrl_opp, "native_opp_next2": nat_opp,
        "opp_reduction": opp_reduction,
        "candidate_own_shortfall": mean_pack("cand", "own_shortfall"),
        "control_own_shortfall": mean_pack("ctrl", "own_shortfall"),
        "native_own_shortfall": mean_pack("nat", "own_shortfall"),
        "candidate_own_next_points": mean_pack("cand", "own_next_points"),
        "control_own_next_points": mean_pack("ctrl", "own_next_points"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_native": mean_pack("nat", "mp"),
        "sel_opp_candidate_mean": float(statistics.fmean(r["sel_opp_candidate"] for r in rows)),
        "sel_opp_control_mean": float(statistics.fmean(r["sel_opp_control"] for r in rows)),
        "bag_count_mean": float(statistics.fmean(r["bag_count"] for r in rows)),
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
