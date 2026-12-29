"""SPACE-G01 equal-score placements outside the six: fixed local screen."""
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
    native_best_play,
    native_g01_geometry_alternative,
    native_list_plays,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "SPACEG01_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1327440001
ROOT_MAX = 1327441200
ROOTS = 60
TRANSFER_START = 1327450001
TRANSFER_GAMES = 40
SEL_START = 1327451001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1327452001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1327460001
EVAL_WORLDS = 16
AGENT_START = 1327470001
BOOT_SEED = 1327470101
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


def _spent_signature(move):
    return tuple(sorted("?" if p.is_blank else str(p.letter).upper() for p in move.placements))


def _mobility(view):
    return int(len(native_list_plays(view.board, view.rack, view.lexicon)))


def _next_mobility2(game, actor, first_move=None):
    if first_move is not None and not game.over:
        game.apply(first_move)
    elif first_move is None and not game.over:
        if int(game.turn) == int(actor):
            game.apply(static_equity_continuation(game))
    for _ in range(3):
        if game.over:
            break
        game.apply(static_equity_continuation(game))
    guard = 0
    while not game.over and int(game.turn) != int(actor) and guard < 4:
        game.apply(static_equity_continuation(game))
        guard += 1
    if game.over:
        return 0.0
    return float(_mobility(game.public_view()))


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
            mobility = _mobility(view)
            if len(game.history) >= MIN_HISTORY and int(view.bag_count) >= MIN_BAG and len(snaps) < TRANSFER_SNAP_PER_GAME:
                snaps.append({
                    "game_seed": int(seed), "actor": actor, "own_index": int(len(seq[actor])),
                    "view": view, "mobility_now": int(mobility),
                })
            seq[actor].append(int(mobility))
            game.apply(static_equity_continuation(game))
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            idx = int(sn["own_index"])
            y = float(seq[actor][idx + 2]) if idx + 2 < len(seq[actor]) else 0.0
            valid.append({
                "game_seed": int(seed), "actor": actor, "own_index": int(idx),
                "view": sn["view"], "mobility_now": int(sn["mobility_now"]), "y": float(y),
            })
        valid.sort(key=lambda r: r["own_index"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_next_mobility2(world, int(sn["actor"]), first_move=None))
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "own_index": int(sn["own_index"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(sn["mobility_now"]),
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
        mae_mech = float(np.mean([abs(r["mech_pred"] - r["y"]) for r in rows]))
        mae_static = float(np.mean([abs(r["static_pred"] - r["y"]) for r in rows]))
        mse_mech = float(np.mean([(r["mech_pred"] - r["y"]) ** 2 for r in rows]))
        mse_static = float(np.mean([(r["static_pred"] - r["y"]) ** 2 for r in rows]))
        reduction = float((mae_static - mae_mech) / mae_static) if mae_static > 0 else 0.0
        f_ratio = float(mse_static / mse_mech) if mse_mech > 0 else 0.0
    else:
        mae_mech = mae_static = mse_mech = mse_static = reduction = f_ratio = 0.0
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "mae_mechanistic": mae_mech, "mae_static": mae_static,
        "mse_mechanistic": mse_mech, "mse_static": mse_static,
        "mae_reduction": reduction, "transfer_f": f_ratio,
        "gate_mae_reduction_ge_5pct": bool(reduction >= 0.05),
        "gate_transfer_f_gt_1": bool(f_ratio > 1.0),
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
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    return view, support, eligible, _tokens(view.rack)


def _eval_move(view, move, actor, eval_seeds):
    spreads = []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens = made
    t0 = time.perf_counter()
    actor = int(view.player)
    incumbent = _champion(AGENT_START + root_index).choose(view)
    # Native G01 selector (all placements, incl. outside six)
    cand_move = incumbent
    switched = False
    g01_info = {}
    if incumbent.kind == "play" and incumbent.placements:
        out = native_g01_geometry_alternative(view, incumbent, 1400000000 + int(root_index), time_budget_ms=None)
        (selected, completed, other_available, distinct_boards, inc_mean,
         sel_mean, improvement, shrunk, rack_draws, elapsed_ms) = out
        g01_info = {
            "completed": bool(completed), "other_available": bool(other_available),
            "distinct_boards": int(distinct_boards),
            "incumbent_reply_mean": float(inc_mean), "selected_reply_mean": float(sel_mean),
            "improvement": float(improvement), "shrunk": float(shrunk),
            "rack_draws": int(rack_draws), "elapsed_ms": float(elapsed_ms),
        }
        if completed and selected is not None and selected.kind == "play" and _move_key(selected) != _move_key(incumbent):
            if int(selected.score) == int(incumbent.score) and _spent_signature(selected) == _spent_signature(incumbent):
                cand_move = selected
                switched = True
            else:
                raise RuntimeError("G01 legality invariant violated")
    support_keys = [_move_key(m) for m in support]
    cand_in_six = bool(switched and _move_key(cand_move) in support_keys)
    cand_outside = bool(switched and not cand_in_six)
    # Within-six comparator: tied support alternatives minimizing mean max reply
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    tied = [m for m in support if m.kind == "play" and int(m.score) == int(incumbent.score)
            and _spent_signature(m) == _spent_signature(incumbent) and _move_key(m) != _move_key(incumbent)]
    comp_move = incumbent
    if tied:
        best = None
        best_reply = None
        for m in tied:
            vals = []
            for ws in sel_seeds:
                gw = make_public_world(view, ws)
                gw.apply(m)
                if gw.over:
                    vals.append(0.0)
                    continue
                opp = gw.public_view()
                reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
                vals.append(float(int(reply.score)) if reply is not None and reply.kind == "play" else 0.0)
            mean_reply = float(statistics.fmean(vals))
            if best_reply is None or mean_reply < best_reply:
                best_reply = mean_reply
                best = m
        if best is not None:
            comp_move = best
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    cache = {}

    def pack_for(move):
        key = _move_key(move)
        if key not in cache:
            cache[key] = _eval_move(view, move, actor, eval_seeds)
        return cache[key]

    cand_pack = pack_for(cand_move)
    comp_pack = pack_for(comp_move)
    ctrl_pack = pack_for(support[bi])
    inc_pack = pack_for(incumbent)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "incumbent_score": int(incumbent.score),
        "candidate_score": int(cand_move.score),
        "switched": bool(switched), "cand_in_six": bool(cand_in_six), "cand_outside": bool(cand_outside),
        "g01": g01_info,
        "cand": cand_pack, "comp": comp_pack, "ctrl": ctrl_pack, "inc": inc_pack,
        "spread_candidate_minus_incumbent": float(cand_pack["spread"] - inc_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "mp_candidate_minus_incumbent": float(cand_pack["mp"] - inc_pack["mp"]),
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
    if not (transfer["gate_mae_reduction_ge_5pct"] and transfer["gate_transfer_f_gt_1"]):
        result = {
            "schema": "mitsake-spaceg01-results/v1", "experiment": "SPACE-G01",
            "status": "failed_prediction", "policy_evaluated": False,
            "policy_reason": "mobility MAE reduction <5% or transfer F <= 1; policy stage not run",
            "gates": {
                "mae_reduction_ge_5pct": bool(transfer["gate_mae_reduction_ge_5pct"]),
                "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
            },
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
            "schema": "mitsake-spaceg01-results/v1", "experiment": "SPACE-G01",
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
        raise RuntimeError("invalid SPACEG01 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_spread = mean_pack("cand", "spread")
    inc_spread = mean_pack("inc", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    comp_spread = mean_pack("comp", "spread")
    deltas = [float(r["spread_candidate_minus_incumbent"]) for r in rows]
    delta_ci = _boot_ci(deltas, BOOT_SEED)
    switches = int(sum(1 for r in rows if r["switched"]))
    inside_switches = int(sum(1 for r in rows if r["cand_in_six"]))
    outside_switches = int(sum(1 for r in rows if r["cand_outside"]))
    outside_rows = [r for r in rows if r["cand_outside"]]
    inside_rows = [r for r in rows if r["cand_in_six"]]
    def sub_delta(sub):
        return float(statistics.fmean(float(r["spread_candidate_minus_incumbent"]) for r in sub)) if sub else None
    gates = {
        "mae_reduction_ge_5pct": bool(transfer["gate_mae_reduction_ge_5pct"]),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "spread_gt_incumbent": bool(cand_spread > inc_spread),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "paired_spread_ci_lower_gt_0": bool(delta_ci[0] > 0.0),
        "switches_ge_4pct": bool(switches >= 0.04 * len(rows)),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "switches": int(sum(1 for r in sub if r["switched"])),
            "outside_switches": int(sum(1 for r in sub if r["cand_outside"])),
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "incumbent_spread": float(statistics.fmean(r["inc"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-spaceg01-results/v1", "experiment": "SPACE-G01",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "eval_spread_candidate": cand_spread, "eval_spread_incumbent": inc_spread,
        "eval_spread_control": ctrl_spread, "eval_spread_comparator": comp_spread,
        "spread_candidate_minus_incumbent": float(statistics.fmean(deltas)),
        "spread_candidate_minus_incumbent_ci95": delta_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_incumbent": mean_pack("inc", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_comparator": mean_pack("comp", "mp"),
        "switches": switches, "inside_switches": inside_switches, "outside_switches": outside_switches,
        "inside_spread_delta": sub_delta(inside_rows),
        "outside_spread_delta": sub_delta(outside_rows),
        "outside_spread_candidate": float(statistics.fmean(r["cand"]["spread"] for r in outside_rows)) if outside_rows else None,
        "outside_spread_incumbent": float(statistics.fmean(r["inc"]["spread"] for r in outside_rows)) if outside_rows else None,
        "g01_other_available_roots": int(sum(1 for r in rows if r["g01"].get("other_available"))),
        "g01_distinct_boards_sum": int(sum(int(r["g01"].get("distinct_boards", 0)) for r in rows)),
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



