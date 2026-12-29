"""TEMPO-121 last-full-refill pace simulation local screen."""
from __future__ import annotations

import json
import random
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
from scrabble_engine.native_bridge import (  # noqa: E402
    _ensure_trie,
    native_best_play,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "TEMPO121_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1348446001
ROOT_MAX = 1348447200
ROOTS = 60
TRANSFER_START = 1348450001
TRANSFER_GAMES = 40
SEL_START = 1348451001
SEL_WORLDS = 12
TRANSFER_SIM_START = 1348452001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_SIMS = 64
EVAL_START = 1348460001
EVAL_WORLDS = 16
AGENT_START = 1348470001
BOOT_SEED = 1348480001
PACE_WEIGHT = 20.0
SEL_SIMS = 32
MIN_HISTORY = 2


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


def _draw_count(move):
    if move.kind == "play":
        return int(len(move.placements))
    if move.kind == "exchange":
        return int(len(move.exchange))
    return 0


def _weights(counter):
    return [int(counter.get(c, 0)) + 1 for c in range(8)]


def _sample(rng, weights):
    return int(rng.choices(range(8), weights=weights, k=1)[0])


def _pace_prob(bag, actor, weights0, weights1, rng, sims):
    weights = [weights0, weights1]
    hits = 0
    for _ in range(sims):
        b = int(bag)
        turn = int(actor)
        last = -1
        for _step in range(200):
            c = _sample(rng, weights[turn])
            if c > b:
                c = b
            if c == 7 and b >= 7:
                last = turn
            b -= c
            if b < 7:
                break
            turn = 1 - turn
        if last == int(actor):
            hits += 1
    return float(hits / sims) if sims else 0.0


def _static_pred(bag, actor, weights0, weights1):
    weights = [weights0, weights1]
    means = []
    for w in weights:
        denom = float(sum(w))
        means.append(int(round(sum(c * float(w[c]) for c in range(8)) / denom)) if denom > 0 else 0)
    b = int(bag)
    turn = int(actor)
    last = -1
    for _step in range(200):
        c = int(means[turn])
        if c > b:
            c = b
        if c == 7 and b >= 7:
            last = turn
        b -= c
        if b < 7:
            break
        turn = 1 - turn
    return 1.0 if last == int(actor) else 0.0


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        counts = {0: Counter(), 1: Counter()}
        snaps = []
        last_full = -1
        ply = 0
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            if 8 <= bag <= 24 and len(game.history) >= MIN_HISTORY and len(snaps) < TRANSFER_SNAP_PER_GAME:
                snaps.append({
                    "game_seed": int(seed), "ply": int(ply), "actor": actor,
                    "bag": int(bag),
                    "weights0": _weights(counts[0]), "weights1": _weights(counts[1]),
                })
            mv = static_equity_continuation(game)
            draw = _draw_count(mv)
            bag_before = len(game.bag)
            if mv.kind == "play" and len(mv.placements) == 7 and bag_before >= 7:
                last_full = actor
            counts[actor][int(draw)] += 1
            game.apply(mv)
            ply += 1
            if ply > 180:
                raise RuntimeError("TEMPO121 transfer plies")
        if last_full == -1:
            continue
        for sn in snaps:
            sn["y"] = 1.0 if int(sn["actor"]) == int(last_full) else 0.0
            rows.append(sn)
    return rows


def _transfer_stage():
    chunks = [(TRANSFER_START + i, 5) for i in range(0, TRANSFER_GAMES, 5)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_transfer_chunk, c) for c in chunks]):
            rows.extend(fut.result())
    rows.sort(key=lambda r: (r["game_seed"], r["ply"]))
    for ordinal, r in enumerate(rows):
        rng = random.Random(TRANSFER_SIM_START + ordinal * TRANSFER_SIMS)
        r["mech_pred"] = _pace_prob(int(r["bag"]), int(r["actor"]), r["weights0"], r["weights1"], rng, TRANSFER_SIMS)
        r["static_pred"] = _static_pred(int(r["bag"]), int(r["actor"]), r["weights0"], r["weights1"])
    if rows:
        brier_mech = float(np.mean([(float(r["mech_pred"]) - float(r["y"])) ** 2 for r in rows]))
        brier_static = float(np.mean([(float(r["static_pred"]) - float(r["y"])) ** 2 for r in rows]))
        reduction = float((brier_static - brier_mech) / brier_static) if brier_static > 0 else 0.0
        f_ratio = float(brier_static / brier_mech) if brier_mech > 0 else 0.0
        acc_mech = float(np.mean([(float(r["mech_pred"]) >= 0.5) == (float(r["y"]) >= 0.5) for r in rows]))
        acc_static = float(np.mean([(float(r["static_pred"]) >= 0.5) == (float(r["y"]) >= 0.5) for r in rows]))
    else:
        brier_mech = brier_static = reduction = f_ratio = acc_mech = acc_static = 0.0
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "brier_mechanistic": brier_mech, "brier_static": brier_static,
        "brier_reduction": reduction, "transfer_f": f_ratio,
        "accuracy_mechanistic": acc_mech, "accuracy_static": acc_static,
        "gate_brier_reduction_ge_5pct": bool(reduction >= 0.05),
        "gate_transfer_f_gt_1": bool(f_ratio > 1.0),
        "rows": rows,
    }


def _root_from_seed(lex, seed):
    game = Game.new(lex, seed=seed)
    counts = {0: Counter(), 1: Counter()}
    while not game.over:
        view = game.public_view()
        actor = int(view.player)
        bag = int(view.bag_count)
        if 20 <= bag <= 24 and int(view.opponent_rack_size) > 0:
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            if len(support) >= 2:
                floor = int(support[0].score)
                eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                if len(eligible) >= 2:
                    return view, support, eligible, {0: Counter(counts[0]), 1: Counter(counts[1])}, _tokens(view.rack)
        mv = static_equity_continuation(game)
        counts[actor][int(_draw_count(mv))] += 1
        game.apply(mv)
    return None


def _eval_move(view, move, actor, eval_seeds):
    spreads = []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
    }


def _root_task(args):
    root_index, seed = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, base_counts, init_tokens = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_p = {}
    cand_vals = {}
    for i in eligible:
        probs = []
        for ws in sel_seeds:
            g = make_public_world(view, ws)
            g.apply(support[i])
            counts = {0: Counter(base_counts[0]), 1: Counter(base_counts[1])}
            counts[actor][int(_draw_count(support[i]))] += 1
            if not g.over:
                opp = g.public_view()
                reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
                if reply is None:
                    reply = static_equity_continuation(g)
                counts[1 - actor][int(_draw_count(reply))] += 1
                g.apply(reply)
            if g.over:
                probs.append(0.0)
                continue
            rng = random.Random((int(ws) + 1) * 1009 + int(i))
            probs.append(_pace_prob(int(len(g.bag)), actor, _weights(counts[0]), _weights(counts[1]), rng, SEL_SIMS))
        sel_p[i] = float(statistics.fmean(probs))
        cand_vals[i] = eqs[i] + PACE_WEIGHT * sel_p[i]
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
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "candidate_index": int(ci), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_p_candidate": float(sel_p[ci]), "sel_p_control": float(sel_p[bi]),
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
    if not (transfer["gate_brier_reduction_ge_5pct"] and transfer["gate_transfer_f_gt_1"]):
        result = {
            "schema": "mitsake-tempo121-results/v1", "experiment": "TEMPO-121",
            "status": "failed_prediction", "policy_evaluated": False,
            "policy_reason": "Brier reduction <5% or transfer F <= 1; policy stage not run",
            "gates": {
                "brier_reduction_ge_5pct": bool(transfer["gate_brier_reduction_ge_5pct"]),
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
        if _root_from_seed(lex, seed) is not None:
            roots.append((len(roots), int(seed)))
        seed += 1
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-tempo121-results/v1", "experiment": "TEMPO-121",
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
        raise RuntimeError("invalid TEMPO121 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_mp = mean_pack("cand", "mp")
    nat_mp = mean_pack("nat", "mp")
    ctrl_mp = mean_pack("ctrl", "mp")
    mp_delta = [float(r["mp_candidate_minus_native"]) for r in rows]
    mp_ci = _boot_ci(mp_delta, BOOT_SEED)
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    gates = {
        "brier_reduction_ge_5pct": bool(transfer["gate_brier_reduction_ge_5pct"]),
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
            "candidate_mp": float(statistics.fmean(r["cand"]["mp"] for r in sub)) if sub else None,
            "control_mp": float(statistics.fmean(r["ctrl"]["mp"] for r in sub)) if sub else None,
            "native_mp": float(statistics.fmean(r["nat"]["mp"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-tempo121-results/v1", "experiment": "TEMPO-121",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "eval_mp_candidate": cand_mp, "eval_mp_control": ctrl_mp, "eval_mp_native": nat_mp,
        "mp_candidate_minus_native": float(statistics.fmean(mp_delta)),
        "mp_candidate_minus_native_ci95": mp_ci,
        "mp_candidate_minus_control": float(cand_mp - ctrl_mp),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(r["spread_candidate_minus_native"] for r in rows)),
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "sel_p_candidate_mean": float(statistics.fmean(r["sel_p_candidate"] for r in rows)),
        "sel_p_control_mean": float(statistics.fmean(r["sel_p_control"] for r in rows)),
        "bag_count_mean": float(statistics.fmean(r["bag_count"] for r in rows)),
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
