"""RECOVERY-115 leave expiry at partner exhaustion local screen."""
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
RESULT_PATH = DISCOVERY / "RECOVERY115_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1321840001
ROOT_MAX = 1321841200
ROOTS = 80
TRANSFER_START = 1321842001
TRANSFER_GAMES = 40
TRANSFER_WORLD_START = 1321843001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
BOOT_SEED = 1321845001
SEL_START = 1321850001
SEL_WORLDS = 12
EVAL_START = 1321860001
EVAL_WORLDS = 16
AGENT_START = 1321870001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
PENALTY = 3.0
MIN_HISTORY = 2
MIN_BAG = 8
VOWELS = set("AEIOU")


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


def _need_class(tokens):
    vowels = sum(1 for t in tokens if t in VOWELS)
    consonants = sum(1 for t in tokens if t != "?" and t not in VOWELS)
    sblank = sum(1 for t in tokens if t in ("S", "?"))
    if vowels <= 1 and consonants >= 3:
        return "V"
    if sblank <= 1 and vowels >= 3:
        return "SB"
    return None


def _supply_share(view, need_class):
    total = int(sum(int(c) for c in view.unseen.values()))
    if total <= 0:
        return 0.0
    if need_class == "V":
        return float(sum(int(view.unseen.get(l, 0)) for l in VOWELS) / total)
    return float((int(view.unseen.get("S", 0)) + int(view.unseen.get("?", 0))) / total)


def _kept_tokens(view, move):
    if move.kind == "play":
        return remaining_letters(view.rack, move.placements)
    if move.kind == "exchange":
        pool = list(_tokens(view.rack))
        for tok in move.exchange:
            tok = str(tok).upper()
            if tok in pool:
                pool.remove(tok)
        return pool
    return _tokens(view.rack)


def _follow_need(game, actor, target_class, turns=3):
    if target_class is None:
        return 0.0
    count = 0.0
    recorded = 0
    guard = 0
    while recorded < turns and not game.over and guard < 40:
        if int(game.turn) != actor:
            game.apply(static_equity_continuation(game))
        else:
            if _need_class(_tokens(game.racks[actor])) == target_class:
                count += 1.0
            recorded += 1
            game.apply(static_equity_continuation(game))
        guard += 1
    return float(count)


def _trajectory_after_move(view, move, world_seed, actor, target_class):
    if target_class is None:
        return 0.0
    game = make_public_world(view, world_seed)
    game.apply(move)
    return _follow_need(game, actor, target_class, turns=3)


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
            need = _need_class(_tokens(view.rack))
            if need is not None and len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                snaps[actor].append({
                    "own_index": len(seq[actor]), "ply": int(ply),
                    "view": view, "actor": actor, "need": need,
                })
            seq[actor].append(need)
            game.apply(static_equity_continuation(game))
            ply += 1
            if ply > 180:
                raise RuntimeError("RECOVERY115 transfer plies")
        valid = []
        for actor in (0, 1):
            values = seq[actor]
            for sn in snaps[actor]:
                idx = int(sn["own_index"])
                if idx + 2 < len(values):
                    y = float(sum(1 for c in values[idx:idx + 3] if c == sn["need"]))
                    valid.append({
                        "ply": int(sn["ply"]), "actor": int(actor),
                        "view": sn["view"], "need": sn["need"], "y": y,
                    })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_need(world, int(sn["actor"]), sn["need"], turns=3))
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "need": sn["need"], "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": 3.0,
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
    init_class = _need_class(init_tokens)
    if init_class is None:
        return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    kept_classes = [_need_class(remaining_letters(view.rack, m.placements)) for m in support]
    elig_classes = [kept_classes[i] for i in eligible]
    if not (any(c is not None for c in elig_classes) and any(c is None for c in elig_classes)):
        return None
    supply = _supply_share(view, init_class)
    return view, support, eligible, kept_classes, init_tokens, init_class, supply


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, kept_classes, init_tokens, init_class, supply = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_uncompleted = {}
    cand_vals = {}
    pen_vals = {}
    for i in eligible:
        vals = [_trajectory_after_move(view, support[i], ws, actor, kept_classes[i]) for ws in sel_seeds]
        sel_uncompleted[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] - PENALTY * sel_uncompleted[i]
        pen_vals[i] = eqs[i] - PENALTY * (1.0 if kept_classes[i] is not None else 0.0)
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    pi = max(eligible, key=lambda i: (pen_vals[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    spreads = {}
    mps = {}
    for i in range(len(support)):
        ss = []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            scores = finish_terminal_world(g)
            ss.append(float(int(scores[actor]) - int(scores[1 - actor])))
        spreads[i] = float(statistics.fmean(ss))
        mps[i] = float(statistics.fmean([_mp(v) for v in ss]))
    best = float(max(spreads.values()))
    if ni is None:
        nss = []
        for ws in eval_seeds:
            g = make_public_world(view, ws)
            g.apply(native)
            scores = finish_terminal_world(g)
            nss.append(float(int(scores[actor]) - int(scores[1 - actor])))
        nat_spread = float(statistics.fmean(nss))
        nat_mp = float(statistics.fmean([_mp(v) for v in nss]))
    else:
        nat_spread = spreads[ni]
        nat_mp = mps[ni]
    nat_class = _need_class(_kept_tokens(view, native))

    def uncompleted_for(move, target):
        vals = [_trajectory_after_move(view, move, ws, actor, target) for ws in eval_seeds]
        return float(statistics.fmean(vals))

    cand_uncompleted = uncompleted_for(support[ci], kept_classes[ci])
    ctrl_uncompleted = uncompleted_for(support[bi], kept_classes[bi])
    pen_uncompleted = uncompleted_for(support[pi], kept_classes[pi])
    nat_uncompleted = uncompleted_for(native, nat_class)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "initial_class": init_class, "supply_share": float(supply),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "kept_classes": kept_classes,
        "candidate_index": int(ci), "control_index": int(bi),
        "penalty_index": int(pi), "native_index": (int(ni) if ni is not None else None),
        "eval_spreads": [float(spreads[i]) for i in range(len(support))],
        "eval_mps": [float(mps[i]) for i in range(len(support))],
        "best_eval_spread": float(best),
        "regret_candidate": float(best - spreads[ci]),
        "regret_control": float(best - spreads[bi]),
        "regret_penalty": float(best - spreads[pi]),
        "regret_native": float(best - nat_spread),
        "eval_spread_candidate": float(spreads[ci]),
        "eval_spread_control": float(spreads[bi]),
        "eval_spread_penalty": float(spreads[pi]),
        "eval_spread_native": float(nat_spread),
        "eval_mp_candidate": float(mps[ci]),
        "eval_mp_control": float(mps[bi]),
        "eval_mp_penalty": float(mps[pi]),
        "eval_mp_native": float(nat_mp),
        "spread_candidate_minus_native": float(spreads[ci] - nat_spread),
        "spread_candidate_minus_control": float(spreads[ci] - spreads[bi]),
        "uncompleted_candidate": float(cand_uncompleted),
        "uncompleted_control": float(ctrl_uncompleted),
        "uncompleted_penalty": float(pen_uncompleted),
        "uncompleted_native": float(nat_uncompleted),
        "sel_uncompleted_candidate": float(sel_uncompleted[ci]),
        "sel_uncompleted_control": float(sel_uncompleted[bi]),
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
            "schema": "mitsake-recovery115-results/v1", "experiment": "RECOVERY-115",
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
            "schema": "mitsake-recovery115-results/v1", "experiment": "RECOVERY-115",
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
        raise RuntimeError("invalid RECOVERY115 root in tasks")

    # Covariate-only supply strata: class-specific median supply share.
    medians = {}
    for cls in ("V", "SB"):
        vals = [float(r["supply_share"]) for r in rows if r["initial_class"] == cls]
        medians[cls] = float(np.median(vals)) if vals else 0.0
    for r in rows:
        med = medians.get(r["initial_class"], 0.0)
        r["supply_stratum"] = "low" if float(r["supply_share"]) < med else "high"
        r["supply_median_class"] = float(med)

    def stratum_rows(name):
        return [r for r in rows if r["supply_stratum"] == name]

    def regret_mean(sub, key):
        return float(statistics.fmean(float(r[key]) for r in sub)) if sub else 0.0

    low_rows = stratum_rows("low")
    high_rows = stratum_rows("high")
    low_cand = regret_mean(low_rows, "regret_candidate")
    low_ctrl = regret_mean(low_rows, "regret_control")
    high_cand = regret_mean(high_rows, "regret_candidate")
    high_ctrl = regret_mean(high_rows, "regret_control")
    low_reduction = float((low_ctrl - low_cand) / low_ctrl) if low_ctrl > 0 else 0.0
    overall_cand_reg = regret_mean(rows, "regret_candidate")
    overall_ctrl_reg = regret_mean(rows, "regret_control")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    cand_spread = float(statistics.fmean(r["eval_spread_candidate"] for r in rows))
    ctrl_spread = float(statistics.fmean(r["eval_spread_control"] for r in rows))
    pen_spread = float(statistics.fmean(r["eval_spread_penalty"] for r in rows))
    nat_spread = float(statistics.fmean(r["eval_spread_native"] for r in rows))
    gates = {
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "low_supply_regret_reduction_ge_5pct": bool(low_reduction >= 0.05),
        "high_supply_no_reversal": bool(high_cand <= high_ctrl),
        "overall_regret_lower_than_control": bool(overall_cand_reg < overall_ctrl_reg),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    class_stats = {}
    for cls in ("V", "SB"):
        sub = [r for r in rows if r["initial_class"] == cls]
        class_stats[cls] = {
            "roots": len(sub),
            "median_supply": medians[cls],
            "low_roots": int(sum(1 for r in sub if r["supply_stratum"] == "low")),
            "high_roots": int(sum(1 for r in sub if r["supply_stratum"] == "high")),
            "candidate_regret": regret_mean(sub, "regret_candidate"),
            "control_regret": regret_mean(sub, "regret_control"),
            "penalty_regret": regret_mean(sub, "regret_penalty"),
            "native_regret": regret_mean(sub, "regret_native"),
        }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_regret": regret_mean(sub, "regret_candidate"),
            "control_regret": regret_mean(sub, "regret_control"),
            "candidate_spread": float(statistics.fmean(r["eval_spread_candidate"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["eval_spread_control"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["eval_spread_native"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-recovery115-results/v1", "experiment": "RECOVERY-115",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "low_supply_roots": len(low_rows), "high_supply_roots": len(high_rows),
        "low_regret_candidate": low_cand, "low_regret_control": low_ctrl,
        "low_regret_penalty": regret_mean(low_rows, "regret_penalty"),
        "low_regret_native": regret_mean(low_rows, "regret_native"),
        "low_regret_reduction": low_reduction,
        "high_regret_candidate": high_cand, "high_regret_control": high_ctrl,
        "high_regret_penalty": regret_mean(high_rows, "regret_penalty"),
        "high_regret_native": regret_mean(high_rows, "regret_native"),
        "overall_regret_candidate": overall_cand_reg,
        "overall_regret_control": overall_ctrl_reg,
        "overall_regret_penalty": regret_mean(rows, "regret_penalty"),
        "overall_regret_native": regret_mean(rows, "regret_native"),
        "overall_regret_delta": float(overall_cand_reg - overall_ctrl_reg),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_penalty": pen_spread, "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": float(statistics.fmean(r["eval_mp_candidate"] for r in rows)),
        "eval_mp_control": float(statistics.fmean(r["eval_mp_control"] for r in rows)),
        "eval_mp_penalty": float(statistics.fmean(r["eval_mp_penalty"] for r in rows)),
        "eval_mp_native": float(statistics.fmean(r["eval_mp_native"] for r in rows)),
        "uncompleted_candidate": float(statistics.fmean(r["uncompleted_candidate"] for r in rows)),
        "uncompleted_control": float(statistics.fmean(r["uncompleted_control"] for r in rows)),
        "uncompleted_penalty": float(statistics.fmean(r["uncompleted_penalty"] for r in rows)),
        "uncompleted_native": float(statistics.fmean(r["uncompleted_native"] for r in rows)),
        "class_stats": class_stats,
        "leave_bands": bands,
        "supply_medians": medians,
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_penalty": int(sum(r["candidate_index"] != r["penalty_index"] for r in rows)),
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in rows)),
        "select_ms_max": float(max(r["select_ms"] for r in rows)),
        "rows": rows, "transfer_rows": transfer["rows"],
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("rows", "transfer_rows")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
