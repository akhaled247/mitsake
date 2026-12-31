"""TEMPO-128 depleted-pool marginal draw pricing local screen."""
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
from scrabble_engine.evaluate import TILE_LEAVE, equity, leave_value, remaining_letters  # noqa: E402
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
RESULT_PATH = DISCOVERY / "TEMPO128_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1378409001
ROOT_MAX = 1378410200
ROOTS = 60
TRANSFER_START = 1378415001
TRANSFER_GAMES = 40
SEL_START = 1378416001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1378417001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1378420001
EVAL_WORLDS = 16
AGENT_START = 1378430001
BOOT_SEED = 1378440001
MIN_HISTORY = 2
DEPLETED_SHARE = 0.10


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


def _dup_low_share(view):
    total = int(sum(int(c) for c in view.unseen.values()))
    if total <= 0:
        return 0.0
    dup_low = 0
    for tok, cnt in view.unseen.items():
        tok = str(tok).upper()
        if int(cnt) >= 2 and tok != "?" and float(TILE_LEAVE.get(tok, 0.0)) <= 0.0:
            dup_low += int(cnt)
    return float(dup_low / total)


def _draw_ordered(game, move):
    if move.kind != "play":
        return []
    d = int(min(len(move.placements), len(game.bag)))
    if d <= 0:
        return []
    return _tokens(list(reversed(game.bag[-d:])))


def _marginal_quality(kept_tokens, drawn_ordered, lexicon_name):
    kept = list(kept_tokens)
    prev = float(leave_value(list(kept), lexicon_name=lexicon_name))
    total = 0.0
    for j, _tok in enumerate(drawn_ordered, start=1):
        cur = float(leave_value(kept + list(drawn_ordered[:j]), lexicon_name=lexicon_name))
        if 3 <= j <= 6:
            total += float(cur - prev)
        prev = cur
    return float(total)


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        snaps = []
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            mv = static_equity_continuation(game)
            if (15 <= bag <= 40 and len(game.history) >= MIN_HISTORY and mv.kind == "play"
                    and len(snaps) < TRANSFER_SNAP_PER_GAME and _dup_low_share(view) >= DEPLETED_SHARE):
                drawn = _draw_ordered(game, mv)
                kept = remaining_letters(view.rack, mv.placements)
                y = _marginal_quality(kept, drawn, view.lexicon.name)
                snaps.append({
                    "game_seed": int(seed), "actor": actor, "view": view,
                    "y": float(y),
                    "static_pred": float(max(0, min(6, len(drawn)) - 2)),
                })
            game.apply(mv)
        snaps.sort(key=lambda r: r["game_seed"])
        for ordinal, sn in enumerate(snaps[:TRANSFER_SNAP_PER_GAME]):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                wview = world.public_view()
                wmv = static_equity_continuation(world)
                if wmv.kind != "play":
                    preds.append(0.0)
                    continue
                wdrawn = _draw_ordered(world, wmv)
                wkept = remaining_letters(wview.rack, wmv.placements)
                preds.append(_marginal_quality(wkept, wdrawn, wview.lexicon.name))
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]),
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
    rows.sort(key=lambda r: (r["game_seed"], r["actor"]))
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
        if 15 <= bag <= 40 and int(view.opponent_rack_size) > 0 and _dup_low_share(view) >= DEPLETED_SHARE:
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            if len(support) >= 2:
                floor = int(support[0].score)
                eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                if len(eligible) >= 2:
                    draws = [int(len(support[i].placements)) for i in eligible]
                    if max(draws) - min(draws) >= 2:
                        return view, support, eligible, _tokens(view.rack), float(_dup_low_share(view))
        game.apply(static_equity_continuation(game))
    return None


def _eval_move(view, move, actor, eval_seeds):
    spreads, quals = [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        gw = make_public_world(view, ws)
        wdrawn = _draw_ordered(gw, move)
        wkept = remaining_letters(view.rack, move.placements) if move.kind == "play" else _tokens(view.rack)
        quals.append(_marginal_quality(wkept, wdrawn, view.lexicon.name))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "quality": float(statistics.fmean(quals)),
    }


def _root_task(args):
    root_index, seed = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, dup_share = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_q = {}
    cand_vals = {}
    const_vals = {}
    for i in eligible:
        vals = []
        kept = remaining_letters(view.rack, support[i].placements)
        for ws in sel_seeds:
            gw = make_public_world(view, ws)
            drawn = _draw_ordered(gw, support[i])
            vals.append(_marginal_quality(kept, drawn, view.lexicon.name))
        sel_q[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] + sel_q[i]
        const_vals[i] = eqs[i] + float(max(0, min(6, int(len(support[i].placements))) - 2))
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    pi = max(eligible, key=lambda i: (const_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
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
        npack = _eval_move(view, native, actor, eval_seeds)
        nat_spread, nat_mp = npack["spread"], npack["mp"]
    else:
        nat_spread, nat_mp = spreads[ni], mps[ni]
    cache = {}

    def pack_for(idx):
        if int(idx) not in cache:
            cache[int(idx)] = _eval_move(view, support[int(idx)], actor, eval_seeds)
        return cache[int(idx)]

    cand_pack = pack_for(ci)
    const_pack = pack_for(pi)
    ctrl_pack = pack_for(bi)
    return {
        "root_index": int(root_index), "game_seed": int(seed),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "dup_low_share": float(dup_share),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "draw_counts": [int(len(m.placements)) if m.kind == "play" else 0 for m in support],
        "candidate_index": int(ci), "constant_index": int(pi), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "eval_spreads": [float(spreads[i]) for i in range(len(support))],
        "best_eval_spread": float(best),
        "regret_candidate": float(best - spreads[ci]),
        "regret_constant": float(best - spreads[pi]),
        "regret_control": float(best - spreads[bi]),
        "regret_native": float(best - nat_spread),
        "eval_spread_candidate": float(spreads[ci]),
        "eval_spread_constant": float(spreads[pi]),
        "eval_spread_control": float(spreads[bi]),
        "eval_spread_native": float(nat_spread),
        "eval_mp_candidate": float(mps[ci]),
        "eval_mp_constant": float(mps[pi]),
        "eval_mp_control": float(mps[bi]),
        "eval_mp_native": float(nat_mp),
        "sel_q_candidate": float(sel_q[ci]), "sel_q_control": float(sel_q[bi]),
        "cand": cand_pack, "const": const_pack, "ctrl": ctrl_pack,
        "spread_candidate_minus_native": float(spreads[ci] - nat_spread),
        "spread_candidate_minus_control": float(spreads[ci] - spreads[bi]),
        "switched_vs_native": bool(_move_key(support[ci]) != _move_key(native)),
        "switched_vs_control": bool(ci != bi),
        "switched_vs_constant": bool(ci != pi),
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
            "schema": "mitsake-tempo128-results/v1", "experiment": "TEMPO-128",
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
            "schema": "mitsake-tempo128-results/v1", "experiment": "TEMPO-128",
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
        raise RuntimeError("invalid TEMPO128 root in tasks")

    def mean_key(key, sub=None):
        data = rows if sub is None else sub
        return float(statistics.fmean(float(r[key]) for r in data)) if data else 0.0

    depleted = [r for r in rows if int(r["bag_count"]) <= 40]
    bag35 = [r for r in rows if int(r["bag_count"]) <= 35]
    cand_reg = mean_key("regret_candidate", depleted)
    const_reg = mean_key("regret_constant", depleted)
    ctrl_reg = mean_key("regret_control", depleted)
    nat_reg = mean_key("regret_native", depleted)
    reduction_vs_const = float((const_reg - cand_reg) / const_reg) if const_reg > 0 else 0.0
    cand_spread = mean_key("eval_spread_candidate")
    ctrl_spread = mean_key("eval_spread_control")
    nat_spread = mean_key("eval_spread_native")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "depleted_regret_reduction_vs_constant_ge_5pct": bool(reduction_vs_const >= 0.05),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "depleted_regret_lower_than_control": bool(cand_reg < ctrl_reg),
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
            "candidate_regret": mean_key("regret_candidate", sub) if sub else None,
            "control_regret": mean_key("regret_control", sub) if sub else None,
            "candidate_spread": float(statistics.fmean(r["eval_spread_candidate"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["eval_spread_control"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["eval_spread_native"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-tempo128-results/v1", "experiment": "TEMPO-128",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "depleted_roots": len(depleted), "bag35_roots": len(bag35),
        "depleted_regret_candidate": cand_reg,
        "depleted_regret_constant": const_reg,
        "depleted_regret_control": ctrl_reg,
        "depleted_regret_native": nat_reg,
        "depleted_regret_reduction_vs_constant": reduction_vs_const,
        "bag35_regret_candidate": mean_key("regret_candidate", bag35),
        "bag35_regret_control": mean_key("regret_control", bag35),
        "bag35_regret_constant": mean_key("regret_constant", bag35),
        "overall_regret_candidate": mean_key("regret_candidate"),
        "overall_regret_control": mean_key("regret_control"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_constant": mean_key("eval_spread_constant"),
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_key("eval_mp_candidate"),
        "eval_mp_control": mean_key("eval_mp_control"),
        "eval_mp_constant": mean_key("eval_mp_constant"),
        "eval_mp_native": mean_key("eval_mp_native"),
        "quality_candidate_mean": float(statistics.fmean(r["cand"]["quality"] for r in rows)),
        "quality_control_mean": float(statistics.fmean(r["ctrl"]["quality"] for r in rows)),
        "quality_constant_mean": float(statistics.fmean(r["const"]["quality"] for r in rows)),
        "dup_low_share_mean": float(statistics.fmean(r["dup_low_share"] for r in rows)),
        "bag_count_mean": float(statistics.fmean(r["bag_count"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_constant": int(sum(r["switched_vs_constant"] for r in rows)),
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



