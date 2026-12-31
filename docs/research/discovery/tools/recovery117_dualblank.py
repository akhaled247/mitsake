"""RECOVERY-117 second-blank congestion pricing local screen."""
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
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_list_plays,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "RECOVERY117_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1387617001
ROOT_MAX = 1387647000
ROOTS = 60
SEL_START = 1387648001
SEL_WORLDS = 12
TRANSFER_START = 1387648801
TRANSFER_GAMES = 40
EVAL_START = 1387650001
EVAL_WORLDS = 16
TRANSFER_WORLD_START = 1387652001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
AGENT_START = 1387660001
BOOT_SEED = 1387662001
UNUSED_VALUE = 10.0
EXCHANGE_PENALTY = 20.0
CONGESTION = 3.0
MIN_HISTORY = 2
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


def _blank_count_tokens(tokens):
    return int(sum(1 for t in tokens if t == "?"))


def _move_blank_count(move):
    if move.kind == "play":
        return int(sum(1 for p in move.placements if p.is_blank))
    if move.kind == "exchange":
        return int(sum(1 for t in move.exchange if str(t).upper() == "?"))
    return 0


def _best_preserving_score(view):
    plays = native_list_plays(view.board, view.rack, view.lexicon)
    best = 0
    for m in plays:
        if not any(p.is_blank for p in m.placements):
            if int(m.score) > best:
                best = int(m.score)
    return int(best)


def _turn_surplus(view, move, best_preserving=None):
    blanks_used = _move_blank_count(move)
    if blanks_used == 0:
        return 0.0
    if move.kind == "exchange":
        return -EXCHANGE_PENALTY * float(blanks_used)
    if move.kind == "play":
        if best_preserving is None:
            best_preserving = _best_preserving_score(view)
        return float(int(move.score) - int(best_preserving))
    return 0.0


def _follow_after_root(game, actor, root_surplus, turns=3):
    surplus = float(root_surplus)
    blank_free = 0.0
    blocked = 0.0
    actor_next_score = 0.0
    opp_score = 0.0
    recorded = 0
    guard = 0
    while recorded < turns and not game.over and guard < 40:
        if int(game.turn) != actor:
            mv = static_equity_continuation(game)
            opp_score += float(int(mv.score)) if mv.kind == "play" else 0.0
            game.apply(mv)
        else:
            toks = _tokens(game.racks[actor])
            nblank = _blank_count_tokens(toks)
            if nblank == 0:
                blank_free += 1.0
            view = game.public_view()
            mv = static_equity_continuation(game)
            if nblank >= 2 and _move_blank_count(mv) == 0:
                blocked += 1.0
            surplus += _turn_surplus(view, mv)
            actor_next_score += float(int(mv.score)) if mv.kind == "play" else 0.0
            game.apply(mv)
            recorded += 1
        guard += 1
    end_blanks = _blank_count_tokens(_tokens(game.racks[actor])) if game.racks[actor] else 0
    return {
        "surplus": float(surplus + UNUSED_VALUE * float(end_blanks)),
        "blank_free": float(blank_free),
        "blocked": float(blocked),
        "actor_next_score": float(actor_next_score),
        "opp_score": float(opp_score),
    }


def _trajectory_after_move(view, move, world_seed, actor, root_surplus):
    game = make_public_world(view, world_seed)
    root_score = float(int(move.score)) if move.kind == "play" else 0.0
    game.apply(move)
    out = _follow_after_root(game, actor, root_surplus, turns=3)
    out["three_net"] = float(root_score + out["actor_next_score"] - out["opp_score"])
    out["root_score"] = float(root_score)
    return out


def _horizon_from_state(game, actor, turns=4):
    surplus = 0.0
    recorded = 0
    guard = 0
    while recorded < turns and not game.over and guard < 60:
        if int(game.turn) != actor:
            game.apply(static_equity_continuation(game))
        else:
            view = game.public_view()
            mv = static_equity_continuation(game)
            surplus += _turn_surplus(view, mv)
            game.apply(mv)
            recorded += 1
        guard += 1
    end_blanks = _blank_count_tokens(_tokens(game.racks[actor])) if game.racks[actor] else 0
    return float(surplus + UNUSED_VALUE * float(end_blanks))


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
            blanks = _blank_count_tokens(_tokens(view.rack))
            if blanks >= 1 and len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                snaps[actor].append({
                    "own_index": len(seq[actor]), "ply": int(ply),
                    "view": view, "actor": actor, "blanks": int(blanks),
                })
            mv = static_equity_continuation(game)
            surplus = _turn_surplus(view, mv)
            seq[actor].append({"surplus": float(surplus), "blanks": int(blanks)})
            game.apply(mv)
            ply += 1
            if ply > 180:
                raise RuntimeError("RECOVERY117 transfer plies")
        valid = []
        for actor in (0, 1):
            values = seq[actor]
            for sn in snaps[actor]:
                idx = int(sn["own_index"])
                if idx + 4 < len(values):
                    y = float(sum(float(v["surplus"]) for v in values[idx:idx + 4])
                              + UNUSED_VALUE * float(values[idx + 4]["blanks"]))
                    valid.append({
                        "ply": int(sn["ply"]), "actor": int(actor),
                        "view": sn["view"], "blanks": int(sn["blanks"]), "y": y,
                    })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_horizon_from_state(world, int(sn["actor"]), turns=4))
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(UNUSED_VALUE * int(sn["blanks"])),
                "blanks": int(sn["blanks"]),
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
        if int(view.bag_count) >= 20 and int(view.opponent_rack_size) > 0 and _blank_count_tokens(_tokens(view.rack)) == 2:
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            if len(support) >= 2:
                floor = int(support[0].score)
                eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                if len(eligible) >= 2:
                    blank_counts = [_move_blank_count(support[i]) for i in eligible]
                    if 0 in blank_counts and any(c >= 1 for c in blank_counts):
                        kept_blanks = [_blank_count_tokens(remaining_letters(view.rack, m.placements)) for m in support]
                        return view, support, eligible, kept_blanks, _tokens(view.rack), int(view.player)
        game.apply(static_equity_continuation(game))
    return None


def _scan_chunk(task):
    start, count = task
    lex = _lexicon()
    out = []
    for seed in range(start, start + count):
        made = _root_from_seed(lex, seed)
        if made is not None:
            out.append((int(seed), int(made[5])))
    return out


def _eval_move(view, move, actor, eval_seeds, root_surplus):
    spreads, surpluses, nets, blockeds, blank_frees = [], [], [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor, root_surplus)
        surpluses.append(traj["surplus"])
        nets.append(traj["three_net"])
        blockeds.append(traj["blocked"])
        blank_frees.append(traj["blank_free"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "surplus": float(statistics.fmean(surpluses)),
        "three_net": float(statistics.fmean(nets)),
        "blocked": float(statistics.fmean(blockeds)),
        "blank_free": float(statistics.fmean(blank_frees)),
    }


def _root_task(args):
    root_index, seed, holder = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, kept_blanks, init_tokens, holder2 = made
    t0 = time.perf_counter()
    actor = int(view.player)
    root_best_preserving = _best_preserving_score(view)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    root_surplus = {i: _turn_surplus(view, support[i], root_best_preserving) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_surplus = {}
    sel_blocked = {}
    cand_vals = {}
    add_vals = {}
    for i in eligible:
        trajs = [_trajectory_after_move(view, support[i], ws, actor, root_surplus[i]) for ws in sel_seeds]
        sel_surplus[i] = float(statistics.fmean(t["surplus"] for t in trajs))
        sel_blocked[i] = float(statistics.fmean(t["blocked"] for t in trajs))
        base = eqs[i] - UNUSED_VALUE * float(kept_blanks[i]) + sel_surplus[i]
        add_vals[i] = base
        cand_vals[i] = base - CONGESTION * sel_blocked[i]
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    pi = max(eligible, key=lambda i: (add_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    native_root_surplus = _turn_surplus(view, native, root_best_preserving)
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    cache = {}

    def pack_for(move, surplus):
        key = _move_key(move)
        if key not in cache:
            cache[key] = _eval_move(view, move, actor, eval_seeds, surplus)
        return cache[key]

    cand_pack = pack_for(support[ci], root_surplus[ci])
    add_pack = pack_for(support[pi], root_surplus[pi])
    ctrl_pack = pack_for(support[bi], root_surplus[bi])
    nat_pack = pack_for(native, native_root_surplus)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "holder": int(holder2),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "initial_blanks": int(_blank_count_tokens(init_tokens)),
        "root_best_preserving": int(root_best_preserving),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "kept_blanks": [int(x) for x in kept_blanks],
        "support_blank_counts": [int(_move_blank_count(m)) for m in support],
        "candidate_index": int(ci), "additive_index": int(pi), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_surplus_candidate": float(sel_surplus[ci]),
        "sel_blocked_candidate": float(sel_blocked[ci]),
        "sel_surplus_control": float(sel_surplus[bi]),
        "sel_blocked_control": float(sel_blocked[bi]),
        "cand": cand_pack, "add": add_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "net_delta_candidate_minus_control": float(cand_pack["three_net"] - ctrl_pack["three_net"]),
        "net_delta_candidate_minus_additive": float(cand_pack["three_net"] - add_pack["three_net"]),
        "switched_vs_native": bool(_move_key(support[ci]) != _move_key(native)),
        "switched_vs_control": bool(ci != bi),
        "switched_vs_additive": bool(ci != pi),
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
            "schema": "mitsake-recovery117-results/v1", "experiment": "RECOVERY-117",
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
        found.sort(key=lambda x: x[0])
        for found_seed, found_holder in found:
            if len(roots) < ROOTS:
                roots.append((len(roots), int(found_seed), int(found_holder)))
        scan_seed = batch_end + 1
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-recovery117-results/v1", "experiment": "RECOVERY-117",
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
        raise RuntimeError("invalid RECOVERY117 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_net = mean_pack("cand", "three_net")
    ctrl_net = mean_pack("ctrl", "three_net")
    add_net = mean_pack("add", "three_net")
    nat_net = mean_pack("nat", "three_net")
    net_gain = float(cand_net - ctrl_net)
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cc = [float(r["spread_candidate_minus_control"]) for r in rows]
    gates = {
        "three_net_gain_ge_2": bool(net_gain >= 2.0),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "spread_nonnegative_vs_control": bool(cand_spread >= ctrl_spread),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_net": float(statistics.fmean(r["cand"]["three_net"] for r in sub)) if sub else None,
            "control_net": float(statistics.fmean(r["ctrl"]["three_net"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-recovery117-results/v1", "experiment": "RECOVERY-117",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_three_net": cand_net, "control_three_net": ctrl_net,
        "additive_three_net": add_net, "native_three_net": nat_net,
        "three_net_gain": net_gain,
        "three_net_gain_vs_additive": float(cand_net - add_net),
        "candidate_surplus": mean_pack("cand", "surplus"),
        "control_surplus": mean_pack("ctrl", "surplus"),
        "additive_surplus": mean_pack("add", "surplus"),
        "native_surplus": mean_pack("nat", "surplus"),
        "candidate_blocked": mean_pack("cand", "blocked"),
        "control_blocked": mean_pack("ctrl", "blocked"),
        "additive_blocked": mean_pack("add", "blocked"),
        "native_blocked": mean_pack("nat", "blocked"),
        "candidate_blank_free": mean_pack("cand", "blank_free"),
        "control_blank_free": mean_pack("ctrl", "blank_free"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_additive": mean_pack("add", "spread"),
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": _boot_ci(cn, BOOT_SEED),
        "spread_candidate_minus_control": float(statistics.fmean(cc)),
        "spread_candidate_minus_control_ci95": _boot_ci(cc, BOOT_SEED),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_additive": mean_pack("add", "mp"),
        "eval_mp_native": mean_pack("nat", "mp"),
        "holder0_roots": int(sum(1 for r in rows if r["holder"] == 0)),
        "holder1_roots": int(sum(1 for r in rows if r["holder"] == 1)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_additive": int(sum(r["switched_vs_additive"] for r in rows)),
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
