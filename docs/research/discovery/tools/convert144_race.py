"""CONVERT-144 first-bingo race pricing local screen."""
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
    native_list_plays,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "CONVERT144_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1318971001
ROOT_MAX = 1318972200
ROOTS = 60
TRANSFER_START = 1318975001
TRANSFER_GAMES = 120
SEL_START = 1318976001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1318977001
TRANSFER_SNAP_PER_GAME = 2
TRANSFER_WORLDS = 12
EVAL_START = 1318980001
EVAL_WORLDS = 16
AGENT_START = 1318990001
BOOT_SEED = 1318992001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
RACE_WEIGHT = 20.0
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


def _bingo_exists(view):
    return any(m.kind == "play" and len(m.placements) == 7 for m in native_list_plays(view.board, view.rack, view.lexicon))


def _is_bingo(move):
    return bool(move.kind == "play" and len(move.placements) == 7)


def _advance_to(game, player):
    guard = 0
    while not game.over and int(game.turn) != int(player) and guard < 10:
        game.apply(static_equity_continuation(game))
        guard += 1


def _follow_race(game, actor, first_move=None):
    actor = int(actor)
    result = {"cls": 2, "access_actor_next": 0.0, "access_rival": 0.0}
    ply = 0

    def do(move):
        nonlocal ply
        player = int(game.turn)
        bingo = _is_bingo(move)
        game.apply(move)
        ply += 1
        return player, bingo

    if first_move is not None and not game.over:
        player, bingo = do(first_move)
        if bingo:
            result["cls"] = 0
            return result
    elif first_move is None and not game.over:
        _advance_to(game, actor)
        if not game.over:
            player, bingo = do(static_equity_continuation(game))
            if bingo:
                result["cls"] = 0
                return result
    # ply1: rival turn (access measured at its start)
    if not game.over:
        _advance_to(game, 1 - actor)
    if not game.over:
        result["access_rival"] = 1.0 if _bingo_exists(game.public_view()) else 0.0
        player, bingo = do(static_equity_continuation(game))
        if bingo:
            result["cls"] = 1
            return result
    # ply2: actor turn
    if not game.over:
        _advance_to(game, actor)
    if not game.over:
        result["access_actor_next"] = 1.0 if _bingo_exists(game.public_view()) else 0.0
        player, bingo = do(static_equity_continuation(game))
        if bingo:
            result["cls"] = 0
            return result
    # ply3: rival turn
    if not game.over:
        _advance_to(game, 1 - actor)
    if not game.over:
        player, bingo = do(static_equity_continuation(game))
        if bingo:
            result["cls"] = 1
            return result
    return result


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    return _follow_race(game, actor, first_move=move)


def _smooth_probs(counts):
    total = float(sum(counts) + 1.5)
    probs = [float((float(c) + 0.5) / total) for c in counts]
    probs = [min(0.99, max(0.01, p)) for p in probs]
    s = float(sum(probs))
    return [float(p / s) for p in probs]


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        records = []
        snaps = []
        bingo_counts = {0: 0, 1: 0}
        turn_counts = {0: 0, 1: 0}
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            if (len(game.history) >= MIN_HISTORY and bag >= MIN_BAG
                    and len(snaps) < TRANSFER_SNAP_PER_GAME):
                snaps.append({
                    "game_seed": int(seed), "ply": int(len(records)), "actor": actor,
                    "view": view,
                    "ha": float((bingo_counts[actor] + 1.0) / (turn_counts[actor] + 20.0)),
                    "hr": float((bingo_counts[1 - actor] + 1.0) / (turn_counts[1 - actor] + 20.0)),
                })
            mv = static_equity_continuation(game)
            bingo = _is_bingo(mv)
            records.append({"player": int(actor), "bingo": bool(bingo)})
            turn_counts[actor] += 1
            if bingo:
                bingo_counts[actor] += 1
            game.apply(mv)
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            cls = 2
            for rec in records[int(sn["ply"]):int(sn["ply"]) + 4]:
                if bool(rec["bingo"]):
                    cls = 0 if int(rec["player"]) == actor else 1
                    break
            valid.append({
                "game_seed": int(seed), "actor": actor, "ply": int(sn["ply"]),
                "view": sn["view"], "ha": float(sn["ha"]), "hr": float(sn["hr"]),
                "cls": int(cls),
            })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            counts = [0, 0, 0]
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                out = _follow_race(world, int(sn["actor"]), first_move=None)
                counts[int(out["cls"])] += 1
            mech = _smooth_probs(counts)
            ha = float(min(0.99, max(0.001, float(sn["ha"]))))
            hr = float(min(0.99, max(0.001, float(sn["hr"]))))
            p_actor = ha + (1.0 - ha) * (1.0 - hr) * ha
            p_rival = (1.0 - ha) * hr + (1.0 - ha) * (1.0 - hr) * (1.0 - ha) * hr
            p_neither = max(0.0, 1.0 - p_actor - p_rival)
            static_probs = [float(min(0.99, max(0.01, p_actor))),
                            float(min(0.99, max(0.01, p_rival))),
                            float(min(0.99, max(0.01, p_neither)))]
            ssum = float(sum(static_probs))
            static_probs = [float(p / ssum) for p in static_probs]
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "ply": int(sn["ply"]),
                "cls": int(sn["cls"]),
                "mech_probs": [float(p) for p in mech],
                "static_probs": [float(p) for p in static_probs],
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
        def logloss(key):
            return float(np.mean([-float(np.log(max(1e-12, float(r[key][int(r["cls"])])))) for r in rows]))
        def brier(key):
            vals = []
            for r in rows:
                y = [1.0 if int(r["cls"]) == c else 0.0 for c in range(3)]
                vals.append(float(sum((float(r[key][c]) - y[c]) ** 2 for c in range(3))))
            return float(np.mean(vals))
        ll_mech, ll_static = logloss("mech_probs"), logloss("static_probs")
        br_mech, br_static = brier("mech_probs"), brier("static_probs")
        reduction = float((ll_static - ll_mech) / ll_static) if ll_static > 0 else 0.0
        f_ratio = float(br_static / br_mech) if br_mech > 0 else 0.0
    else:
        ll_mech = ll_static = br_mech = br_static = reduction = f_ratio = 0.0
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "logloss_mechanistic": ll_mech, "logloss_static": ll_static,
        "brier_mechanistic": br_mech, "brier_static": br_static,
        "logloss_reduction": reduction, "transfer_f": f_ratio,
        "gate_logloss_reduction_ge_3pct": bool(reduction >= 0.03),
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
    if not _bingo_exists(view):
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
    spreads, differentials = [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        differentials.append(1.0 if int(traj["cls"]) == 0 else (-1.0 if int(traj["cls"]) == 1 else 0.0))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "diff": float(statistics.fmean(differentials)),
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
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_pa = {}
    sel_pr = {}
    sel_access_diff = {}
    cand_vals = {}
    comp_vals = {}
    for i in eligible:
        trajs = [_trajectory_after_move(view, support[i], ws, actor) for ws in sel_seeds]
        pa = float(statistics.fmean(1.0 if int(t["cls"]) == 0 else 0.0 for t in trajs))
        pr = float(statistics.fmean(1.0 if int(t["cls"]) == 1 else 0.0 for t in trajs))
        adiff = float(statistics.fmean(float(t["access_actor_next"]) - float(t["access_rival"]) for t in trajs))
        sel_pa[i] = pa
        sel_pr[i] = pr
        sel_access_diff[i] = adiff
        cand_vals[i] = eqs[i] + RACE_WEIGHT * (pa - pr)
        comp_vals[i] = eqs[i] + RACE_WEIGHT * adiff
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    pi = max(eligible, key=lambda i: (comp_vals[i], -i))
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
    comp_pack = pack_for(support[pi])
    ctrl_pack = pack_for(support[bi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "candidate_index": int(ci), "comparator_index": int(pi), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_pa_candidate": float(sel_pa[ci]), "sel_pr_candidate": float(sel_pr[ci]),
        "sel_pa_control": float(sel_pa[bi]), "sel_pr_control": float(sel_pr[bi]),
        "cand": cand_pack, "comp": comp_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "mp_candidate_minus_native": float(cand_pack["mp"] - nat_pack["mp"]),
        "diff_delta_candidate_minus_control": float(cand_pack["diff"] - ctrl_pack["diff"]),
        "switched_vs_native": bool(_move_key(support[ci]) != _move_key(native)),
        "switched_vs_control": bool(ci != bi),
        "switched_vs_comparator": bool(ci != pi),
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
    if not (transfer["gate_logloss_reduction_ge_3pct"] and transfer["gate_transfer_f_gt_1"]):
        result = {
            "schema": "mitsake-convert144-results/v1", "experiment": "CONVERT-144",
            "status": "failed_prediction", "policy_evaluated": False,
            "policy_reason": "three-class log-loss reduction <3% or transfer F <= 1; policy stage not run",
            "gates": {
                "logloss_reduction_ge_3pct": bool(transfer["gate_logloss_reduction_ge_3pct"]),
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
            "schema": "mitsake-convert144-results/v1", "experiment": "CONVERT-144",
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
        raise RuntimeError("invalid CONVERT144 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cand_mp = mean_pack("cand", "mp")
    nat_mp = mean_pack("nat", "mp")
    mp_delta = [float(r["mp_candidate_minus_native"]) for r in rows]
    mp_ci = _boot_ci(mp_delta, BOOT_SEED)
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "logloss_reduction_ge_3pct": bool(transfer["gate_logloss_reduction_ge_3pct"]),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "mp_gt_native": bool(cand_mp > nat_mp),
        "mp_delta_ci_lower_gt_0": bool(mp_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_diff": float(statistics.fmean(r["cand"]["diff"] for r in sub)) if sub else None,
            "control_diff": float(statistics.fmean(r["ctrl"]["diff"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-convert144-results/v1", "experiment": "CONVERT-144",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_diff": mean_pack("cand", "diff"),
        "control_diff": mean_pack("ctrl", "diff"),
        "native_diff": mean_pack("nat", "diff"),
        "comparator_diff": mean_pack("comp", "diff"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_comparator": mean_pack("comp", "spread"), "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": cand_mp, "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_comparator": mean_pack("comp", "mp"), "eval_mp_native": nat_mp,
        "mp_candidate_minus_native": float(statistics.fmean(mp_delta)),
        "mp_candidate_minus_native_ci95": mp_ci,
        "sel_pa_candidate_mean": float(statistics.fmean(r["sel_pa_candidate"] for r in rows)),
        "sel_pr_candidate_mean": float(statistics.fmean(r["sel_pr_candidate"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_comparator": int(sum(r["switched_vs_comparator"] for r in rows)),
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



