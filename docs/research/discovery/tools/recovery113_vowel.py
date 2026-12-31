"""RECOVERY-113 sustained vowel-shortage pricing local screen."""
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
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates  # noqa: E402
from scrabble_engine.terminal_rollout import (  # noqa: E402
    finish_terminal_world,
    make_public_world,
    static_equity_continuation,
)

DISCOVERY = ROOT / "docs" / "research" / "discovery"
RESULT_PATH = DISCOVERY / "RECOVERY113_HOLDOUT_RESULTS_2026-12-28.json"

ROOT_START = 1313670001
ROOT_MAX = 1313676000
ROOTS = 60
SEL_START = 1313680001
SEL_WORLDS = 12
EVAL_START = 1313690001
EVAL_WORLDS = 16
AGENT_START = 1313700001
TRANSFER_START = 1313710001
TRANSFER_GAMES = 40
TRANSFER_WORLD_START = 1313711001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
BOOT_SEED = 1313720001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
MIN_HISTORY = 2
MIN_BAG = 8
VOWELS = set("AEIOU")
LOW_THRESHOLD = 15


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


def _vowel_count(tokens):
    return int(sum(1 for t in tokens if t in VOWELS))


def _consonant_count(tokens):
    return int(sum(1 for t in tokens if t != "?" and t not in VOWELS))


def _loss_for(vowel_free, move):
    if not vowel_free:
        return 0.0
    if move.kind != "play":
        return float(LOW_THRESHOLD)
    score = int(move.score)
    return float(max(0, LOW_THRESHOLD - score)) if score < LOW_THRESHOLD else 0.0


def _follow_vowel(game, actor, turns=3):
    records = []
    guard = 0
    while len(records) < turns and not game.over and guard < 40:
        if int(game.turn) != actor:
            game.apply(static_equity_continuation(game))
        else:
            toks = _tokens(game.racks[actor])
            vfree = _vowel_count(toks) == 0
            mv = static_equity_continuation(game)
            score = int(mv.score) if mv.kind == "play" else 0
            low = bool(vfree and (mv.kind != "play" or score < LOW_THRESHOLD))
            forced = bool(vfree and mv.kind != "play")
            records.append({"vfree": vfree, "low": low, "forced": forced})
            game.apply(mv)
        guard += 1
    consec = 0
    for rec in records:
        if rec["low"]:
            consec += 1
        else:
            break
    return {
        "consec": float(consec),
        "low_count": float(sum(1 for r in records if r["low"])),
        "starved": float(sum(1 for r in records if r["vfree"])),
        "forced": float(sum(1 for r in records if r["forced"])),
        "recorded": int(len(records)),
    }


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    game.apply(move)
    return _follow_vowel(game, actor, turns=3)


def _transfer_chunk(task):
    start, count = task
    lex = _lexicon()
    rows = []
    loss_sum = 0.0
    loss_n = 0
    for seed in range(start, start + count):
        game = Game.new(lex, seed=seed)
        seq = {0: [], 1: []}
        snaps = {0: [], 1: []}
        ply = 0
        while not game.over:
            view = game.public_view()
            actor = int(view.player)
            toks = _tokens(view.rack)
            vcount = _vowel_count(toks)
            vfree = vcount == 0
            if vfree and len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG:
                snaps[actor].append({
                    "own_index": len(seq[actor]), "ply": int(ply),
                    "view": view, "actor": actor,
                })
            mv = static_equity_continuation(game)
            if vfree:
                loss_sum += _loss_for(True, mv)
                loss_n += 1
            score = int(mv.score) if mv.kind == "play" else 0
            low = bool(vfree and (mv.kind != "play" or score < LOW_THRESHOLD))
            seq[actor].append({"vfree": vfree, "low": low})
            game.apply(mv)
            ply += 1
            if ply > 180:
                raise RuntimeError("RECOVERY113 transfer plies")
        valid = []
        for actor in (0, 1):
            values = seq[actor]
            for sn in snaps[actor]:
                idx = int(sn["own_index"])
                if idx + 2 < len(values):
                    run = 0
                    for rec in values[idx:idx + 3]:
                        if rec["low"]:
                            run += 1
                        else:
                            break
                    valid.append({
                        "ply": int(sn["ply"]), "actor": int(actor),
                        "view": sn["view"], "y": float(run),
                    })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_vowel(world, int(sn["actor"]), turns=3)["consec"])
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": 3.0,
            })
    return rows, float(loss_sum), int(loss_n)


def _transfer_stage():
    chunks = [(TRANSFER_START + i, 5) for i in range(0, TRANSFER_GAMES, 5)]
    rows = []
    loss_sum = 0.0
    loss_n = 0
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in as_completed([pool.submit(_transfer_chunk, c) for c in chunks]):
            r, ls, ln = fut.result()
            rows.extend(r)
            loss_sum += ls
            loss_n += ln
    rows.sort(key=lambda r: (r["game_seed"], r["ply"]))
    if rows:
        mse_mech = float(np.mean([(r["mech_pred"] - r["y"]) ** 2 for r in rows]))
        mse_static = float(np.mean([(r["static_pred"] - r["y"]) ** 2 for r in rows]))
        mae_mech = float(np.mean([abs(r["mech_pred"] - r["y"]) for r in rows]))
        mae_static = float(np.mean([abs(r["static_pred"] - r["y"]) for r in rows]))
        f_ratio = float(mse_static / mse_mech) if mse_mech > 0 else 0.0
    else:
        mse_mech = mse_static = mae_mech = mae_static = f_ratio = 0.0
    mean_loss = float(loss_sum / loss_n) if loss_n > 0 else 10.0
    lam = float(min(15.0, max(5.0, mean_loss)))
    return {
        "states": len(rows), "games": TRANSFER_GAMES,
        "loss_turns": int(loss_n), "mean_forced_dump_loss": mean_loss,
        "lambda": lam,
        "mse_mechanistic": mse_mech, "mse_static": mse_static,
        "mae_mechanistic": mae_mech, "mae_static": mae_static,
        "transfer_f": f_ratio, "gate_transfer_f_gt_1": bool(f_ratio > 1.0),
        "rows": rows, "lambda": lam,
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
    init_tokens = _tokens(view.rack)
    init_v = _vowel_count(init_tokens)
    init_c = _consonant_count(init_tokens)
    if init_v > 1 or init_c < 5:
        return None
    support = [m for m in native_rank_search_candidates(view, candidates=6, candidate_pool="equity") if m.kind == "play"]
    if len(support) < 2:
        return None
    floor = int(support[0].score)
    eligible = [i for i, m in enumerate(support) if int(m.score) >= floor]
    if len(eligible) < 2:
        return None
    kept_vowels = [_vowel_count(remaining_letters(view.rack, m.placements)) for m in support]
    elig_kept = [kept_vowels[i] for i in eligible]
    if not (min(elig_kept) == 0 and max(elig_kept) >= 1):
        return None
    unseen_total = int(sum(int(c) for c in view.unseen.values()))
    unseen_vowels = int(sum(int(c) for t, c in view.unseen.items() if t in VOWELS))
    unseen_share = float(unseen_vowels / unseen_total) if unseen_total > 0 else 0.0
    return view, support, eligible, kept_vowels, init_tokens, init_v, init_c, unseen_share


def _eval_move(view, move, actor, eval_seeds):
    spreads, consec, low_count, starved, forced = [], [], [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        consec.append(traj["consec"])
        low_count.append(traj["low_count"])
        starved.append(traj["starved"])
        forced.append(traj["forced"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "consec": float(statistics.fmean(consec)),
        "low_count": float(statistics.fmean(low_count)),
        "starved": float(statistics.fmean(starved)),
        "forced": float(statistics.fmean(forced)),
    }


def _root_task(args):
    root_index, seed, plies, lam = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, kept_vowels, init_tokens, init_v, init_c, unseen_share = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    sel_consec = {}
    cand_vals = {}
    pen_vals = {}
    for i in eligible:
        vals = [_trajectory_after_move(view, support[i], ws, actor)["consec"] for ws in sel_seeds]
        sel_consec[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] - lam * sel_consec[i]
        pen_vals[i] = eqs[i] - lam * (1.0 if kept_vowels[i] == 0 else 0.0)
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    pi = max(eligible, key=lambda i: (pen_vals[i], -i))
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
    pen_pack = pack_for(support[pi])
    nat_pack = pack_for(native)
    return {
        "root_index": int(root_index), "game_seed": int(seed), "plies": int(plies),
        "invalid": False, "actor": actor, "bag_count": int(view.bag_count),
        "actor_margin": int(view.scores[actor] - view.scores[1 - actor]),
        "initial_leave_value": float(leave_value(init_tokens, lexicon_name=view.lexicon.name)),
        "initial_vowels": int(init_v), "initial_consonants": int(init_c),
        "unseen_vowel_share": float(unseen_share),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "kept_vowels": [int(x) for x in kept_vowels],
        "candidate_index": int(ci), "control_index": int(bi),
        "penalty_index": int(pi), "native_index": (int(ni) if ni is not None else None),
        "sel_consec_candidate": float(sel_consec[ci]),
        "sel_consec_control": float(sel_consec[bi]),
        "sel_consec_penalty": float(sel_consec[pi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "pen": pen_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "consec_delta_candidate_minus_control": float(cand_pack["consec"] - ctrl_pack["consec"]),
        "consec_delta_candidate_minus_penalty": float(cand_pack["consec"] - pen_pack["consec"]),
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
    lam = float(transfer["lambda"])
    transfer_summary = {k: v for k, v in transfer.items() if k != "rows"}
    print(json.dumps({"stage": "transfer", **transfer_summary}, indent=2), flush=True)
    if not transfer["gate_transfer_f_gt_1"]:
        result = {
            "schema": "mitsake-recovery113-results/v1", "experiment": "RECOVERY-113",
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
            roots.append((idx, int(seed), int(plies), lam))
        seed += 1
    if len(roots) != ROOTS:
        result = {
            "schema": "mitsake-recovery113-results/v1", "experiment": "RECOVERY-113",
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
        raise RuntimeError("invalid RECOVERY113 root in tasks")

    def mean_pack(label, metric):
        return float(statistics.fmean(r[label][metric] for r in rows))

    cand_consec = mean_pack("cand", "consec")
    ctrl_consec = mean_pack("ctrl", "consec")
    pen_consec = mean_pack("pen", "consec")
    nat_consec = mean_pack("nat", "consec")
    cand_spread = mean_pack("cand", "spread")
    ctrl_spread = mean_pack("ctrl", "spread")
    pen_spread = mean_pack("pen", "spread")
    nat_spread = mean_pack("nat", "spread")
    reduction = float((ctrl_consec - cand_consec) / ctrl_consec) if ctrl_consec > 0 else 0.0
    cand_forced = mean_pack("cand", "forced")
    ctrl_forced = mean_pack("ctrl", "forced")
    cand_starved = mean_pack("cand", "starved")
    ctrl_starved = mean_pack("ctrl", "starved")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cn_ci = _boot_ci(cn, BOOT_SEED)
    gates = {
        "consec_reduction_ge_10pct": bool(reduction >= 0.10),
        "transfer_f_gt_1": bool(transfer["gate_transfer_f_gt_1"]),
        "consec_not_greater_than_static_penalty": bool(cand_consec <= pen_consec),
        "starved_not_greater_than_control": bool(cand_starved <= ctrl_starved),
        "forced_fewer_than_control": bool(cand_forced < ctrl_forced),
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
            "candidate_consec": float(statistics.fmean(r["cand"]["consec"] for r in sub)) if sub else None,
            "control_consec": float(statistics.fmean(r["ctrl"]["consec"] for r in sub)) if sub else None,
            "candidate_spread": float(statistics.fmean(r["cand"]["spread"] for r in sub)) if sub else None,
            "control_spread": float(statistics.fmean(r["ctrl"]["spread"] for r in sub)) if sub else None,
            "native_spread": float(statistics.fmean(r["nat"]["spread"] for r in sub)) if sub else None,
        }
    result = {
        "schema": "mitsake-recovery113-results/v1", "experiment": "RECOVERY-113",
        "status": "passed" if all(gates.values()) else "failed",
        "policy_evaluated": True, "gates": gates, "holdout_roots": len(rows),
        "root_seed_min": rows[0]["game_seed"], "root_seed_max": rows[-1]["game_seed"],
        "lambda": lam, "transfer": transfer_summary,
        "candidate_consec": cand_consec, "control_consec": ctrl_consec,
        "penalty_consec": pen_consec, "native_consec": nat_consec,
        "consec_reduction": reduction,
        "consec_vs_penalty_delta": float(cand_consec - pen_consec),
        "candidate_low_count": mean_pack("cand", "low_count"),
        "control_low_count": mean_pack("ctrl", "low_count"),
        "penalty_low_count": mean_pack("pen", "low_count"),
        "native_low_count": mean_pack("nat", "low_count"),
        "candidate_starved": cand_starved, "control_starved": ctrl_starved,
        "penalty_starved": mean_pack("pen", "starved"),
        "native_starved": mean_pack("nat", "starved"),
        "candidate_forced": cand_forced, "control_forced": ctrl_forced,
        "penalty_forced": mean_pack("pen", "forced"),
        "native_forced": mean_pack("nat", "forced"),
        "eval_spread_candidate": cand_spread, "eval_spread_control": ctrl_spread,
        "eval_spread_penalty": pen_spread, "eval_spread_native": nat_spread,
        "spread_candidate_minus_native": float(statistics.fmean(cn)),
        "spread_candidate_minus_native_ci95": cn_ci,
        "spread_candidate_minus_control": float(statistics.fmean(r["spread_candidate_minus_control"] for r in rows)),
        "spread_candidate_minus_penalty": float(cand_spread - pen_spread),
        "eval_mp_candidate": mean_pack("cand", "mp"),
        "eval_mp_control": mean_pack("ctrl", "mp"),
        "eval_mp_penalty": mean_pack("pen", "mp"),
        "eval_mp_native": mean_pack("nat", "mp"),
        "sel_consec_candidate_mean": float(statistics.fmean(r["sel_consec_candidate"] for r in rows)),
        "sel_consec_control_mean": float(statistics.fmean(r["sel_consec_control"] for r in rows)),
        "switches_vs_native": int(sum(r["switched_vs_native"] for r in rows)),
        "switches_vs_control": int(sum(r["switched_vs_control"] for r in rows)),
        "switches_vs_penalty": int(sum(r["candidate_index"] != r["penalty_index"] for r in rows)),
        "initial_vowel0_roots": int(sum(1 for r in rows if r["initial_vowels"] == 0)),
        "initial_vowel1_roots": int(sum(1 for r in rows if r["initial_vowels"] == 1)),
        "unseen_vowel_share_mean": float(statistics.fmean(r["unseen_vowel_share"] for r in rows)),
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
