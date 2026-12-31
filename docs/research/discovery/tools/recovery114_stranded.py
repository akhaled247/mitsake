"""RECOVERY-114 expensive-tile carrying-cost pricing local screen."""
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
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "RECOVERY114_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1379834001
ROOT_MAX = 1379839999
ROOTS = 60
SEL_START = 1379840001
SEL_WORLDS = 12
EVAL_START = 1379850001
EVAL_WORLDS = 16
AGENT_START = 1379860001
TRANSFER_START = 1379870001
TRANSFER_GAMES = 40
TRANSFER_WORLD_START = 1379871001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
BOOT_SEED = 1379880001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
CARRY = 0.30
MIN_HISTORY = 2
MIN_BAG = 8
FACE = {"J": 8, "X": 8, "Q": 10, "Z": 10}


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


def _exp_face(tokens):
    return int(sum(FACE.get(t, 0) for t in tokens))


def _move_exp_face(move):
    if move.kind == "play":
        return int(sum(FACE.get(str(p.letter).upper(), 0) for p in move.placements if not p.is_blank))
    if move.kind == "exchange":
        return int(sum(FACE.get(str(t).upper(), 0) for t in move.exchange))
    return 0


def _follow_stranded(game, actor, turns=3):
    stranded = 0.0
    sale_next = 0.0
    forced_face = 0.0
    recorded = 0
    guard = 0
    while recorded < turns and not game.over and guard < 40:
        if int(game.turn) != actor:
            game.apply(static_equity_continuation(game))
        else:
            toks = _tokens(game.racks[actor])
            stranded += float(_exp_face(toks))
            recorded += 1
            mv = static_equity_continuation(game)
            if mv.kind == "play":
                sale_next += float(_move_exp_face(mv))
            elif mv.kind == "exchange":
                forced_face += float(_move_exp_face(mv))
            game.apply(mv)
        guard += 1
    return {
        "stranded": float(stranded),
        "sale_next": float(sale_next),
        "forced": float(forced_face),
        "recorded": int(recorded),
    }


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    game.apply(move)
    return _follow_stranded(game, actor, turns=3)


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        seq = {0: [], 1: []}
        snaps = {0: [], 1: []}
        ply = 0
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            exp_face = _exp_face(_tokens(view.rack))
            if exp_face > 0 and len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                snaps[actor].append({
                    "own_index": len(seq[actor]), "ply": int(ply),
                    "view": view, "actor": actor, "exp_face": int(exp_face),
                })
            seq[actor].append(int(exp_face))
            game.apply(static_equity_continuation(game))
            ply += 1
            if ply > 180:
                raise RuntimeError("RECOVERY114 transfer plies")
        valid = []
        for actor in (0, 1):
            values = seq[actor]
            for sn in snaps[actor]:
                idx = int(sn["own_index"])
                if idx + 2 < len(values):
                    valid.append({
                        "ply": int(sn["ply"]), "actor": int(actor),
                        "view": sn["view"], "exp_face": int(sn["exp_face"]),
                        "y": float(sum(values[idx:idx + 3])),
                    })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_stranded(world, int(sn["actor"]), turns=3)["stranded"])
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(3.0 * int(sn["exp_face"])),
                "exp_face": int(sn["exp_face"]),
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
    init_tokens = _tokens(view.rack)
    init_face = _exp_face(init_tokens)
    if init_face < 8:
        return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    kept_face = [_exp_face(remaining_letters(view.rack, m.placements)) for m in support]
    elig_kept = [kept_face[i] for i in eligible]
    if max(elig_kept) - min(elig_kept) < 8:
        return None
    return view, support, eligible, kept_face, init_tokens, init_face


def _eval_move(view, move, actor, eval_seeds):
    spreads, stranded, sale, forced = [], [], [], []
    root_sale = float(_move_exp_face(move)) if move.kind == "play" else 0.0
    root_forced = float(_move_exp_face(move)) if move.kind == "exchange" else 0.0
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        stranded.append(traj["stranded"])
        sale.append(root_sale + traj["sale_next"])
        forced.append(root_forced + traj["forced"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "stranded": float(statistics.fmean(stranded)),
        "sale": float(statistics.fmean(sale)),
        "forced": float(statistics.fmean(forced)),
        "root_sale": float(root_sale),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, kept_face, init_tokens, init_face = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_stranded = {}
    cand_vals = {}
    pen_vals = {}
    for i in eligible:
        vals = [_trajectory_after_move(view, support[i], ws, actor)["stranded"] for ws in sel_seeds]
        sel_stranded[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] - CARRY * sel_stranded[i]
        pen_vals[i] = eqs[i] - (3.0 * CARRY) * float(kept_face[i])
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    pi = max(eligible, key=lambda i: (pen_vals[i], -i))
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
    pen_pack = pack_for(support[pi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "initial_exp_face": int(init_face),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "kept_face": [int(x) for x in kept_face],
        "candidate_index": int(ci), "control_index": int(bi),
        "penalty_index": int(pi), "native_index": (int(ni) if ni is not None else None),
        "sel_stranded_candidate": float(sel_stranded[ci]),
        "sel_stranded_control": float(sel_stranded[bi]),
        "sel_stranded_penalty": float(sel_stranded[pi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "pen": pen_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "stranded_delta_candidate_minus_control": float(cand_pack["stranded"] - ctrl_pack["stranded"]),
        "stranded_delta_candidate_minus_penalty": float(cand_pack["stranded"] - pen_pack["stranded"]),
        "sale_delta_candidate_minus_control": float(cand_pack["sale"] - ctrl_pack["sale"]),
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
            "schema": "mitsake-recovery114-results/v1", "experiment": "RECOVERY-114",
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
            "schema": "mitsake-recovery114-results/v1", "experiment": "RECOVERY-114",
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
        raise RuntimeError("invalid RECOVERY114 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_stranded = mean_pack("cand", "stranded")
    ctrl_stranded = mean_pack("ctrl", "stranded")
    pen_stranded = mean_pack("pen", "stranded")
    nat_stranded = mean_pack("nat", "stranded")
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    pen_spread = mean_pack("pen", "spread")
    nat_spread = mean_pack("nat", "spread")
    cand_sale = mean_pack("cand", "sale")
    ctrl_sale = mean_pack("ctrl", "sale")
    reduction = float((ctrl_stranded - cand_stranded) / ctrl_stranded) if ctrl_stranded > 0 else 0.0
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "stranded_reduction_ge_10pct": bool(reduction >= 0.10),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "sale_proceeds_not_lower_than_control": bool(cand_sale >= ctrl_sale),
        "stranded_not_greater_than_static_penalty": bool(cand_stranded <= pen_stranded),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "mp_gt_static_control": bool(mean_pack("cand", "mp") > mean_pack("ctrl", "mp")),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_stranded": float(statistics.fmean(r["cand"]["stranded"] for r in sub)) if sub else None,
            "control_stranded": float(statistics.fmean(r["ctrl"]["stranded"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-recovery114-results/v1", "experiment": "RECOVERY-114",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "carry": CARRY, "transfer": transfer_summary,
        "candidate_stranded": cand_stranded, "control_stranded": ctrl_stranded,
        "penalty_stranded": pen_stranded, "native_stranded": nat_stranded,
        "stranded_reduction": reduction,
        "stranded_vs_penalty_delta": float(cand_stranded - pen_stranded),
        "candidate_sale": cand_sale, "control_sale": ctrl_sale,
        "penalty_sale": mean_pack("pen", "sale"), "native_sale": mean_pack("nat", "sale"),
        "candidate_forced": mean_pack("cand", "forced"),
        "control_forced": mean_pack("ctrl", "forced"),
        "penalty_forced": mean_pack("pen", "forced"),
        "native_forced": mean_pack("nat", "forced"),
        "candidate_root_sale": mean_pack("cand", "root_sale"),
        "control_root_sale": mean_pack("ctrl", "root_sale"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_penalty": pen_spread, "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "spread_candidate_minus_penalty": float(cand_spread - pen_spread),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_penalty": mean_pack("pen", "mp"),
        "eval_mp_native": mean_pack("nat", "mp"),
        "sel_stranded_candidate_mean": float(statistics.fmean(r["sel_stranded_candidate"] for r in rows)),
        "sel_stranded_control_mean": float(statistics.fmean(r["sel_stranded_control"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_penalty": int(sum(r["candidate_index"] != r["penalty_index"] for r in rows)),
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
