"""EXCLUDED/DISABLED E03 audit script — archived-seed replay is prohibited.

V01 integrity closeout: the original version instantiated
SearchAgent(seed=recorded archived panel seed) and called choose(), re-invoking
archived RNG streams. Replay-derived evidence is excluded. This script now
refuses to run. A future stored-log-only audit must never pass archived seeds
into an agent/search RNG.
"""
from __future__ import annotations
import json, math, sys, time
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
import os
TEMP = Path(os.environ.get("E03_PANEL_DIR", r"C:\Users\abdul\AppData\Local\Temp\opencode\learned_guard_panel_40"))
sys.path.insert(0, str(ROOT / "mitsake"))

import numpy as np
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.klv2_reader import ensure_rust_klv2
from scrabble_engine.board import Board
from scrabble_engine.tiles import Tile
from scrabble_engine.agents import SearchAgent
from scrabble_engine.native_bridge import _ensure_trie, native_rank_search_candidates
from scrabble_engine.evaluate import leave_value, remaining_letters, exposure_penalty
from scrabble_engine import e03_score_guard_model as M

LEX = get_cached_lexicon(str(default_lexicon_path()))
_ensure_trie(LEX)
klv2_ok = ensure_rust_klv2(LEX.name)

KW = dict(
    seed=1, candidates=6, trials=4, rollout_depth=1, rollout_depth_ms_cap=2500.0,
    exact_endgame=True, exact_endgame_tile_threshold=6, candidate_pool="equity",
    reply_eval="max_score", rollout_utility="legacy",
    reject_score_sacrifice_override=True, total_decision_deadline_ms=5000.0,
    search_decision_deadline_reserve_ms=20.0, search_cooperative_movegen_deadline=True,
    learned_score_sacrifice_guard=True,
)


def make_view(pv):
    board = Board()
    for r, row in enumerate(pv["board"]):
        for c, tok in enumerate(row):
            if tok:
                board.place(r, c, Tile(tok.upper(), tok.islower()))
    rack = tuple(Tile("?", True) if t == "?" else Tile(t, False) for t in pv["rack"])
    class V: pass
    v = V()
    v.board = board
    v.rack = rack
    v.lexicon = LEX
    v.unseen = pv["unseen"]
    v.opponent_rack_size = int(pv["opponent_rack_size"])
    v.bag_count = int(pv["bag_count"])
    v.player = int(pv["player"])
    v.scores = tuple(int(x) for x in pv["scores"])
    v.endgame_mode = pv.get("endgame_mode")
    v.consecutive_zeros = int(pv.get("consecutive_zeros", 0))
    return v


def rec_move_key(rec):
    mb = rec.get("move_before")
    if not isinstance(mb, dict):
        return None
    pl = tuple(sorted((int(p["row"]), int(p["col"]), str(p["letter"]).upper(), bool(p["is_blank"])) for p in mb.get("placements", [])))
    ex = tuple(sorted(str(t) for t in mb.get("exchange", [])))
    return (mb.get("kind"), pl, ex, int(mb.get("score", 0)))


def move_key(move):
    pl = tuple(sorted((int(p.row), int(p.col), str(p.letter).upper(), bool(p.is_blank)) for p in move.placements))
    ex = tuple(sorted("?" if t.is_blank else str(t.letter) for t in move.exchange))
    return (move.kind, pl, ex, int(move.score))


def leave_details(view, move):
    tokens = remaining_letters(view.rack, move.placements)
    value = leave_value(tokens, lexicon_name=view.lexicon.name)
    vowels = sum(1 for t in tokens if t in "AEIOU?")
    return tokens, value, vowels


def features_live(view, moves, estimates, best_idx):
    challenger = moves[best_idx]
    equity_top = moves[0]
    tok_c, leave_c, vowels_c = leave_details(view, challenger)
    tok_t, leave_t, vowels_t = leave_details(view, equity_top)
    bag = int(view.bag_count)
    margin = int(view.scores[view.player] - view.scores[1 - view.player])
    return [
        float(equity_top.score - challenger.score),
        float(leave_c - leave_t),
        float(float(estimates[best_idx][1]) - float(estimates[0][1])),
        float(len(challenger.placements) - len(equity_top.placements)),
        1.0 if (challenger.score >= 50 or len(challenger.placements) == 7) else 0.0,
        bag / 75.0,
        margin / 100.0,
        float(view.opponent_rack_size) / 7.0,
        float(exposure_penalty(view.board, challenger.placements) - exposure_penalty(view.board, equity_top.placements)),
        float(len(tok_c) - len(tok_t)),
        (float(vowels_c) / len(tok_c) if tok_c else 0.5) - (float(vowels_t) / len(tok_t) if tok_t else 0.5),
        1.0 if "?" in tok_c else 0.0,
    ], challenger, equity_top


def read_chunk(arm, base_seed):
    path = TEMP / f"{arm}_{base_seed:09d}_8_turns.jsonl"
    games = defaultdict(list)
    all_records = defaultdict(list)
    for line in path.open(encoding="utf-8"):
        d = json.loads(line)
        key = (int(d.get("seed", -1)), int(d.get("game_index", -1)))
        all_records[key].append(d)
        if d.get("event_type") == "completed_decision":
            games[key].append(d)
    return games, all_records


def replay_candidate(seed, recs, chunk_base):
    raise RuntimeError(
        "DISABLED: archived panel seeds must not enter SearchAgent RNG; "
        "replay-derived evidence is excluded under V01 integrity closeout"
    )
    search_recs = [
        r for r in recs
        if r.get("event_type") == "completed_decision"
        and r.get("player") == r.get("search_seat")
        and r.get("public_view_before")
    ]
    agent = SearchAgent(**{**KW, "seed": seed})
    out = []
    for rec in search_recs:
        view = make_view(rec["public_view_before"])
        t0 = time.perf_counter()
        move = agent.choose(view)
        wall_ms = (time.perf_counter() - t0) * 1000.0
        stats = agent.last_stats
        rk = rec_move_key(rec)
        mk = move_key(move)
        rec_pl = rk[1] if rk else None
        rep_pl = mk[1]
        matched = (rk is not None and rec_pl == rep_pl and rk[3] == mk[3] and rk[0] == mk[0])
        row = {
            "chunk_base": chunk_base,
            "seed": seed,
            "game_index": int(rec.get("game_index")),
            "turn_index": int(rec.get("turn_index")),
            "player": int(rec.get("player")),
            "bag_before": int(rec.get("bag_count_before")),
            "scores_before": rec.get("scores_before"),
            "recorded_score": rec.get("move_score"),
            "recorded_notation": rec.get("move_notation"),
            "replay_score": int(move.score),
            "replay_kind": move.kind,
            "replay_wall_ms": wall_ms,
            "move_matched": matched,
            "disagreement": bool(stats.learned_guard_disagreement),
            "override": bool(stats.learned_guard_override),
            "fallback": bool(stats.learned_guard_fallback),
            "prob": float(stats.learned_guard_probability),
            "preexisting_equity_top_differs": bool(move_key(move) != (rk or ())),
        }
        if stats.learned_guard_disagreement:
            moves = list(native_rank_search_candidates(view, candidates=6, candidate_pool="equity"))
            est = list(agent.last_native_rollout_candidate_estimates or [])
            best_i = 0
            best_v = -1e18
            for i, (_, val) in enumerate(est):
                if float(val) > best_v:
                    best_v = float(val); best_i = i
            feats, challenger, top = features_live(view, moves, est, best_i)
            p2, ov2 = M.predict_positive(feats)
            row.update({
                "features": feats,
                "prob_recomputed": float(p2),
                "override_recomputed": bool(ov2),
                "prob_replay_diff": abs(float(p2) - float(stats.learned_guard_probability)),
                "challenger_key": list(map(list, move_key(challenger)[1])),
                "equity_top_key": list(map(list, move_key(top)[1])),
                "challenger_score": int(challenger.score),
                "equity_top_score": int(top.score),
                "score_gap": int(top.score - challenger.score),
                "challenger_mean": float(est[best_i][1]),
                "equity_top_mean": float(est[0][1]),
                "base_mean_gap": float(float(est[best_i][1]) - float(est[0][1])),
                "margin": int(view.scores[view.player] - view.scores[1 - view.player]),
                "opp_size": int(view.opponent_rack_size),
                "recorded_matches_override_target": (
                    matched and tuple(tuple(x) for x in move_key(challenger)[1]) == (rk[1] if rk else None)
                    if stats.learned_guard_override else None
                ),
            })
        out.append(row)
    return out


def main():
    t_all = time.time()
    base_seeds = [998000001, 998000009, 998000017, 998000025, 998000033]
    chunk_games = {}
    chunk_records = {}
    for base in base_seeds:
        cg, cr = read_chunk("candidate", base)
        ctrl_g, ctrl_r = read_chunk("control", base)
        # each file covers 8 seeds
        for k in cg:
            chunk_games[(base, k)] = cg[k]
        chunk_records[(base, "candidate")] = cr
        chunk_records[(base, "control")] = ctrl_r
        chunk_records[(base, "control_games")] = ctrl_g

    replay_rows = []
    for base in base_seeds:
        keys = sorted({k for (b, k) in chunk_games if b == base})
        for key in keys:
            seed, gi = key
            rows = replay_candidate(seed, chunk_games[(base, key)], base)
            replay_rows.extend(rows)
        print(json.dumps({"replayed_chunk": base, "games": len(keys), "rows": len(replay_rows), "elapsed_s": round(time.time()-t_all,1)}), flush=True)

    # ---- Aggregate reconciliation ----
    # load panel jsons and summary
    panel_docs = {}
    for base in base_seeds:
        for arm in ("candidate", "control"):
            p = TEMP / f"{arm}_{base:09d}_8_panel.json"
            panel_docs[(base, arm)] = json.loads(p.read_text(encoding="utf-8"))
    summary_doc = json.loads((TEMP / "summary.json").read_text(encoding="utf-8"))
    summary = summary_doc["summary"]

    # reconcile terminal turns vs panel games_detail
    terminal = {}
    mismatches = []
    for base in base_seeds:
        for arm in ("candidate", "control"):
            pd = panel_docs[(base, arm)]
            for gd in pd["games_detail"]:
                gi = int(gd["index"])
                seed = int(gd["seed"])
                recs = [r for r in chunk_records[(base, arm if arm == "candidate" else "control")].get((seed, gi), [])
                        if r.get("event_type") == "completed_decision"]
                recs.sort(key=lambda r: int(r.get("turn_index", 0)))
                last = recs[-1] if recs else None
                if last:
                    scores_after = last.get("scores_after")
                    if isinstance(scores_after, dict):
                        s0, s1 = int(scores_after.get("0", scores_after.get(0))), int(scores_after.get("1", scores_after.get(1)))
                    else:
                        s0, s1 = int(scores_after[0]), int(scores_after[1])
                    search_seat = int(gd.get("agent_a_starts")) if False else None
                    # derive search side from game detail scores/spread
                    # pair game_index even -> search seat 0, odd -> seat 1
                    seat = int(last.get("search_seat", gi % 2))
                    spread_turn = (s0 - s1) if seat == 0 else (s1 - s0)
                    if spread_turn != int(gd["spread_search"]):
                        mismatches.append({"base": base, "arm": arm, "index": gi, "turn_spread": spread_turn, "panel_spread": gd["spread_search"]})
                    terminal[(base, arm, gi)] = {
                        "seed": seed, "spread": int(gd["spread_search"]),
                        "scores": tuple(gd["scores"]) if isinstance(gd.get("scores"), list) else tuple(gd["scores"].values()),
                        "searched_decisions": len(recs),
                        "learned_disagreements_panel": int(gd.get("learned_guard_disagreements", 0)),
                        "learned_overrides_panel": int(gd.get("learned_guard_overrides", 0)),
                        "learned_fallbacks_panel": int(gd.get("learned_guard_fallbacks", 0)),
                    }

    # recompute per-game learned counts from replay
    replay_by_game = defaultdict(list)
    for r in replay_rows:
        replay_by_game[(r["chunk_base"], r["game_index"])].append(r)
    learned_replay_mismatch = []
    total_dec = total_dis = total_ov = total_fb = 0
    for r in replay_rows:
        total_dec += 1
        total_dis += int(r["disagreement"])
        total_ov += int(r["override"])
        total_fb += int(r["fallback"])
    # compare per game to panel detail
    for base in base_seeds:
        pd = panel_docs[(base, "candidate")]
        for gd in pd["games_detail"]:
            gi = int(gd["index"])
            rows = replay_by_game.get((base, gi), [])
            d = sum(int(r["disagreement"]) for r in rows)
            o = sum(int(r["override"]) for r in rows)
            f = sum(int(r["fallback"]) for r in rows)
            if (d, o, f) != (int(gd.get("learned_guard_disagreements", 0)),
                             int(gd.get("learned_guard_overrides", 0)),
                             int(gd.get("learned_guard_fallbacks", 0))):
                learned_replay_mismatch.append({"base": base, "index": gi, "replay": [d, o, f],
                    "panel": [int(gd.get("learned_guard_disagreements", 0)), int(gd.get("learned_guard_overrides", 0)), int(gd.get("learned_guard_fallbacks", 0))]})

    # move match rate
    move_mismatches = [r for r in replay_rows if not r["move_matched"]]
    prob_mismatch = [r for r in replay_rows if r["disagreement"] and abs(r.get("prob_replay_diff", 0.0)) > 1e-9]
    override_target_mismatch = [r for r in replay_rows if r.get("override") and r.get("recorded_matches_override_target") is False]

    # summary rows are per cluster seed (40 rows)
    top_rows = summary_doc.get("rows", [])
    # each chunk panel detail
    pair_game_lookup = {}
    for base in base_seeds:
        for gi_local in range(16):
            gi_global = (base - 998000001) + gi_local
            # game index local 0..15; cluster seed offset base+gi_local//2
            cluster_seed = base + gi_local // 2
            seat_swap_game_index = gi_local
            pair_game_lookup[(cluster_seed, gi_local % 2)] = (base, gi_local)

    # build cluster rows from terminal panel detail using local index
    cluster_rows = defaultdict(dict)
    for base in base_seeds:
        for arm in ("candidate", "control"):
            pd = panel_docs[(base, arm)]
            for gd in pd["games_detail"]:
                cluster_seed = int(pd["seed"]) + int(gd["index"]) // 2
                cluster_rows[(cluster_seed, arm)][int(gd["index"])] = gd
    recomputed_clusters = []
    for cluster_seed in sorted({k[0] for k in cluster_rows}):
        ctrl_g = cluster_rows[(cluster_seed, "control")]
        cand_g = cluster_rows[(cluster_seed, "candidate")]
        def mp_of(g):
            sp = int(g["spread_search"])
            return 1.0 if sp > 0 else (0.5 if sp == 0 else 0.0)
        def sp_of(g):
            return int(g["spread_search"])
        ctrl_mp = float(np.mean([mp_of(ctrl_g[i]) for i in sorted(ctrl_g)]))
        cand_mp = float(np.mean([mp_of(cand_g[i]) for i in sorted(cand_g)]))
        ctrl_sp = float(np.mean([sp_of(ctrl_g[i]) for i in sorted(ctrl_g)]))
        cand_sp = float(np.mean([sp_of(cand_g[i]) for i in sorted(cand_g)]))
        recomputed_clusters.append({
            "seed": cluster_seed,
            "ctrl_mp": ctrl_mp, "cand_mp": cand_mp, "dmp": cand_mp - ctrl_mp,
            "ctrl_sp": ctrl_sp, "cand_sp": cand_sp, "dsp": cand_sp - ctrl_sp,
            "games": len(ctrl_g) + len(cand_g),
        })
    cluster_dmp = np.array([r["dmp"] for r in recomputed_clusters])
    cluster_dsp = np.array([r["dsp"] for r in recomputed_clusters])
    dmp_mean = float(cluster_dmp.mean()); dmp_sd = float(cluster_dmp.std(ddof=1)); dmp_se = float(dmp_sd / math.sqrt(len(cluster_dmp)))
    rng = np.random.default_rng(20261228)
    boot = rng.choice(cluster_dmp, size=(20000, len(cluster_dmp)), replace=True).mean(axis=1)
    ci = [float(np.quantile(boot, 0.025)), float(np.quantile(boot, 0.975))]
    # compare to summary rows dmp
    row_diffs = []
    for row in top_rows:
        cs = int(row["seed"])
        match = next((r for r in recomputed_clusters if r["seed"] == cs), None)
        if match:
            for f in ("ctrl_mp", "cand_mp", "dmp", "ctrl_sp", "cand_sp", "dsp"):
                if abs(float(row[f]) - float(match[f])) > 1e-9:
                    row_diffs.append({"seed": cs, "field": f, "artifact": row[f], "recomputed": match[f]})

    # ---- first divergence reconciliation ----
    def move_seq(recs):
        out = []
        for r in recs:
            if r.get("event_type") != "completed_decision":
                continue
            mb = r.get("move_before")
            out.append((int(r.get("turn_index", 0)), int(r.get("player", -1)), r.get("move_kind"),
                        r.get("move_notation"), int(r.get("move_score", 0)), r.get("move_before")))
        return out

    div_summary = []
    unchanged_games = []
    divergence_records = []
    for base in base_seeds:
        cand_recs_by_game = defaultdict(list)
        ctrl_recs_by_game = defaultdict(list)
        for (seed_k, gi_k), recs in chunk_records[(base, "candidate")].items():
            cand_recs_by_game[gi_k].extend(recs)
        for (seed_k, gi_k), recs in chunk_records[(base, "control_games")].items():
            ctrl_recs_by_game[gi_k].extend(recs)
        for gi in sorted(cand_recs_by_game):
            cs = move_seq(sorted(cand_recs_by_game[gi], key=lambda r: int(r.get("turn_index", 0))))
            ks = move_seq(sorted(ctrl_recs_by_game.get(gi, []), key=lambda r: int(r.get("turn_index", 0))))
            first = None
            for idx in range(min(len(cs), len(ks))):
                # compare actor and move identity (placements/score)
                c = cs[idx]; k = ks[idx]
                cb = c[5].get("placements") if isinstance(c[5], dict) else None
                kb = k[5].get("placements") if isinstance(k[5], dict) else None
                if (c[0], c[1], c[2], c[3], c[4], json.dumps(cb, sort_keys=True)) != (k[0], k[1], k[2], k[3], k[4], json.dumps(kb, sort_keys=True)):
                    first = (idx, c, k)
                    break
            if first is None and len(cs) == len(ks):
                unchanged_games.append({"base": base, "game_index": gi, "decisions": len(cs),
                    "cand_overrides_panel": int(panel_docs[(base, "candidate")]["games_detail"][gi].get("learned_guard_overrides", 0)),
                    "cand_disagreements_panel": int(panel_docs[(base, "candidate")]["games_detail"][gi].get("learned_guard_disagreements", 0))})
            elif first is not None:
                idx, c, k = first
                # find bag_from turn record at that index
                rec_c = sorted(cand_recs_by_game[gi], key=lambda r: int(r.get("turn_index", 0)))[idx]
                rec_k = sorted(ctrl_recs_by_game[gi], key=lambda r: int(r.get("turn_index", 0)))[idx]
                actor_is_search = (c[1] == rec_c.get("search_seat") and k[1] == rec_k.get("search_seat"))
                bag_c = int(rec_c.get("bag_count_before", -1)); bag_k = int(rec_k.get("bag_count_before", -1))
                # replay row at this turn/game
                rr = next((r for r in replay_by_game.get((base, gi), []) if r["turn_index"] == c[0]), None)
                divergence_records.append({
                    "base": base, "game_index": gi, "turn_index": c[0],
                    "actor_player": c[1], "search_seat": rec_c.get("search_seat"),
                    "actor_is_search": bool(actor_is_search),
                    "bag_before": bag_c, "bag_control": bag_k,
                    "cand_move": c[3], "cand_score": c[4], "ctrl_move": k[3], "ctrl_score": k[4],
                    "score_delta_cand_minus_ctrl": c[4] - k[4],
                    "replay_override": bool(rr["override"]) if rr else None,
                    "replay_disagreement": bool(rr["disagreement"]) if rr else None,
                    "replay_prob": rr["prob"] if rr else None,
                    "replay_score_gap": rr.get("score_gap") if rr else None,
                    "replay_match": bool(rr["move_matched"]) if rr else None,
                })
    # unchanged games with overrides
    unchanged_with_override = [g for g in unchanged_games if g["cand_overrides_panel"] > 0 or g["cand_disagreements_panel"] > 0]

    # ---- live support / phase / conceded score ----
    dis_rows = [r for r in replay_rows if r["disagreement"]]
    ov_rows = [r for r in replay_rows if r["override"]]
    def stats_of(vals):
        a = np.array(vals, dtype=float)
        return {"n": int(len(a)), "mean": float(a.mean()), "std": float(a.std(ddof=1)) if len(a) > 1 else 0.0,
                "min": float(a.min()), "p10": float(np.quantile(a, .1)), "median": float(np.median(a)), "p90": float(np.quantile(a, .9)), "max": float(a.max())}
    train_mean = np.array(M.FEATURE_MEAN); train_std = np.array(M.FEATURE_STD)
    live_X = np.array([r["features"] for r in dis_rows], dtype=float)
    live_Xov = np.array([r["features"] for r in ov_rows], dtype=float)
    feature_audit = []
    for i, name in enumerate(M.FEATURE_NAMES):
        col = live_X[:, i]
        feature_audit.append({
            "feature": name,
            "train_mean": float(train_mean[i]), "train_std": float(train_std[i]),
            "live_disagree_mean": float(col.mean()), "live_disagree_std": float(col.std(ddof=1)),
            "live_override_mean": float(live_Xov[:, i].mean()),
            "live_overrides_above_train_p95": int((col > np.quantile(live_X[:, i], .95)).sum()) if False else None,
            "z_shift_of_live_mean_vs_train": float((col.mean() - train_mean[i]) / train_std[i]) if train_std[i] > 1e-12 else None,
            "live_disagree_min": float(col.min()), "live_disagree_max": float(col.max()),
            "live_disagree_p10": float(np.quantile(col, .1)), "live_disagree_p90": float(np.quantile(col, .9)),
            "implicit_live_scale_mean": float(col.mean()) if name != "bag_frac" else float(col.mean() * 75.0),
            "implicit_train_scale_mean": float(train_mean[i] * 75.0) if name == "bag_frac" else (float(train_mean[i] * 100.0) if name == "margin_frac" else (float(train_mean[i] * 7.0) if name == "opp_frac" else float(train_mean[i]))),
        })
    # support overlap: bags in live vs training range implied by mean +/- 3 std
    train_bag_mean = train_mean[5] * 75.0; train_bag_sd = train_std[5] * 75.0
    live_bags = np.array([r["bag_before"] for r in dis_rows], dtype=float)
    ov_bags = np.array([r["bag_before"] for r in ov_rows], dtype=float)
    all_bags = np.array([r["bag_before"] for r in replay_rows], dtype=float)
    support = {
        "train_bag_equiv_mean": float(train_bag_mean),
        "train_bag_equiv_sd": float(train_bag_sd),
        "train_bag_mean_minus_3sd": float(train_bag_mean - 3 * train_bag_sd),
        "train_bag_mean_plus_3sd": float(train_bag_mean + 3 * train_bag_sd),
        "live_disagreement_bags": stats_of(live_bags),
        "live_override_bags": stats_of(ov_bags),
        "all_candidate_decisions_bags": stats_of(all_bags),
        "live_disagreements_inside_train_pm3sd": int(((live_bags >= train_bag_mean - 3 * train_bag_sd) & (live_bags <= train_bag_mean + 3 * train_bag_sd)).sum()),
        "live_disagreements_below_train_minus_3sd": int((live_bags < train_bag_mean - 3 * train_bag_sd).sum()),
        "live_overrides_inside_train_pm3sd": int(((ov_bags >= train_bag_mean - 3 * train_bag_sd) & (ov_bags <= train_bag_mean + 3 * train_bag_sd)).sum()),
        "live_overrides_below_train_minus_3sd": int((ov_bags < train_bag_mean - 3 * train_bag_sd).sum()),
    }
    # phase bins
    def phase_of(bag):
        if bag >= 60: return "early_bag_60_75"
        if bag >= 40: return "mid_bag_40_59"
        return "late_mid_bag_20_39"
    phase_rows = []
    for ph in ("early_bag_60_75", "mid_bag_40_59", "late_mid_bag_20_39"):
        decs = [r for r in replay_rows if r["bag_before"] >= 20 and phase_of(r["bag_before"]) == ph]
        dp = [r for r in decs if r["disagreement"]]
        op = [r for r in dp if r["override"]]
        phase_rows.append({
            "phase": ph, "decisions": len(decs), "disagreements": len(dp), "overrides": len(op),
            "override_rate_given_disagreement": (len(op) / len(dp)) if dp else None,
            "override_rate_all_decisions": (len(op) / len(decs)) if decs else None,
            "mean_score_gap_disagreement": float(np.mean([r["score_gap"] for r in dp])) if dp else None,
            "mean_score_gap_override": float(np.mean([r["score_gap"] for r in op])) if op else None,
            "mean_prob_disagreement": float(np.mean([r["prob"] for r in dp])) if dp else None,
        })
    # raw score conceded
    conceded_all = [r["score_gap"] for r in dis_rows]
    conceded_ov = [r["score_gap"] for r in ov_rows]
    over_conv = {
        "disagreements": len(dis_rows), "overrides": len(ov_rows),
        "override_rate_given_disagreement": len(ov_rows) / len(dis_rows) if dis_rows else None,
        "override_rate_all_candidate_decisions": len(ov_rows) / len(replay_rows) if replay_rows else None,
        "decisions_bag_ge_20": int((all_bags >= 20).sum()),
        "disagreements_bag_ge_20": int((live_bags >= 20).sum()),
        "score_conceded_disagreements": stats_of(conceded_all),
        "score_conceded_overrides": stats_of(conceded_ov),
        "total_score_conceded_overrides": int(sum(conceded_ov)),
        "score_conceded_total_if_all_overridden": int(sum(conceded_all)),
        "prob_disagreements": stats_of([r["prob"] for r in dis_rows]),
        "prob_overrides": stats_of([r["prob"] for r in ov_rows]),
        "mean_prob_override": float(np.mean([r["prob"] for r in ov_rows])) if ov_rows else None,
        "mean_prob_kept": float(np.mean([r["prob"] for r in [x for x in dis_rows if not x["override"]]])) if any(not x["override"] for x in dis_rows) else None,
    }
    # validate threshold behavior and model module vs fit json
    fit_json = json.loads((ROOT / "docs/research/discovery/E03_GUARD_MODEL_FIT_2026-12-28.json").read_text())
    model_consistency = {
        "fit_json_threshold": fit_json.get("threshold"),
        "module_threshold": M.THRESHOLD,
        "threshold_matches_fit_artifact": fit_json.get("threshold") == M.THRESHOLD,
        "fit_json_holdout_metrics_at_0.5": fit_json["holdout"]["metrics"],
        "feature_names_match": list(M.FEATURE_NAMES) == fit_json["feature_names"],
        "mean_match": max(abs(a - b) for a, b in zip(M.FEATURE_MEAN, fit_json["feature_mean"])),
        "std_match": max(abs(a - b) for a, b in zip(M.FEATURE_STD, fit_json["feature_std"])),
        "weights_match": max(abs(a - b) for a, b in zip(M.WEIGHTS_STANDARDIZED, fit_json["weights_standardized"])),
        "bias_match": abs(M.BIAS_STANDARDIZED - fit_json["bias_standardized"]),
        "module_docstring_claims_holdout_threshold": "0.35" in (ROOT / "mitsake/scrabble_engine/e03_score_guard_model.py").read_text(),
    }
    # panel config parity
    def scalar_cfg(pd):
        out = {}
        for k, v in pd.items():
            if k.startswith("search_") or k in ("candidates", "trials", "seat_swap_pairs", "preserve_agent_racks", "siu_movetime_ms", "protocol", "lexicon"):
                if isinstance(v, (str, int, float, bool, type(None))):
                    out[k] = v
        return out
    cfg_diffs = []
    for base in base_seeds:
        c = scalar_cfg(panel_docs[(base, "control")])
        t = scalar_cfg(panel_docs[(base, "candidate")])
        for k in sorted(set(c) | set(t)):
            if c.get(k) != t.get(k):
                cfg_diffs.append({"base": base, "key": k, "control": c.get(k), "candidate": t.get(k)})
    # summary vs recomputation scalar checks
    recomputed_summary = {
        "clusters": len(recomputed_clusters),
        "ctrl_mp_mean": float(np.mean([r["ctrl_mp"] for r in recomputed_clusters])),
        "cand_mp_mean": float(np.mean([r["cand_mp"] for r in recomputed_clusters])),
        "delta_mp_mean": dmp_mean,
        "delta_mp_cluster_sd": dmp_sd,
        "delta_mp_se": dmp_se,
        "delta_mp_ci95": ci,
        "ctrl_spread_mean": float(np.mean([r["ctrl_sp"] for r in recomputed_clusters])),
        "cand_spread_mean": float(np.mean([r["cand_sp"] for r in recomputed_clusters])),
        "delta_spread_mean": float(np.mean([r["dsp"] for r in recomputed_clusters])),
        "total_spread_delta_80_games": float(np.sum([r["dsp"] for r in recomputed_clusters]) * 2),
        "total_game_wins_ctrl": int(sum(1 for r in recomputed_clusters for g in [])) if False else None,
    }
    # count wins/losses/draws across 80 games per arm from clusters
    for arm in ("control", "candidate"):
        w = d = l = 0
        sp = []
        for base in base_seeds:
            pd = panel_docs[(base, arm)]
            for gd in pd["games_detail"]:
                s = int(gd["spread_search"])
                sp.append(s)
                if s > 0: w += 1
                elif s == 0: d += 1
                else: l += 1
        recomputed_summary[f"{arm}_w_d_l"] = [w, d, l]
        recomputed_summary[f"{arm}_mean_spread_games"] = float(np.mean(sp))
        recomputed_summary[f"{arm}_total_spread_games"] = int(sum(sp))
    recomputed_summary["artifact_summary_subset"] = {k: summary.get(k) for k in (
        "pairs", "ctrl_mp_mean", "cand_mp_mean", "delta_mp_mean", "delta_mp_ci95",
        "delta_spread_mean", "ctrl_spread_mean", "cand_spread_mean",
        "cand_guard_disagreements_total", "cand_guard_overrides_total", "cand_guard_fallbacks_total",
        "cand_decisions_total", "ctrl_decisions_total", "max_overrun_ms")}

    out = {
        "schema": "mitsake-e03-transfer-audit/v1",
        "klv2_loaded": klv2_ok,
        "lexicon": LEX.name,
        "replay": {
            "decisions": total_dec, "disagreements": total_dis, "overrides": total_ov, "fallbacks": total_fb,
            "move_matched": total_dec - len(move_mismatches),
            "move_mismatches": len(move_mismatches),
            "move_mismatch_examples": move_mismatches[:5],
            "prob_recompute_mismatches": len(prob_mismatch),
            "override_target_mismatches": len(override_target_mismatch),
            "per_game_guard_count_mismatches": learned_replay_mismatch,
            "recorded_decision_coverage": sum(1 for r in replay_rows if r["recorded_score"] is not None),
            "recorded_scores_not_matching_replay": sum(1 for r in replay_rows if r["recorded_score"] is not None and int(r["recorded_score"]) != int(r["replay_score"])),
        },
        "panel_reconciliation": {
            "terminal_turn_vs_panel_spread_mismatches": mismatches,
            "summary_vs_recomputed_cluster_rows_mismatches": row_diffs,
            "recomputed": recomputed_summary,
            "config_differences_control_vs_candidate": cfg_diffs,
        },
        "first_divergence": {
            "n_games": 80,
            "n_unchanged_games": len(unchanged_games),
            "unchanged_games_with_guard_activity": unchanged_with_override[:10],
            "unchanged_games_with_guard_activity_count": len(unchanged_with_override),
            "n_divergent_games": len(divergence_records),
            "divergences_search_actor": sum(1 for r in divergence_records if r["actor_is_search"]),
            "divergences_bag_ge_20": sum(1 for r in divergence_records if r["bag_before"] >= 20),
            "divergences_candidate_conceded_score": sum(1 for r in divergence_records if r["score_delta_cand_minus_ctrl"] < 0),
            "divergences_replay_override": sum(1 for r in divergence_records if r["replay_override"] is True),
            "divergences_replay_disagreement": sum(1 for r in divergence_records if r["replay_disagreement"] is True),
            "divergences_replay_match": sum(1 for r in divergence_records if r["replay_match"] is True),
            "mismatch_examples": [r for r in divergence_records if not (r["actor_is_search"] and r["bag_before"] >= 20 and r["score_delta_cand_minus_ctrl"] < 0 and r["replay_override"] is True)][:10],
            "records": divergence_records,
        },
        "live_support": {
            "feature_audit": feature_audit,
            "support": support,
            "phase_rows": phase_rows,
            "conversion": over_conv,
        },
        "model_consistency": model_consistency,
        "fit_artifact_holdout": fit_json["holdout"],
        "fit_artifact_train": fit_json["fit"],
    }
    out_path = ROOT / "docs/research/discovery/E03_TRANSFER_AUDIT_2026-12-28.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "out": str(out_path),
        "elapsed_s": round(time.time() - t_all, 1),
        "replay": out["replay"] | {"move_mismatch_examples": None},
        "panel": out["panel_reconciliation"] | {"terminal_turn_vs_panel_spread_mismatches": len(mismatches), "summary_vs_recomputed_cluster_rows_mismatches": len(row_diffs)},
        "first_divergence": {k: v for k, v in out["first_divergence"].items() if k not in ("records",)},
        "support": support,
        "phase_rows": phase_rows,
        "conversion": over_conv,
    }, indent=2), flush=True)


if __name__ == "__main__":
    raise SystemExit(
        "DISABLED: this replay script passed archived panel seeds into "
        "SearchAgent RNG. Replay-derived evidence is excluded; do not rerun. "
        "Use stored panel/log artifacts only."
    )
