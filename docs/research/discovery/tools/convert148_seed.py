"""CONVERT-148 surviving seeded eight-letter completions local screen."""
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
RESULT_PATH = DISCOVERY / "CONVERT148_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1385803101
ROOT_MAX = 1385805600
ROOTS = 60
TRANSFER_START = 1385807001
TRANSFER_GAMES = 120
SEL_START = 1385808001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1385809001
TRANSFER_SNAP_PER_GAME = 2
TRANSFER_WORLDS = 12
EVAL_START = 1385811001
EVAL_WORLDS = 16
AGENT_START = 1385813001
BOOT_SEED = 1385814001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
SEED_WEIGHT = 20.0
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


def _advance_to(game, player):
    guard = 0
    while not game.over and int(game.turn) != int(player) and guard < 10:
        game.apply(static_equity_continuation(game))
        guard += 1


def _support(view):
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return support, []
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    return support, eligible


def _has_multiword(support, eligible):
    return any(len(support[i].words) >= 2 for i in eligible)


def _has_unique_letter(view, support, eligible):
    toks = [t for t in _tokens(view.rack) if t != "?"]
    uniq = {t for t in toks if toks.count(t) == 1}
    return any(str(p.letter).upper() in uniq for i in eligible for p in support[i].placements)


def _uses_seeded(board, move, seeded_cells):
    pls = list(move.placements)
    if not pls:
        return False
    rows = {int(p.row) for p in pls}
    cols = {int(p.col) for p in pls}
    if len(rows) == 1:
        r0 = next(iter(rows))
        lo_p, hi_p = min(int(p.col) for p in pls), max(int(p.col) for p in pls)
        for (sr, sc) in seeded_cells:
            if int(sr) != r0:
                continue
            lo, hi = min(int(sc), lo_p), max(int(sc), hi_p)
            if all(board.get(r0, c) is not None for c in range(lo, hi + 1)):
                return True
    if len(cols) == 1:
        c0 = next(iter(cols))
        lo_p, hi_p = min(int(p.row) for p in pls), max(int(p.row) for p in pls)
        for (sr, sc) in seeded_cells:
            if int(sc) != c0:
                continue
            lo, hi = min(int(sr), lo_p), max(int(sr), hi_p)
            if all(board.get(r, c0) is not None for r in range(lo, hi + 1)):
                return True
    return False


def _completion_flags(board, view, seeded_cells):
    any8 = 0.0
    seeded = 0.0
    for m in native_list_plays(view.board, view.rack, view.lexicon):
        if m.kind != "play":
            continue
        if len(str(getattr(m, "main_word", "") or "")) >= 8:
            any8 = 1.0
            if _uses_seeded(board, m, seeded_cells):
                seeded = 1.0
    return seeded, any8


def _trajectory(view, move, world_seed, actor):
    actor = int(actor)
    seeded_cells = {(int(p.row), int(p.col)) for p in move.placements}
    game = make_public_world(view, world_seed)
    actor_points = float(int(move.score)) if move.kind == "play" else 0.0
    game.apply(move)
    opp_points = 0.0
    seeded = 0.0
    any8 = 0.0
    next_points = 0.0
    if not game.over:
        _advance_to(game, 1 - actor)
    if not game.over:
        rep = static_equity_continuation(game)
        opp_points = float(int(rep.score)) if rep.kind == "play" else 0.0
        game.apply(rep)
    if not game.over:
        _advance_to(game, actor)
    if not game.over:
        v2 = game.public_view()
        seeded, any8 = _completion_flags(game.board, v2, seeded_cells)
        nxt = static_equity_continuation(game)
        next_points = float(int(nxt.score)) if nxt.kind == "play" else 0.0
    return {
        "seeded": float(seeded), "any8": float(any8),
        "net3": float(actor_points + next_points - opp_points),
    }


def _choose(view, support, eligible, eqs, actor, world_seeds):
    seeded_p = {}
    any_p = {}
    cand_vals = {}
    comp_vals = {}
    for i in eligible:
        vals = [_trajectory(view, support[i], ws, actor) for ws in world_seeds]
        seeded_p[i] = float(statistics.fmean(v["seeded"] for v in vals))
        any_p[i] = float(statistics.fmean(v["any8"] for v in vals))
        cand_vals[i] = float(eqs[i] + SEED_WEIGHT * seeded_p[i])
        comp_vals[i] = float(eqs[i] + SEED_WEIGHT * any_p[i])
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    pi = max(eligible, key=lambda i: (comp_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    return ci, pi, bi, seeded_p, any_p


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        snaps = []
        pending = []
        own_turns = {0: 0, 1: 0}
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            # resolve pending snapshots of this actor before the current move
            for sn in pending:
                if int(sn["actor"]) == actor and not sn["resolved"]:
                    seeded, _any8 = _completion_flags(game.board, view, sn["seeded_cells"])
                    sn["y"] = float(seeded)
                    sn["resolved"] = True
            if (len(game.history) >= MIN_HISTORY and bag >= MIN_BAG and len(view.rack) == 7
                    and len(snaps) < TRANSFER_SNAP_PER_GAME):
                support, eligible = _support(view)
                if len(eligible) >= 2 and _has_multiword(support, eligible):
                    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
                    sn = {
                        "game_seed": int(seed), "actor": actor, "own_index": int(own_turns[actor]),
                        "view": view, "support": support, "eligible": eligible, "eqs": eqs,
                        "seeded_cells": set(), "y": 0.0, "resolved": False,
                    }
                    snaps.append(sn)
                    pending.append(sn)
            mv = static_equity_continuation(game)
            for sn in pending:
                if int(sn["actor"]) == actor and not sn["resolved"] and not sn["seeded_cells"]:
                    sn["seeded_cells"] = {(int(p.row), int(p.col)) for p in mv.placements}
            own_turns[actor] += 1
            game.apply(mv)
        valid = []
        for sn in snaps:
            valid.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "own_index": int(sn["own_index"]),
                "view": sn["view"], "support": sn["support"], "eligible": sn["eligible"],
                "eqs": sn["eqs"], "y": float(sn["y"]),
            })
        valid.sort(key=lambda r: r["own_index"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            world_seeds = [base + w for w in range(TRANSFER_WORLDS)]
            ci, _pi, bi, seeded_p, _any_p = _choose(
                sn["view"], sn["support"], sn["eligible"], sn["eqs"], int(sn["actor"]), world_seeds)
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "own_index": int(sn["own_index"]),
                "y": float(sn["y"]),
                "mech_pred": float(seeded_p[ci]),
                "static_pred": float(seeded_p[bi]),
            })
    return rows


def _transfer_stage():
    chunks = [(TRANSFER_START + i, 10) for i in range(0, TRANSFER_GAMES, 10)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_transfer_chunk, c) for c in chunks]):
            rows.extend(fut.result())
    rows.sort(key=lambda r: (r["game_seed"], r["own_index"]))
    if rows:
        mse_mech = float(np.mean([(r["mech_pred"] - r["y"]) ** 2 for r in rows]))
        mse_static = float(np.mean([(r["static_pred"] - r["y"]) ** 2 for r in rows]))
        f_ratio = float(mse_static / mse_mech) if mse_mech > 0 else 0.0
    else:
        mse_mech = mse_static = f_ratio = 0.0
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "mse_mechanistic": mse_mech, "mse_static": mse_static,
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
    if int(view.bag_count) < MIN_BAG or int(view.opponent_rack_size) <= 0:
        return None
    support, eligible = _support(view)
    if len(eligible) < 2 or not _has_multiword(support, eligible) or not _has_unique_letter(view, support, eligible):
        return None
    return view, support, eligible, _tokens(view.rack)


def _eval_move(view, move, actor, eval_seeds):
    spreads, seeds, anys, net3s = [], [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory(view, move, ws, actor)
        seeds.append(traj["seeded"])
        anys.append(traj["any8"])
        net3s.append(traj["net3"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "seeded": float(statistics.fmean(seeds)),
        "any8": float(statistics.fmean(anys)),
        "net3": float(statistics.fmean(net3s)),
        "words": float(len(move.words)) if move.kind == "play" else 0.0,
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
    ci, pi, bi, sel_seeded, _sel_any = _choose(view, support, eligible, eqs, actor, sel_seeds)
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
        "sel_seeded_candidate": float(sel_seeded[ci]),
        "sel_seeded_control": float(sel_seeded[bi]),
        "cand": cand_pack, "comp": comp_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "mp_candidate_minus_native": float(cand_pack["mp"] - nat_pack["mp"]),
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
    if not transfer["gate_transfer_f_gt_1"]:
        result = {
            "schema": "mitsake-convert148-results/v1", "experiment": "CONVERT-148",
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
            "schema": "mitsake-convert148-results/v1", "experiment": "CONVERT-148",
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
        raise RuntimeError("invalid CONVERT148 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_seeded = mean_pack("cand", "seeded")
    ctrl_seeded = mean_pack("ctrl", "seeded")
    seeded_gain = float(cand_seeded / ctrl_seeded - 1.0) if ctrl_seeded > 0 else (1.0 if cand_seeded > 0 else 0.0)
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "seeded_gain_ge_10pct": bool(seeded_gain >= 0.10),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "words_ge_control": bool(mean_pack("cand", "words") >= mean_pack("ctrl", "words")),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_seeded": float(statistics.fmean(r["cand"]["seeded"] for r in sub)) if sub else None,
            "control_seeded": float(statistics.fmean(r["ctrl"]["seeded"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-convert148-results/v1", "experiment": "CONVERT-148",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_seeded": cand_seeded, "control_seeded": ctrl_seeded,
        "native_seeded": mean_pack("nat", "seeded"), "comparator_seeded": mean_pack("comp", "seeded"),
        "seeded_gain": seeded_gain,
        "candidate_any8": mean_pack("cand", "any8"), "control_any8": mean_pack("ctrl", "any8"),
        "candidate_words": mean_pack("cand", "words"), "control_words": mean_pack("ctrl", "words"),
        "native_words": mean_pack("nat", "words"),
        "candidate_net3": mean_pack("cand", "net3"), "control_net3": mean_pack("ctrl", "net3"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_comparator": mean_pack("comp", "spread"), "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_comparator": mean_pack("comp", "mp"), "eval_mp_native": mean_pack("nat", "mp"),
        "sel_seeded_candidate_mean": float(statistics.fmean(r["sel_seeded_candidate"] for r in rows)),
        "sel_seeded_control_mean": float(statistics.fmean(r["sel_seeded_control"] for r in rows)),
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


