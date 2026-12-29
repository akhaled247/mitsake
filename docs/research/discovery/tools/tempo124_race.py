"""TEMPO-124 scarce-tile first-draw race pricing local screen."""
from __future__ import annotations

import json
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
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "TEMPO124_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1380905001
ROOT_MAX = 1380906200
ROOTS = 60
TRANSFER_START = 1380910001
TRANSFER_GAMES = 40
SEL_START = 1380911001
SEL_WORLDS = 12
TRANSFER_WORLD_START = 1380912001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
EVAL_START = 1380920001
EVAL_WORLDS = 16
AGENT_START = 1380930001
BOOT_SEED = 1380940001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MIN_HISTORY = 2
MIN_BAG = 8
SURPLUS_BASE = 25
STATIC_SCALE = 30.0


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


def _scarce_token(view):
    unseen = view.unseen
    if int(unseen.get("?", 0)) == 1:
        return "?"
    for letter in ("Q", "Z", "J", "X"):
        if int(unseen.get(letter, 0)) == 1:
            return letter
    return None


def _draw_count(move):
    if move.kind == "play":
        return int(len(move.placements))
    if move.kind == "exchange":
        return int(len(move.exchange))
    return 0


def _record_move(game, move):
    player = int(game.turn)
    bag_before = Counter(_tokens(game.bag))
    rack_before = Counter(_tokens(game.racks[player]))
    game.apply(move)
    if move.kind == "play":
        drawn = list((bag_before - Counter(_tokens(game.bag))).elements())
    elif move.kind == "exchange":
        gained = Counter(_tokens(game.racks[player])) + Counter(str(t).upper() for t in move.exchange) - rack_before
        drawn = list(gained.elements())
    else:
        drawn = []
    if move.kind == "play":
        placement_tokens = ["?" if p.is_blank else str(p.letter).upper() for p in move.placements]
        score = int(move.score)
    else:
        placement_tokens = []
        score = 0
    return {"player": int(player), "score": int(score),
            "placement_tokens": placement_tokens, "drawn_tokens": drawn}


def _race_from_records(records, actor, scarce, initial_opp_held):
    actor = int(actor)
    opp = 1 - actor
    if initial_opp_held:
        first_seat = opp
        first_idx = -1
    else:
        first_seat = None
        first_idx = None
        for i, r in enumerate(records):
            if scarce in r["drawn_tokens"]:
                first_seat = int(r["player"])
                first_idx = int(i)
                break
        if first_seat is None:
            return 0.0
    for r in records[first_idx + 1:]:
        if int(r["player"]) == int(first_seat):
            surplus = max(0, int(r["score"]) - SURPLUS_BASE) if scarce in r["placement_tokens"] else 0
            return float(surplus if int(first_seat) == actor else -surplus)
    return 0.0


def _follow_race(game, actor, scarce, first_move=None, max_plies=8):
    initial_opp_held = scarce in _tokens(game.racks[1 - int(actor)])
    records = []
    if first_move is not None and not game.over:
        records.append(_record_move(game, first_move))
    while len(records) < max_plies and not game.over:
        records.append(_record_move(game, static_equity_continuation(game)))
    return _race_from_records(records, int(actor), scarce, bool(initial_opp_held))


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        records = []
        snaps = []
        draws = {0: [], 1: []}
        ply = 0
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            mv = static_equity_continuation(game)
            scarce = _scarce_token(view) if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG else None
            if scarce is not None and len(snaps) < TRANSFER_SNAP_PER_GAME:
                opp_draws = draws[1 - actor]
                snaps.append({
                    "game_seed": int(seed), "ply": int(ply), "actor": actor,
                    "view": view, "scarce": scarce,
                    "opp_held": bool(scarce in _tokens(game.racks[1 - actor])),
                    "d_actor": int(_draw_count(mv)),
                    "d_opp_mean": float(statistics.fmean(opp_draws)) if opp_draws else 3.0,
                    "unseen_total": int(sum(int(c) for c in view.unseen.values())),
                })
            records.append(_record_move(game, mv))
            draws[actor].append(int(_draw_count(mv)))
            ply += 1
            if ply > 180:
                raise RuntimeError("TEMPO124 transfer plies")
        valid = []
        for sn in snaps:
            actor = int(sn["actor"])
            y = _race_from_records(records[int(sn["ply"]):], actor, sn["scarce"], bool(sn["opp_held"]))
            valid.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": actor,
                "view": sn["view"], "scarce": sn["scarce"],
                "d_actor": int(sn["d_actor"]), "d_opp_mean": float(sn["d_opp_mean"]),
                "unseen_total": int(sn["unseen_total"]), "y": float(y),
            })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_race(world, int(sn["actor"]), sn["scarce"], first_move=None))
            u = max(1, int(sn["unseen_total"]))
            d_actor = int(sn["d_actor"])
            p_actor = float(d_actor / u)
            p_rival = float((1.0 - p_actor) * (float(sn["d_opp_mean"]) / max(1.0, float(u - d_actor))))
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "scarce": sn["scarce"], "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(STATIC_SCALE * (p_actor - p_rival)),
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
        mae_mech = float(np.mean([abs(r["mech_pred"] - r["y"]) for r in rows]))
        mae_static = float(np.mean([abs(r["static_pred"] - r["y"]) for r in rows]))
        mse_mech = float(np.mean([(r["mech_pred"] - r["y"]) ** 2 for r in rows]))
        mse_static = float(np.mean([(r["static_pred"] - r["y"]) ** 2 for r in rows]))
        reduction = float((mae_static - mae_mech) / mae_static) if mae_static > 0 else 0.0
        f_ratio = float(mse_static / mse_mech) if mse_mech > 0 else 0.0
    else:
        mae_mech = mae_static = mse_mech = mse_static = reduction = f_ratio = 0.0
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "mae_mechanistic": mae_mech, "mae_static": mae_static,
        "mse_mechanistic": mse_mech, "mse_static": mse_static,
        "mae_reduction": reduction, "transfer_f": f_ratio,
        "gate_mae_reduction_ge_5pct": bool(reduction >= 0.05),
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
    scarce = _scarce_token(view)
    if scarce is None:
        return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    draw_lengths = [_draw_count(support[i]) for i in eligible]
    if max(draw_lengths) - min(draw_lengths) < 2:
        return None
    return view, support, eligible, scarce, _tokens(view.rack), [int(_draw_count(m)) for m in support]


def _eval_move(view, move, actor, scarce, eval_seeds):
    spreads, races = [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        races.append(_follow_race(make_public_world(view, ws), actor, scarce, first_move=move))
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "race": float(statistics.fmean(races)),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, scarce, init_tokens, draw_counts = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_race = {}
    cand_vals = {}
    for i in eligible:
        vals = [_follow_race(make_public_world(view, ws), actor, scarce, first_move=support[i]) for ws in sel_seeds]
        sel_race[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] + sel_race[i]
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    native = _champion(AGENT_START + root_index).choose(view)
    ni = next((i for i, m in enumerate(support) if _move_key(m) == _move_key(native)), None)
    eval_seeds = [EVAL_START + root_index * EVAL_WORLDS + w for w in range(EVAL_WORLDS)]
    cache = {}

    def pack_for(move):
        key = _move_key(move)
        if key not in cache:
            cache[key] = _eval_move(view, move, actor, scarce, eval_seeds)
        return cache[key]

    cand_pack = pack_for(support[ci])
    ctrl_pack = pack_for(support[bi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "scarce": scarce,
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "draw_counts": [int(x) for x in draw_counts],
        "candidate_index": int(ci), "control_index": int(bi),
        "native_index": (int(ni) if ni is not None else None),
        "sel_race_candidate": float(sel_race[ci]), "sel_race_control": float(sel_race[bi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "race_delta_candidate_minus_control": float(cand_pack["race"] - ctrl_pack["race"]),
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
    if not (transfer["gate_mae_reduction_ge_5pct"] and transfer["gate_transfer_f_gt_1"]):
        result = {
            "schema": "mitsake-tempo124-results/v1", "experiment": "TEMPO-124",
            "status": "failed_prediction", "policy_evaluated": False,
            "policy_reason": "draw-value MAE reduction <5% or transfer F <= 1; policy stage not run",
            "gates": {
                "mae_reduction_ge_5pct": bool(transfer["gate_mae_reduction_ge_5pct"]),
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
            "schema": "mitsake-tempo124-results/v1", "experiment": "TEMPO-124",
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
        raise RuntimeError("invalid TEMPO124 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    nat_spread = mean_pack("nat", "spread")
    cand_race = mean_pack("cand", "race")
    ctrl_race = mean_pack("ctrl", "race")
    nat_race = mean_pack("nat", "race")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "mae_reduction_ge_5pct": bool(transfer["gate_mae_reduction_ge_5pct"]),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "spread_gt_static_control": bool(cand_spread > ctrl_spread),
        "spread_gt_native": bool(cand_spread > nat_spread),
        "paired_spread_ci_lower_gt_0": bool(cn_ci[0] > 0.0),
        "race_not_lower_than_control": bool(cand_race >= ctrl_race),
        "all_roots_complete": bool(len(rows) == ROOTS),
    }
    bands = {}
    for band in ("low_lt0", "mid_0_15", "high_ge15"):
        sub = [r for r in rows if _leave_band(r["initial_leave_value"]) == band]
        bands[band] = {
            "roots": len(sub),
            "candidate_race": float(statistics.fmean(r["cand"]["race"] for r in sub)) if sub else None,
            "control_race": float(statistics.fmean(r["ctrl"]["race"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    scarce_counts = {}
    for r in rows:
        scarce_counts[str(r["scarce"])] = int(scarce_counts.get(str(r["scarce"]), 0) + 1)
    result = {
        "schema": "mitsake-tempo124-results/v1", "experiment": "TEMPO-124",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "transfer": transfer_summary,
        "candidate_race": cand_race, "control_race": ctrl_race, "native_race": nat_race,
        "race_delta_candidate_minus_control": float(cand_race - ctrl_race),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_native": mean_pack("nat", "mp"),
        "sel_race_candidate_mean": float(statistics.fmean(r["sel_race_candidate"] for r in rows)),
        "sel_race_control_mean": float(statistics.fmean(r["sel_race_control"] for r in rows)),
        "scarce_counts": scarce_counts,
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
