"""TEMPO-130 scoreless-settlement counter propagation local screen."""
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
    native_max_play_score,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "TEMPO130_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1309645001
ROOT_MAX = 1309652000
ROOTS = 60
TRANSFER_START = 1309655001
TRANSFER_GAMES = 120
SEL_START = 1309656001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1309657001
TRANSFER_SNAP_PER_GAME = 2
TRANSFER_WORLDS = 12
EVAL_START = 1309660001
EVAL_WORLDS = 16
AGENT_START = 1309670001
BOOT_SEED = 1309680001
PENALTY = 20.0
MIN_BAG = 8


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


def _term_within(game, first_move=None, max_plies=4):
    plies = 0
    if first_move is not None and not game.over:
        game.apply(first_move)
        plies = 1
    while plies < int(max_plies) and not game.over:
        game.apply(static_equity_continuation(game))
        plies += 1
    return 1.0 if game.over else 0.0


def _trajectory_after_move(view, move, world_seed):
    game = make_public_world(view, world_seed)
    return _term_within(game, first_move=move, max_plies=4)


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        snaps = []
        ply = 0
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            streak = int(view.consecutive_zeros)
            if streak >= 1 and bag >= MIN_BAG and len(snaps) < TRANSFER_SNAP_PER_GAME:
                mx = int(native_max_play_score(view.board, view.rack, view.lexicon).max_score)
                if mx < 20:
                    snaps.append({
                        "game_seed": int(seed), "ply": int(ply), "actor": actor,
                        "view": view, "streak": int(streak), "snap_max": int(mx),
                    })
            game.apply(static_equity_continuation(game))
            ply += 1
            if ply > 180:
                raise RuntimeError("TEMPO130 transfer plies")
        total_plies = int(ply)
        valid = []
        for sn in snaps:
            y = 1.0 if (total_plies - int(sn["ply"])) <= 4 else 0.0
            valid.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "view": sn["view"], "streak": int(sn["streak"]), "snap_max": int(sn["snap_max"]),
                "y": float(y),
            })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_term_within(world, first_move=None, max_plies=4))
            streak = int(sn["streak"])
            static_pred = float(min(1.0, ((streak + 1) / 6.0) ** 2))
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "streak": int(streak), "snap_max": int(sn["snap_max"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(static_pred),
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
        brier_mech = float(np.mean([(float(r["mech_pred"]) - float(r["y"])) ** 2 for r in rows]))
        brier_static = float(np.mean([(float(r["static_pred"]) - float(r["y"])) ** 2 for r in rows]))
        reduction = float((brier_static - brier_mech) / brier_static) if brier_static > 0 else 0.0
        f_ratio = float(brier_static / brier_mech) if brier_mech > 0 else 0.0
    else:
        brier_mech = brier_static = reduction = f_ratio = 0.0
    fixtures = [r for r in rows if int(r["streak"]) == 5 and int(r["snap_max"]) == 0]
    fixtures_matched = bool(all(float(r["mech_pred"]) == 1.0 for r in fixtures))
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "brier_mechanistic": brier_mech, "brier_static": brier_static,
        "brier_reduction": reduction, "transfer_f": f_ratio,
        "gate_brier_reduction_ge_3pct": bool(reduction >= 0.03),
        "gate_transfer_f_gt_1": bool(f_ratio > 1.0),
        "fixtures": len(fixtures), "fixtures_matched": bool(fixtures_matched),
        "rows": rows,
    }


def _root_from_seed(lex, seed):
    game = Game.new(lex, seed=seed)
    while not game.over:
        view = game.public_view()
        bag = int(view.bag_count)
        streak = int(view.consecutive_zeros)
        if streak >= 2 and bag >= MIN_BAG and int(view.opponent_rack_size) > 0:
            mx = int(native_max_play_score(view.board, view.rack, view.lexicon).max_score)
            if mx < 20:
                support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                if len(support) >= 2:
                    floor = int(support[0].score)
                    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                    if len(eligible) >= 2:
                        return view, support, eligible, _tokens(view.rack), int(streak), int(mx)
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


def _eval_move(view, move, actor, eval_seeds):
    spreads, risks = [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        risks.append(_trajectory_after_move(view, move, ws))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "risk": float(statistics.fmean(risks)),
    }


def _root_task(args):
    root_index, seed = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, streak, root_max = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_risk = {}
    cand_vals = {}
    for i in eligible:
        vals = [_trajectory_after_move(view, support[i], ws) for ws in sel_seeds]
        sel_risk[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] - PENALTY * sel_risk[i]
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
        "streak": int(streak), "root_max_score": int(root_max),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "candidate_index": int(ci), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_risk_candidate": float(sel_risk[ci]), "sel_risk_control": float(sel_risk[bi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "mp_candidate_minus_native": float(cand_pack["mp"] - nat_pack["mp"]),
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
    prediction_ok = bool(transfer["gate_brier_reduction_ge_3pct"] and transfer["gate_transfer_f_gt_1"] and transfer["fixtures_matched"])
    if not prediction_ok:
        result = {
            "schema": "mitsake-tempo130-results/v1", "experiment": "TEMPO-130",
            "status": "failed_prediction", "policy_evaluated": False,
            "policy_reason": "Brier reduction <3%, transfer F <= 1, or deterministic fixture mismatch; policy stage not run",
            "gates": {
                "brier_reduction_ge_3pct": bool(transfer["gate_brier_reduction_ge_3pct"]),
                "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
                "fixtures_matched": bool(transfer["fixtures_matched"]),
            },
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
            "schema": "mitsake-tempo130-results/v1", "experiment": "TEMPO-130",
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
        raise RuntimeError("invalid TEMPO130 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cand_mp = mean_pack("cand", "mp")
    nat_mp = mean_pack("nat", "mp")
    mp_delta = [float(r["mp_candidate_minus_native"]) for r in rows]
    mp_ci = _boot_ci(mp_delta, BOOT_SEED)
    gates = {
        "brier_reduction_ge_3pct": bool(transfer["gate_brier_reduction_ge_3pct"]),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "fixtures_matched": bool(transfer["fixtures_matched"]),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "mp_gt_native": bool(cand_mp > nat_mp),
        "mp_delta_ci_lower_gt_0": bool(mp_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_mp": float(statistics.fmean(r["cand"]["mp"] for r in sub)) if sub else None,
            "native_mp": float(statistics.fmean(r["nat"]["mp"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-tempo130-results/v1", "experiment": "TEMPO-130",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(r["spread_candidate_minus_native"] for r in rows)),
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": cand_mp, "eval_mp_control": mean_pack("ctrl", "mp"), "eval_mp_native": nat_mp,
        "mp_candidate_minus_native": float(statistics.fmean(mp_delta)),
        "mp_candidate_minus_native_ci95": mp_ci,
        "mp_candidate_minus_control": float(cand_mp - mean_pack("ctrl", "mp")),
        "candidate_risk": mean_pack("cand", "risk"),
        "control_risk": mean_pack("ctrl", "risk"),
        "native_risk": mean_pack("nat", "risk"),
        "sel_risk_candidate_mean": float(statistics.fmean(r["sel_risk_candidate"] for r in rows)),
        "sel_risk_control_mean": float(statistics.fmean(r["sel_risk_control"] for r in rows)),
        "bag_count_mean": float(statistics.fmean(r["bag_count"] for r in rows)),
        "streak_mean": float(statistics.fmean(r["streak"] for r in rows)),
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



