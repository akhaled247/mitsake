"""RECOVERY-120 stem pivot lower-quartile pricing local screen."""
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
    native_max_play_score,
    native_rank_search_candidates,
)
from scrabble_engine.refill_expectation import exact_refill_expectation  # noqa: E402
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)
from scrabble_engine.tiles import Tile  # noqa: E402

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "RECOVERY120_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1318743001
ROOT_MAX = 1318744200
ROOTS = 60
SEL_START = 1318750001
SEL_WORLDS = 12
TRANSFER_START = 1318755001
TRANSFER_GAMES = 40
TRANSFER_WORLD_START = 1318756001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1318760001
EVAL_WORLDS = 16
AGENT_START = 1318770001
BOOT_SEED = 1318780001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MIN_HISTORY = 2
MIN_BAG = 8
COMPLETION_THRESHOLD = 25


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


def _token_tile(token):
    token = str(token).upper()
    if token == "?":
        return Tile("?", True)
    return Tile(token, False)


def _completion_prob(view, kept_tokens):
    pool = {str(tok): int(c) for tok, c in view.unseen.items() if int(c) > 0}

    def is_productive(rack_tuple):
        tiles = [_token_tile(t) for t in rack_tuple]
        best = int(native_max_play_score(view.board, tiles, view.lexicon).max_score)
        return 1.0 if best >= COMPLETION_THRESHOLD else 0.0

    kept = list(kept_tokens)
    if len(kept) >= 7:
        # Full rack: swap-one-draw probe averaged over positions.
        total = float(sum(pool.values()))
        if total <= 0:
            return float(is_productive(tuple(sorted(kept[:7]))))
        acc = 0.0
        base = kept[:7]
        for letter, count in pool.items():
            w = float(count) / total
            for pos in range(7):
                trial = list(base)
                trial[pos] = letter
                acc += w * (1.0 / 7.0) * is_productive(tuple(sorted(trial)))
        return float(acc)

    def rack_value(rack_tuple):
        return is_productive(rack_tuple)

    res = exact_refill_expectation(tuple(sorted(kept)), pool, 1, rack_value, max_outcomes=512)
    return float(res.value) if res.value is not None else 0.0


def _follow_next2(game, actor):
    total = 0.0
    recorded = 0
    guard = 0
    while recorded < 2 and not game.over and guard < 40:
        if int(game.turn) != actor:
            game.apply(static_equity_continuation(game))
        else:
            mv = static_equity_continuation(game)
            total += float(int(mv.score)) if mv.kind == "play" else 0.0
            game.apply(mv)
            recorded += 1
        guard += 1
    return float(total)


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    game.apply(move)
    return _follow_next2(game, actor)


def _next2_after_current(game, actor):
    total = 0.0
    recorded = 0
    guard = 0
    while recorded < 3 and not game.over and guard < 60:
        if int(game.turn) != actor:
            game.apply(static_equity_continuation(game))
        else:
            mv = static_equity_continuation(game)
            if recorded >= 1:
                total += float(int(mv.score)) if mv.kind == "play" else 0.0
            game.apply(mv)
            recorded += 1
        guard += 1
    return float(total)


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
            if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG and len(snaps[actor]) < TRANSFER_SNAP_PER_GAME:
                snaps[actor].append({
                    "own_index": len(seq[actor]), "ply": int(ply),
                    "view": view, "actor": actor, "tokens": _tokens(view.rack),
                })
            mv = static_equity_continuation(game)
            seq[actor].append(float(int(mv.score)) if mv.kind == "play" else 0.0)
            game.apply(mv)
            ply += 1
            if ply > 180:
                raise RuntimeError("RECOVERY120 transfer plies")
        valid = []
        for actor in (0, 1):
            values = seq[actor]
            for sn in snaps[actor]:
                idx = int(sn["own_index"])
                if idx + 2 < len(values):
                    valid.append({
                        "ply": int(sn["ply"]), "actor": int(actor),
                        "view": sn["view"], "tokens": sn["tokens"],
                        "y": float(values[idx + 1] + values[idx + 2]),
                    })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_next2_after_current(world, int(sn["actor"])))
            p_complete = _completion_prob(sn["view"], sn["tokens"])
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(80.0 * float(p_complete)),
                "p_complete": float(p_complete),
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
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    kept_tokens = [tuple(sorted(remaining_letters(view.rack, m.placements))) for m in support]
    groups = {}
    for i in eligible:
        groups.setdefault(len(kept_tokens[i]), []).append(i)
    prob_cache = {}

    def prob_of(kt):
        if kt not in prob_cache:
            prob_cache[kt] = _completion_prob(view, list(kt))
        return prob_cache[kt]

    trigger = False
    best_span = 0.0
    best_max = 0.0
    for size, idxs in groups.items():
        distinct = sorted({kept_tokens[i] for i in idxs})
        if len(distinct) < 2:
            continue
        probs = [prob_of(kt) for kt in distinct]
        span = float(max(probs) - min(probs))
        mx = float(max(probs))
        if span > best_span:
            best_span = span
        if mx > best_max:
            best_max = mx
        if span >= 0.10 and mx >= 0.20:
            trigger = True
    if not trigger:
        return None
    return view, support, eligible, kept_tokens, _tokens(view.rack), prob_cache, float(best_span), float(best_max)


def _eval_move(view, move, actor, eval_seeds):
    spreads, next2s = [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        next2s.append(_trajectory_after_move(view, move, ws, actor))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "next2": float(statistics.fmean(next2s)),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, kept_tokens, init_tokens, prob_cache, best_span, best_max = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_q1 = {}
    sel_mean = {}
    cand_vals = {}
    for i in eligible:
        vals = [_trajectory_after_move(view, support[i], ws, actor) for ws in sel_seeds]
        sel_q1[i] = float(np.percentile(np.asarray(vals, dtype=np.float64), 25))
        sel_mean[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] + sel_q1[i]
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

    def prob_of_idx(i):
        kt = kept_tokens[i]
        if kt not in prob_cache:
            prob_cache[kt] = _completion_prob(view, list(kt))
        return float(prob_cache[kt])

    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "trigger_span": float(best_span), "trigger_max_prob": float(best_max),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "kept_sizes": [int(len(kt)) for kt in kept_tokens],
        "prob_candidate": float(prob_of_idx(ci)),
        "prob_control": float(prob_of_idx(bi)),
        "candidate_index": int(ci), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_q1_candidate": float(sel_q1[ci]), "sel_q1_control": float(sel_q1[bi]),
        "sel_mean_candidate": float(sel_mean[ci]), "sel_mean_control": float(sel_mean[bi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "next2_delta_candidate_minus_control": float(cand_pack["next2"] - ctrl_pack["next2"]),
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
            "schema": "mitsake-recovery120-results/v1", "experiment": "RECOVERY-120",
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
            "schema": "mitsake-recovery120-results/v1", "experiment": "RECOVERY-120",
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
        raise RuntimeError("invalid RECOVERY120 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_q1 = float(np.percentile(np.asarray([r["cand"]["next2"] for r in rows], dtype=np.float64), 25))
    ctrl_q1 = float(np.percentile(np.asarray([r["ctrl"]["next2"] for r in rows], dtype=np.float64), 25))
    nat_q1 = float(np.percentile(np.asarray([r["nat"]["next2"] for r in rows], dtype=np.float64), 25))
    q1_gain = float(cand_q1 - ctrl_q1)
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "lower_quartile_gain_ge_2": bool(q1_gain >= 2.0),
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
            "candidate_next2": float(statistics.fmean(r["cand"]["next2"] for r in sub)) if sub else None,
            "control_next2": float(statistics.fmean(r["ctrl"]["next2"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-recovery120-results/v1", "experiment": "RECOVERY-120",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_q1_next2": cand_q1, "control_q1_next2": ctrl_q1,
        "native_q1_next2": nat_q1, "q1_gain": q1_gain,
        "candidate_next2_mean": mean_pack("cand", "next2"),
        "control_next2_mean": mean_pack("ctrl", "next2"),
        "native_next2_mean": mean_pack("nat", "next2"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_native": mean_pack("nat", "mp"),
        "sel_q1_candidate_mean": float(statistics.fmean(r["sel_q1_candidate"] for r in rows)),
        "sel_q1_control_mean": float(statistics.fmean(r["sel_q1_control"] for r in rows)),
        "prob_candidate_mean": float(statistics.fmean(r["prob_candidate"] for r in rows)),
        "prob_control_mean": float(statistics.fmean(r["prob_control"] for r in rows)),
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
