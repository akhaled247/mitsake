"""TEMPO-126 lead-state pace survival pricing local screen."""
from __future__ import annotations

import json
import math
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
from scrabble_engine.native_bridge import (
    _ensure_trie,
    native_best_play,
    native_rank_search_candidates,
)
from scrabble_engine.terminal_rollout import (
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "TEMPO126_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1308247001
ROOT_MAX = 1308248200
ROOTS = 60
TRANSFER_START = 1308250001
TRANSFER_GAMES = 40
SEL_START = 1308251001
SEL_WORLDS = 12
TRANSFER_SIM_START = 1308252001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_SIMS = 64
EVAL_START = 1308260001
EVAL_WORLDS = 16
AGENT_START = 1308270001
BOOT_SEED = 1308280001
WIN_WEIGHT = 30.0
SEL_SIMS = 32
MIN_HISTORY = 2
PASS_CAT = (0, 0, False)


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


def _category(move):
    if move.kind == "play":
        return (int(len(move.placements)), int(move.score), False)
    if move.kind == "exchange":
        return (int(len(move.exchange)), 0, True)
    return PASS_CAT


def _cat_weights(counter):
    cats = sorted(set(counter.keys()) | {PASS_CAT})
    weights = [float(counter.get(c, 0)) + 0.5 for c in cats]
    return cats, weights


def _pace_outcome(bag, actor, rack0, rack1, margin, cats0, cats1, rng, sims):
    seat_cats = [cats0, cats1]
    total = 0.0
    for _ in range(sims):
        b = int(bag)
        racks = [int(rack0), int(rack1)]
        turn = int(actor)
        diff = int(margin)
        zeros = 0
        for _step in range(300):
            cats, weights = seat_cats[turn]
            idx = int(rng.choices(range(len(cats)), weights=weights, k=1)[0])
            used, score, is_ex = cats[idx]
            used = int(used)
            score = int(score)
            if is_ex and b < 7:
                used = 0
                score = 0
                is_ex = False
            if score > 0:
                diff += score if turn == int(actor) else -score
                zeros = 0
            else:
                zeros += 1
            went_out = False
            if is_ex:
                used = min(used, racks[turn], b)
                b -= int(used)
            else:
                used = min(used, racks[turn])
                racks[turn] -= int(used)
                draw = min(int(used), b)
                b -= int(draw)
                racks[turn] += int(draw)
                if racks[turn] == 0 and b == 0:
                    went_out = True
            if went_out or zeros >= 6:
                break
            turn = 1 - turn
        total += 1.0 if diff > 0 else (0.5 if diff == 0 else 0.0)
    return float(total / sims) if sims else 0.0


def _static_ploss(margin, bag):
    denom = float(margin) / (6.0 + 0.35 * float(bag))
    return float(1.0 / (1.0 + math.exp(denom)))


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        counts = {0: Counter(), 1: Counter()}
        snaps = []
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            bag = int(view.bag_count)
            margin = int(view.scores[actor] - view.scores[1 - actor])
            if 15 <= margin <= 50 and 12 <= bag <= 35 and len(game.history) >= MIN_HISTORY and len(snaps) < TRANSFER_SNAP_PER_GAME:
                snaps.append({
                    "game_seed": int(seed), "actor": actor, "bag": int(bag),
                    "margin": int(margin),
                    "rack0": int(len(game.racks[0])), "rack1": int(len(game.racks[1])),
                    "cats0": _cat_weights(counts[0]), "cats1": _cat_weights(counts[1]),
                })
            mv = static_equity_continuation(game)
            counts[actor][_category(mv)] += 1
            game.apply(mv)
        final = game.scores
        for sn in snaps:
            actor = int(sn["actor"])
            fa, fo = int(final[actor]), int(final[1 - actor])
            y_loss = 1.0 if fa < fo else (0.5 if fa == fo else 0.0)
            sn["y_loss"] = float(y_loss)
            rows.append(sn)
    return rows


def _transfer_stage():
    chunks = [(TRANSFER_START + i, 5) for i in range(0, TRANSFER_GAMES, 5)]
    rows = []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_transfer_chunk, c) for c in chunks]):
            rows.extend(fut.result())
    rows.sort(key=lambda r: (r["game_seed"], r["actor"], r["bag"]))
    for ordinal, r in enumerate(rows):
        rng = random.Random(TRANSFER_SIM_START + ordinal * TRANSFER_SIMS)
        p_win = _pace_outcome(int(r["bag"]), int(r["actor"]), int(r["rack0"]), int(r["rack1"]), int(r["margin"]), r["cats0"], r["cats1"], rng, TRANSFER_SIMS)
        r["mech_ploss"] = float(1.0 - p_win)
        r["static_ploss"] = float(_static_ploss(int(r["margin"]), int(r["bag"])))
    if rows:
        brier_mech = float(np.mean([(float(r["mech_ploss"]) - float(r["y_loss"])) ** 2 for r in rows]))
        brier_static = float(np.mean([(float(r["static_ploss"]) - float(r["y_loss"])) ** 2 for r in rows]))
        reduction = float((brier_static - brier_mech) / brier_static) if brier_static > 0 else 0.0
        f_ratio = float(brier_static / brier_mech) if brier_mech > 0 else 0.0
    else:
        brier_mech = brier_static = reduction = f_ratio = 0.0
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "brier_mechanistic": brier_mech, "brier_static": brier_static,
        "brier_reduction": reduction, "transfer_f": f_ratio,
        "gate_brier_reduction_ge_3pct": bool(reduction >= 0.03),
        "gate_transfer_f_gt_1": bool(f_ratio > 1.0),
        "rows": rows,
    }


def _jsonable_rows(rows):
    out = []
    for r in rows:
        rr = dict(r)
        for k in ("cats0", "cats1"):
            if k in rr:
                cats, weights = rr[k]
                rr[k] = {"cats": [list(c) for c in cats], "weights": [float(w) for w in weights]}
        out.append(rr)
    return out


def _root_from_seed(lex, seed):
    game = Game.new(lex, seed=seed)
    counts = {0: Counter(), 1: Counter()}
    while not game.over:
        view = game.public_view()
        actor = int(view.player)
        bag = int(view.bag_count)
        margin = int(view.scores[actor] - view.scores[1 - actor])
        if 12 <= bag <= 35 and 15 <= margin <= 50 and int(view.opponent_rack_size) > 0:
            support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
            if len(support) >= 2:
                floor = int(support[0].score)
                eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
                if len(eligible) >= 2:
                    return view, support, eligible, {0: Counter(counts[0]), 1: Counter(counts[1])}, _tokens(view.rack)
        mv = static_equity_continuation(game)
        counts[actor][_category(mv)] += 1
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
            counts[actor][_category(support[i])] += 1
            if not g.over:
                opp = g.public_view()
                reply = native_best_play(opp.board, opp.rack, opp.lexicon).best
                if reply is None:
                    reply = static_equity_continuation(g)
                counts[1 - actor][_category(reply)] += 1
                g.apply(reply)
            if g.over:
                probs.append(1.0 if int(g.scores[actor]) > int(g.scores[1 - actor]) else (0.5 if int(g.scores[actor]) == int(g.scores[1 - actor]) else 0.0))
                continue
            margin = int(g.scores[actor] - g.scores[1 - actor])
            rng = random.Random((int(ws) + 1) * 1009 + int(i))
            probs.append(_pace_outcome(int(len(g.bag)), actor, int(len(g.racks[0])), int(len(g.racks[1])), margin,
                                       _cat_weights(counts[0]), _cat_weights(counts[1]), rng, SEL_SIMS))
        sel_p[i] = float(statistics.fmean(probs))
        cand_vals[i] = eqs[i] + WIN_WEIGHT * sel_p[i]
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
    if not (transfer["gate_brier_reduction_ge_3pct"] and transfer["gate_transfer_f_gt_1"]):
        result = {
            "schema": "mitsake-tempo126-results/v1", "experiment": "TEMPO-126",
            "status": "failed_prediction", "policy_evaluated": False,
            "policy_reason": "lead-loss Brier reduction <3% or transfer F <= 1; policy stage not run",
            "gates": {
                "brier_reduction_ge_3pct": bool(transfer["gate_brier_reduction_ge_3pct"]),
                "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
            },
            "transfer": transfer_summary,
            "transfer_rows": _jsonable_rows(transfer["rows"]),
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
            "schema": "mitsake-tempo126-results/v1", "experiment": "TEMPO-126",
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
        raise RuntimeError("invalid TEMPO126 root in tasks")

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
        "brier_reduction_ge_3pct": bool(transfer["gate_brier_reduction_ge_3pct"]),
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
            "native_mp": float(statistics.fmean(r["nat"]["mp"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-tempo126-results/v1", "experiment": "TEMPO-126",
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
        "margin_mean": float(statistics.fmean(r["actor_margin"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "leave_bands": bands,
        "select_ms_mean": float(statistics.fmean(r["select_ms"] for r in rows)),
        "select_ms_max": float(max(r["select_ms"] for r in rows)),
        "rows": rows, "transfer_rows": _jsonable_rows(transfer["rows"]),
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("rows", "transfer_rows")}, indent=2), flush=True)


if __name__ == "__main__":
    main()



