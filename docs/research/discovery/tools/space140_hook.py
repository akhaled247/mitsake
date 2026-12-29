"""SPACE-140 productive-hook renewal pricing local screen."""
from __future__ import annotations

import json
import statistics
import sys
import time
from collections import Counter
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
RESULT_PATH = DISCOVERY / "SPACE140_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1322643001
ROOT_MAX = 1322644200
ROOTS = 60
TRANSFER_START = 1322645001
TRANSFER_GAMES = 40
SEL_START = 1322646001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1322647001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1322650001
EVAL_WORLDS = 16
AGENT_START = 1322660001
BOOT_SEED = 1322664001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RENEWAL_WEIGHT = 0.5
MIN_HISTORY = 2
MIN_BAG = 20
HOOK_THRESHOLD = 15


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


def _productive_hooks(view):
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    counts = Counter()
    for m in plays:
        if int(m.score) >= HOOK_THRESHOLD:
            for cell in {(int(p.row), int(p.col)) for p in m.placements}:
                counts[cell] += 1
    return counts


def _advance_to(game, player):
    guard = 0
    while not game.over and int(game.turn) != int(player) and guard < 10:
        game.apply(static_equity_continuation(game))
        guard += 1


def _follow_hooks(game, actor, first_move=None):
    actor = int(actor)
    if first_move is not None and not game.over:
        game.apply(first_move)
    elif first_move is None and not game.over:
        _advance_to(game, actor)
        if not game.over:
            game.apply(static_equity_continuation(game))
    inventories = []
    for _turn in range(2):
        if game.over:
            inventories.append(0)
            continue
        _advance_to(game, actor)
        if game.over:
            inventories.append(0)
            continue
        inventories.append(int(len(_productive_hooks(game.public_view()))))
        game.apply(static_equity_continuation(game))
    while len(inventories) < 2:
        inventories.append(0)
    return {"H1": float(inventories[0]), "H2": float(inventories[1])}


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    return _follow_hooks(game, actor, first_move=move)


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
            hooks = _productive_hooks(view)
            if (len(game.history) >= MIN_HISTORY and int(view.bag_count) >= MIN_BAG
                    and len(snaps) < TRANSFER_SNAP_PER_GAME):
                snaps.append({
                    "game_seed": int(seed), "actor": actor, "own_index": int(len(seq[actor])),
                    "view": view, "inventory_now": int(len(hooks)),
                })
            seq[actor].append(int(len(hooks)))
            game.apply(static_equity_continuation(game))
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            idx = int(sn["own_index"])
            y = float(seq[actor][idx + 1]) if idx + 1 < len(seq[actor]) else 0.0
            valid.append({
                "game_seed": int(seed), "actor": actor, "own_index": int(idx),
                "view": sn["view"], "inventory_now": int(sn["inventory_now"]), "y": float(y),
            })
        valid.sort(key=lambda r: r["own_index"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_hooks(world, int(sn["actor"]), first_move=None)["H1"])
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "own_index": int(sn["own_index"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(sn["inventory_now"]),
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
    hooks = _productive_hooks(view)
    scarce = {cell for cell, cnt in hooks.items() if int(cnt) <= 2}
    if not scarce:
        return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None

    def uses_scarce(m):
        return any((int(p.row), int(p.col)) in scarce for p in m.placements)

    flags = [uses_scarce(support[i]) for i in eligible]
    if not (any(flags) and not all(flags)):
        return None
    return view, support, eligible, _tokens(view.rack), int(len(hooks))


def _eval_move(view, move, actor, root_hooks, eval_seeds):
    spreads, renewals = [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        renewals.append(float(((traj["H1"] + traj["H2"]) / 2.0) - float(root_hooks)))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "renewal": float(statistics.fmean(renewals)),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, root_hooks = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_renewal = {}
    cand_vals = {}
    for i in eligible:
        vals = []
        for ws in sel_seeds:
            traj = _trajectory_after_move(view, support[i], ws, actor)
            vals.append(float(((traj["H1"] + traj["H2"]) / 2.0) - float(root_hooks)))
        sel_renewal[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] + RENEWAL_WEIGHT * sel_renewal[i]
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    cache = {}

    def pack_for(move):
        key = _move_key(move)
        if key not in cache:
            cache[key] = _eval_move(view, move, actor, root_hooks, eval_seeds)
        return cache[key]

    cand_pack = pack_for(support[ci])
    ctrl_pack = pack_for(support[bi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "root_hooks": int(root_hooks),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "candidate_index": int(ci), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_renewal_candidate": float(sel_renewal[ci]), "sel_renewal_control": float(sel_renewal[bi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "mp_candidate_minus_native": float(cand_pack["mp"] - nat_pack["mp"]),
        "renewal_delta_candidate_minus_control": float(cand_pack["renewal"] - ctrl_pack["renewal"]),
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
    if not (transfer["gate_mae_reduction_ge_5pct"] and transfer["gate_transfer_f_gt_1"]):
        result = {
            "schema": "mitsake-space140-results/v1", "experiment": "SPACE-140",
            "status": "failed_prediction", "policy_evaluated": False,
            "policy_reason": "hook MAE reduction <5% or transfer F <= 1; policy stage not run",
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
            "schema": "mitsake-space140-results/v1", "experiment": "SPACE-140",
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
        raise RuntimeError("invalid SPACE140 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_mp = mean_pack("cand", "mp")
    nat_mp = mean_pack("nat", "mp")
    ctrl_mp = mean_pack("ctrl", "mp")
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    mp_delta = [float(r["mp_candidate_minus_native"]) for r in rows]
    mp_ci = _boot_ci(mp_delta, BOOT_SEED)
    gates = {
        "mae_reduction_ge_5pct": bool(transfer["gate_mae_reduction_ge_5pct"]),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "mp_gt_native": bool(cand_mp > nat_mp),
        "mp_delta_ci_lower_gt_0": bool(mp_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_renewal": float(statistics.fmean(r["cand"]["renewal"] for r in sub)) if sub else None,
            "control_renewal": float(statistics.fmean(r["ctrl"]["renewal"] for r in sub)) if sub else None,
            "candidate_mp": float(statistics.fmean(r["cand"]["mp"] for r in sub)) if sub else None,
            "native_mp": float(statistics.fmean(r["nat"]["mp"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-space140-results/v1", "experiment": "SPACE-140",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_renewal": mean_pack("cand", "renewal"),
        "control_renewal": mean_pack("ctrl", "renewal"),
        "native_renewal": mean_pack("nat", "renewal"),
        "root_hooks_mean": float(statistics.fmean(r["root_hooks"] for r in rows)),
        "eval_mp_candidate": cand_mp, "eval_mp_control": ctrl_mp, "eval_mp_native": nat_mp,
        "mp_candidate_minus_native": float(statistics.fmean(mp_delta)),
        "mp_candidate_minus_native_ci95": mp_ci,
        "mp_candidate_minus_control": float(cand_mp - ctrl_mp),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(r["spread_candidate_minus_native"] for r in rows)),
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "sel_renewal_candidate_mean": float(statistics.fmean(r["sel_renewal_candidate"] for r in rows)),
        "sel_renewal_control_mean": float(statistics.fmean(r["sel_renewal_control"] for r in rows)),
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



