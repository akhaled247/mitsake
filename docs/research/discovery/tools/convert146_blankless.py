"""CONVERT-146 natural-only bingo conversion pricing local screen."""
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
RESULT_PATH = DISCOVERY / "CONVERT146_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1382981001
ROOT_MAX = 1382985000
ROOTS = 60
TRANSFER_START = 1382985001
TRANSFER_GAMES = 120
SEL_START = 1382986001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1382987001
TRANSFER_SNAP_PER_GAME = 2
TRANSFER_WORLDS = 12
EVAL_START = 1382990001
EVAL_WORLDS = 16
AGENT_START = 1383000001
BOOT_SEED = 1383010001
CONVERT_WEIGHT = 20.0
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


def _bingo_flags(view):
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    any_bingo = any(m.kind == "play" and len(m.placements) == 7 for m in plays)
    blankless = any(m.kind == "play" and len(m.placements) == 7 and not any(p.is_blank for p in m.placements) for m in plays)
    return bool(any_bingo), bool(blankless)


def _is_blankless_bingo(move):
    return bool(move.kind == "play" and len(move.placements) == 7 and not any(p.is_blank for p in move.placements))


def _is_bingo(move):
    return bool(move.kind == "play" and len(move.placements) == 7)


def _advance_to(game, player):
    guard = 0
    while not game.over and int(game.turn) != int(player) and guard < 10:
        game.apply(static_equity_continuation(game))
        guard += 1


def _follow_convert(game, actor, first_move=None):
    actor = int(actor)
    if first_move is not None and not game.over:
        game.apply(first_move)
    elif first_move is None and not game.over:
        _advance_to(game, actor)
        if not game.over:
            game.apply(static_equity_continuation(game))
    convert = 0.0
    any_bingo = 0.0
    next_no_blank = 0.0
    for turn_idx in range(2):
        if game.over:
            break
        _advance_to(game, actor)
        if game.over:
            break
        view = game.public_view()
        if turn_idx == 0:
            next_no_blank = 0.0 if any(t.is_blank for t in view.rack) else 1.0
        mv = static_equity_continuation(game)
        if _is_blankless_bingo(mv):
            convert = 1.0
        if _is_bingo(mv):
            any_bingo = 1.0
        game.apply(mv)
    return {"convert": float(convert), "any_bingo": float(any_bingo),
            "next_no_blank": float(next_no_blank)}


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    return _follow_convert(game, actor, first_move=move)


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
            if (len(game.history) >= MIN_HISTORY and bag >= MIN_BAG and len(view.rack) == 7
                    and len(snaps) < TRANSFER_SNAP_PER_GAME):
                any_bingo, blankless_now = _bingo_flags(view)
                if any_bingo:
                    snaps.append({
                        "game_seed": int(seed), "actor": actor, "own_index": int(len(seq[actor])),
                        "view": view, "blankless_now": bool(blankless_now),
                    })
            mv = static_equity_continuation(game)
            seq[actor].append(bool(_is_blankless_bingo(mv)))
            game.apply(mv)
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            idx = int(sn["own_index"])
            nxt = seq[actor][idx + 1:idx + 3]
            y = 1.0 if any(nxt) else 0.0
            valid.append({
                "game_seed": int(seed), "actor": actor, "own_index": int(idx),
                "view": sn["view"], "blankless_now": bool(sn["blankless_now"]), "y": float(y),
            })
        valid.sort(key=lambda r: r["own_index"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_convert(world, int(sn["actor"]), first_move=None)["convert"])
            rows.append({
                "game_seed": int(seed), "actor": int(sn["actor"]), "own_index": int(sn["own_index"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(0.30 if sn["blankless_now"] else 0.05),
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
        brier_mech = float(np.mean([(float(r["mech_pred"]) - float(r["y"])) ** 2 for r in rows]))
        brier_static = float(np.mean([(float(r["static_pred"]) - float(r["y"])) ** 2 for r in rows]))
        f_ratio = float(brier_static / brier_mech) if brier_mech > 0 else 0.0
    else:
        brier_mech = brier_static = f_ratio = 0.0
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "brier_mechanistic": brier_mech, "brier_static": brier_static,
        "transfer_f": f_ratio, "gate_transfer_f_gt_1": bool(f_ratio > 1.0),
        "rows": rows,
    }


def _root_from_seed(lex, seed):
    game = Game.new(lex, seed=seed)
    while not game.over:
        view = game.public_view()
        if int(view.bag_count) >= MIN_BAG and len(view.rack) == 7 and int(view.opponent_rack_size) > 0:
            any_bingo, _blankless = _bingo_flags(view)
            if any_bingo:
                support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
                if len(support) >= 2:
                    floor = int(support[0].score)
                    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                    if len(eligible) >= 2:
                        kept_blanks = [int(sum(1 for t in remaining_letters(view.rack, support[i].placements) if t == "?")) for i in eligible]
                        init_blanks = int(sum(1 for t in _tokens(view.rack) if t == "?"))
                        if min(kept_blanks) < init_blanks and max(kept_blanks) == init_blanks:
                            return view, support, eligible, _tokens(view.rack), int(init_blanks)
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
    spreads, converts, anys, n_nonblank, conv_nonblank = [], [], [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        converts.append(traj["convert"])
        anys.append(traj["any_bingo"])
        if traj["next_no_blank"] >= 0.5:
            n_nonblank.append(1.0)
            conv_nonblank.append(float(traj["convert"]))
        else:
            n_nonblank.append(0.0)
            conv_nonblank.append(0.0)
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "convert": float(statistics.fmean(converts)),
        "any_bingo": float(statistics.fmean(anys)),
        "n_nonblank": float(sum(n_nonblank)),
        "conv_nonblank": float(sum(conv_nonblank)),
    }


def _root_task(args):
    root_index, seed = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, init_tokens, init_blanks = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_cond = {}
    sel_any = {}
    cand_vals = {}
    comp_vals = {}
    for i in eligible:
        trajs = [_trajectory_after_move(view, support[i], ws, actor) for ws in sel_seeds]
        nonblank = [t for t in trajs if float(t["next_no_blank"]) >= 0.5]
        cond = float(statistics.fmean(float(t["convert"]) for t in nonblank)) if nonblank else 0.0
        anyp = float(statistics.fmean(float(t["any_bingo"]) for t in trajs))
        sel_cond[i] = cond
        sel_any[i] = anyp
        cand_vals[i] = eqs[i] + CONVERT_WEIGHT * cond
        comp_vals[i] = eqs[i] + CONVERT_WEIGHT * anyp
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
        "root_index": int(root_index), "game_seed": int(seed),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "init_blanks": int(init_blanks),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "candidate_index": int(ci), "comparator_index": int(pi), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_cond_candidate": float(sel_cond[ci]), "sel_cond_control": float(sel_cond[bi]),
        "cand": cand_pack, "comp": comp_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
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
            "schema": "mitsake-convert146-results/v1", "experiment": "CONVERT-146",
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
            "schema": "mitsake-convert146-results/v1", "experiment": "CONVERT-146",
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
        raise RuntimeError("invalid CONVERT146 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    def pooled_cond(label):
        n = float(sum(float(r[label]["n_nonblank"]) for r in rows))
        c = float(sum(float(r[label]["conv_nonblank"]) for r in rows))
        return float(c / n) if n > 0 else 0.0

    cand_cond = pooled_cond("cand")
    ctrl_cond = pooled_cond("ctrl")
    nat_cond = pooled_cond("nat")
    comp_cond = pooled_cond("comp")
    cond_gain = float((cand_cond - ctrl_cond) / ctrl_cond) if ctrl_cond > 0 else 0.0
    cand_conv = mean_pack("cand", "convert")
    ctrl_conv = mean_pack("ctrl", "convert")
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "cond_gain_ge_10pct": bool(cond_gain >= 0.10),
        "convert_not_lower_than_control": bool(cand_conv >= ctrl_conv),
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
            "candidate_convert": float(statistics.fmean(r["cand"]["convert"] for r in sub)) if sub else None,
            "control_convert": float(statistics.fmean(r["ctrl"]["convert"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-convert146-results/v1", "experiment": "CONVERT-146",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_cond_convert": cand_cond, "control_cond_convert": ctrl_cond,
        "native_cond_convert": nat_cond, "comparator_cond_convert": comp_cond,
        "cond_gain": cond_gain,
        "candidate_convert": cand_conv, "control_convert": ctrl_conv,
        "native_convert": mean_pack("nat", "convert"), "comparator_convert": mean_pack("comp", "convert"),
        "candidate_any": mean_pack("cand", "any_bingo"),
        "control_any": mean_pack("ctrl", "any_bingo"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_comparator": mean_pack("comp", "spread"), "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_comparator": mean_pack("comp", "mp"), "eval_mp_native": mean_pack("nat", "mp"),
        "sel_cond_candidate_mean": float(statistics.fmean(r["sel_cond_candidate"] for r in rows)),
        "sel_cond_control_mean": float(statistics.fmean(r["sel_cond_control"] for r in rows)),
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



