"""RECOVERY-112 Tier 0/1 bounded screening: joint duplicate-clearance pricing."""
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
RESULT_PATH = DISCOVERY / "RECOVERY112_TIER01_RESULTS_2026-12-29.json"

ROOT_START = 1870000001
ROOT_MAX = 1870003000
ROOTS = 120
SEL_START = 1870100001
SEL_WORLDS = 12
EVAL_START = 1870200001
EVAL_WORLDS = 16
AGENT_START = 1870300001
TRANSFER_START = 1870400001
TRANSFER_GAMES = 40
TRANSFER_WORLD_START = 1870500001
TRANSFER_SNAP_PER_GAME = 3
TRANSFER_WORLDS = 12
BOOT_SEED = 1870600001
PREFIX_PLIES = (3, 5, 7, 9, 11, 13)
PENALTY = 3.0
MIN_HISTORY = 2
MIN_BAG = 8
EXCLUDED = {"S", "E", "?"}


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


def _dup_excess(tokens):
    counts = Counter(t for t in tokens if t not in EXCLUDED)
    return int(sum(max(0, c - 1) for c in counts.values()))


def _dup_letters(tokens):
    counts = Counter(t for t in tokens if t not in EXCLUDED)
    return {letter: c for letter, c in counts.items() if c >= 2}


def _follow_retained(game, actor, turns=3):
    recorded = []
    joint = 0
    seq = 0
    guard = 0
    while len(recorded) < turns and not game.over and guard < 40:
        if int(game.turn) != actor:
            game.apply(static_equity_continuation(game))
        else:
            toks = _tokens(game.racks[actor])
            recorded.append(_dup_excess(toks))
            dups = _dup_letters(toks)
            mv = static_equity_continuation(game)
            if dups and mv.kind == "play":
                used = Counter(str(p.letter).upper() for p in mv.placements if not p.is_blank)
                for letter in dups:
                    u = int(used.get(letter, 0))
                    if u >= 2:
                        joint += 1
                    elif u == 1:
                        seq += 1
            game.apply(mv)
        guard += 1
    return {
        "retained": float(sum(recorded)),
        "dup_turns": float(sum(1 for x in recorded if x > 0)),
        "joint": float(joint),
        "seq": float(seq),
        "recorded": int(len(recorded)),
    }


def _trajectory_after_move(view, move, world_seed, actor):
    game = make_public_world(view, world_seed)
    game.apply(move)
    return _follow_retained(game, actor, turns=3)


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
            toks = _tokens(view.rack)
            dup = _dup_excess(toks)
            if len(game.history) >= MIN_HISTORY and len(game.bag) >= MIN_BAG and dup >= 1:
                snaps[actor].append({
                    "own_index": len(seq[actor]), "ply": int(ply),
                    "view": view, "actor": actor, "dup": int(dup),
                })
            seq[actor].append(int(dup))
            game.apply(static_equity_continuation(game))
            ply += 1
            if ply > 180:
                raise RuntimeError("RECOVERY112 transfer plies")
        valid = []
        for actor in (0, 1):
            values = seq[actor]
            for sn in snaps[actor]:
                idx = int(sn["own_index"])
                if idx + 2 < len(values):
                    valid.append({
                        "ply": int(sn["ply"]), "actor": int(actor),
                        "view": sn["view"], "dup": int(sn["dup"]),
                        "y": float(sum(values[idx:idx + 3])),
                    })
        valid.sort(key=lambda r: r["ply"])
        valid = valid[:TRANSFER_SNAP_PER_GAME]
        for ordinal, sn in enumerate(valid):
            base = TRANSFER_WORLD_START + (seed - TRANSFER_START) * (TRANSFER_SNAP_PER_GAME * TRANSFER_WORLDS) + ordinal * TRANSFER_WORLDS
            preds = []
            for w in range(TRANSFER_WORLDS):
                world = make_public_world(sn["view"], base + w)
                preds.append(_follow_retained(world, int(sn["actor"]), turns=3)["retained"])
            rows.append({
                "game_seed": int(seed), "ply": int(sn["ply"]), "actor": int(sn["actor"]),
                "y": float(sn["y"]),
                "mech_pred": float(statistics.fmean(preds)),
                "static_pred": float(PENALTY * int(sn["dup"])),
                "dup": int(sn["dup"]),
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
        "mse_mechanistic": mse_mech, "mse_static_penalty": mse_static,
        "mae_mechanistic": mae_mech, "mae_static_penalty": mae_static,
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
    init_tokens = _tokens(view.rack)
    init_dup = _dup_excess(init_tokens)
    if init_dup < 1:
        return None
    kept_excess = []
    for move in support:
        kept = remaining_letters(view.rack, move.placements)
        kept_excess.append(_dup_excess(kept))
    elig_kept = [kept_excess[i] for i in eligible]
    if max(elig_kept) - min(elig_kept) < 1:
        return None
    return view, support, eligible, kept_excess, init_tokens, init_dup


def _eval_move(view, move, actor, eval_seeds):
    spreads, retained, dup_turns, joint, seq = [], [], [], [], []
    for ws in eval_seeds:
        gterm = make_public_world(view, ws)
        gterm.apply(move)
        scores = finish_terminal_world(gterm)
        spreads.append(float(int(scores[actor]) - int(scores[1 - actor])))
        traj = _trajectory_after_move(view, move, ws, actor)
        retained.append(traj["retained"])
        dup_turns.append(traj["dup_turns"])
        joint.append(traj["joint"])
        seq.append(traj["seq"])
    return {
        "spread": float(statistics.fmean(spreads)),
        "mp": float(statistics.fmean([_mp(v) for v in spreads])),
        "retained": float(statistics.fmean(retained)),
        "dup_turns": float(statistics.fmean(dup_turns)),
        "joint": float(statistics.fmean(joint)),
        "seq": float(statistics.fmean(seq)),
    }


def _root_task(args):
    root_index, seed, plies = args
    lex = _lexicon()
    made = _root_from_seed(lex, seed, plies)
    if made is None:
        return {"root_index": root_index, "invalid": True}
    view, support, eligible, kept_excess, init_tokens, init_dup = made
    t0 = time.perf_counter()
    actor = int(view.player)
    eqs = {i: float(equity(view.board, view.rack, support[i], lexicon_name=view.lexicon.name)) for i in eligible}
    sel_seeds = [SEL_START + root_index * SEL_WORLDS + w for w in range(SEL_WORLDS)]
    t_sel = time.perf_counter()
    sel_retained = {}
    cand_vals = {}
    pen_vals = {}
    for i in eligible:
        vals = [_trajectory_after_move(view, support[i], ws, actor)["retained"] for ws in sel_seeds]
        sel_retained[i] = float(statistics.fmean(vals))
        cand_vals[i] = eqs[i] - PENALTY * sel_retained[i]
        pen_vals[i] = eqs[i] - PENALTY * float(kept_excess[i])
    ci = max(eligible, key=lambda i: (cand_vals[i], -i))
    bi = max(eligible, key=lambda i: (eqs[i], -i))
    pi = max(eligible, key=lambda i: (pen_vals[i], -i))
    select_ms_val = (time.perf_counter() - t_sel) * 1000.0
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
        "initial_dup_excess": int(init_dup),
        "support_scores": [int(m.score) for m in support],
        "eligible": [int(i) for i in eligible],
        "kept_excess": [int(x) for x in kept_excess],
        "candidate_index": int(ci), "control_index": int(bi),
        "penalty_index": int(pi), "native_index": (int(ni) if ni is not None else None),
        "sel_retained_candidate": float(sel_retained[ci]),
        "sel_retained_control": float(sel_retained[bi]),
        "sel_retained_penalty": float(sel_retained[pi]),
        "cand": cand_pack, "ctrl": ctrl_pack, "pen": pen_pack, "nat": nat_pack,
        "spread_candidate_minus_native": float(cand_pack["spread"] - nat_pack["spread"]),
        "spread_candidate_minus_control": float(cand_pack["spread"] - ctrl_pack["spread"]),
        "retained_delta_candidate_minus_control": float(cand_pack["retained"] - ctrl_pack["retained"]),
        "retained_delta_candidate_minus_penalty": float(cand_pack["retained"] - pen_pack["retained"]),
        "switched_vs_native": bool(_move_key(support[ci]) != _move_key(native)),
        "switched_vs_control": bool(ci != bi),
        "select_ms": float(select_ms_val),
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
    lex = _lexicon()
    t0 = time.perf_counter()
    transfer = _transfer_stage()
    transfer_summary = {k: v for k, v in transfer.items() if k != "rows"}
    print(json.dumps({"stage": "transfer", **transfer_summary}, indent=2), flush=True)
    roots = []
    seed = ROOT_START
    while len(roots) < ROOTS and seed <= ROOT_MAX:
        idx = len(roots)
        plies = PREFIX_PLIES[idx % len(PREFIX_PLIES)]
        if _root_from_seed(lex, seed, plies) is not None:
            roots.append((idx, int(seed), int(plies)))
        seed += 1
    if len(roots) != ROOTS:
        raise RuntimeError(f"insufficient RECOVERY112 roots {len(roots)}")
    rows = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for f in as_completed([pool.submit(_root_task, r) for r in roots]):
            rows.append(f.result())
    rows.sort(key=lambda r: r["root_index"])
    if any(r.get("invalid") for r in rows) or len(rows) != ROOTS:
        raise RuntimeError("invalid RECOVERY112 root")
    cn = [float(r["spread_candidate_minus_native"]) for r in rows]
    cc = [float(r["spread_candidate_minus_control"]) for r in rows]
    mpd = [float(r["cand"]["mp"]) - float(r["nat"]["mp"]) for r in rows]
    retd = [float(r["retained_delta_candidate_minus_control"]) for r in rows]
    sel_ms = [float(r["select_ms"]) for r in rows]
    slow = int(sum(1 for v in sel_ms if v > 4500.0))
    sw_native = int(sum(1 for r in rows if r["switched_vs_native"]))
    tier0_pass = bool(len(rows) == ROOTS and float(statistics.fmean(sel_ms)) <= 2000.0 and slow / max(1, len(rows)) <= 0.05 and sw_native / len(rows) >= 0.01)
    tier0 = {
        "valid_roots": len(rows), "required_roots": ROOTS,
        "root_seed_min": int(roots[0][1]), "root_seed_max": int(roots[-1][1]),
        "activation_rate": 1.0, "switches_vs_native": sw_native,
        "switch_rate_vs_native": sw_native / len(rows),
        "select_ms_mean": float(statistics.fmean(sel_ms)), "select_ms_max": float(max(sel_ms)),
        "slow_roots_gt_4500ms": slow, "slow_fraction": slow / len(rows), "pass": tier0_pass,
    }
    spread_n_mean = float(statistics.fmean(cn)); spread_c_mean = float(statistics.fmean(cc)); mp_mean = float(statistics.fmean(mpd))
    spread_n_ci = _boot_ci(cn, BOOT_SEED); spread_c_ci = _boot_ci(cc, BOOT_SEED); mp_ci = _boot_ci(mpd, BOOT_SEED)
    ret_mean = float(statistics.fmean(retd)); ret_ci = _boot_ci(retd, BOOT_SEED)
    ret_q25_delta = float(np.percentile([r["cand"]["retained"] for r in rows], 25) - np.percentile([r["ctrl"]["retained"] for r in rows], 25))
    _cand_ret = float(statistics.fmean(r["cand"]["retained"] for r in rows))
    _ctrl_ret = float(statistics.fmean(r["ctrl"]["retained"] for r in rows))
    calibration = {
        "transfer": transfer_summary,
        "consecutive_candidate": _cand_ret, "consecutive_control": _ctrl_ret,
        "retained_reduction": float((_ctrl_ret - _cand_ret) / _ctrl_ret) if _ctrl_ret else 0.0,
        "retained_delta_mean": ret_mean, "retained_delta_ci95": ret_ci, "retained_q25_delta": ret_q25_delta,
        "penalty_retained": float(statistics.fmean(r["pen"]["retained"] for r in rows)),
        "native_retained": float(statistics.fmean(r["nat"]["retained"] for r in rows)),
        "sub20_note": "retained duplicate-turns over three own turns (screen-tool metric)",
    }
    MEME_SPREAD = 2.0
    if (tier0_pass and ret_mean < 0.0 and spread_n_mean >= MEME_SPREAD and spread_c_mean > 0.0
            and mp_mean > 0.0 and ret_q25_delta <= 0.0):
        decision = "promote_tier2"
    elif (not tier0_pass or ret_ci[0] > 0.0 or spread_n_ci[1] < MEME_SPREAD or spread_c_ci[1] < 0.0
            or mp_ci[1] < 0.0):
        decision = "prune_tier1_futility"
    else:
        decision = "inconclusive_stop"
    out = {
        "schema": "mitsake-recovery112-tier01/v1", "experiment": "RECOVERY-112", "tier": "Tier 0 + Tier 1",
        "decision": decision, "tier0": tier0, "calibration": calibration, "policy_roots": len(rows),
        "eval_spread_candidate": float(statistics.fmean(r["cand"]["spread"] for r in rows)),
        "eval_spread_control": float(statistics.fmean(r["ctrl"]["spread"] for r in rows)),
        "eval_spread_native": float(statistics.fmean(r["nat"]["spread"] for r in rows)),
        "delta_spread_candidate_minus_native": spread_n_mean, "delta_spread_native_ci95": spread_n_ci,
        "delta_spread_candidate_minus_control": spread_c_mean, "delta_spread_control_ci95": spread_c_ci,
        "eval_mp_candidate": float(statistics.fmean(r["cand"]["mp"] for r in rows)),
        "eval_mp_control": float(statistics.fmean(r["ctrl"]["mp"] for r in rows)),
        "eval_mp_native": float(statistics.fmean(r["nat"]["mp"] for r in rows)),
        "delta_mp_candidate_minus_native": mp_mean, "delta_mp_ci95": mp_ci,
        "retained_candidate": _cand_ret, "retained_control": _ctrl_ret,
        "retained_delta_candidate_minus_control": ret_mean, "retained_delta_ci95": ret_ci,
        "retained_q25_candidate": float(np.percentile([r["cand"]["retained"] for r in rows], 25)),
        "retained_q25_control": float(np.percentile([r["ctrl"]["retained"] for r in rows], 25)),
        "retained_q25_delta": ret_q25_delta,
        "switches_vs_control": int(sum(1 for r in rows if r["switched_vs_control"])),
        "meme_spread": MEME_SPREAD,
        "promote_rule": "Tier0 pass AND retained_delta mean < 0 AND delta_spread_native mean >= +2.0 AND delta_spread_control mean > 0 AND delta_mp_native mean > 0 AND lower_quartile_retained delta <= 0",
        "prune_rule": "Tier0 fail OR retained_delta CI lower > 0 OR delta_spread_native CI upper < +2.0 OR delta_spread_control CI upper < 0 OR delta_mp_native CI upper < 0",
        "elapsed_seconds": round(time.perf_counter() - t0, 2),
    }
    RESULT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2), flush=True)


if __name__ == "__main__":
    main()
