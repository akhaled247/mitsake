#!/usr/bin/env python3
"""Reproduce the M-309 live Mitsake-vs-Macondo forensic audit.

Only validated live panel JSON + turn telemetry are inputs. Replay traces are
deliberately excluded. Outputs go to AI_Vault/experiments/M-309_live_audit/.
Uses only the Python standard library.
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VAULT = ROOT / "ai-vault-scrabble" / "AI_Vault" / "experiments"
OUT = VAULT / "M-309_live_audit"
SOURCES = [
    ("EX-263", "bench-external/EX-263_live_telemetry_20265486_5games.json",
     "traces/EX-263_live_telemetry_20265486.jsonl"),
    ("EX-264", "bench-external/EX-264_live_reply_exposure_20265491_20games.json",
     "traces/EX-264_live_reply_exposure_20265491.jsonl"),
]


def pct(xs, p):
    if not xs:
        return None
    ys = sorted(xs)
    at = (len(ys) - 1) * p
    lo = int(at)
    hi = min(lo + 1, len(ys) - 1)
    return round(ys[lo] + (ys[hi] - ys[lo]) * (at - lo), 3)


def mean(xs):
    return round(statistics.mean(xs), 3) if xs else None


def phase(bag):
    if bag > 60:
        return "opening"
    if bag > 14:
        return "midgame"
    return "late"


def bag_bin(bag):
    if bag > 60:
        return "61+"
    if bag > 30:
        return "31-60"
    if bag > 14:
        return "15-30"
    return "0-14"


def margin_bin(spread):
    if spread <= -100: return "<=-100"
    if spread < -50: return "-99..-51"
    if spread < 0: return "-50..-1"
    if spread == 0: return "0"
    if spread < 50: return "1..49"
    if spread < 100: return "50..99"
    return "100+"


def bootstrap_game_ci(values, reps=10000, seed=309):
    """Percentile CI resampling independent games, never individual turns."""
    if len(values) < 2:
        return [None, None]
    rng = random.Random(seed)
    draws = []
    for _ in range(reps):
        sample = [values[rng.randrange(len(values))] for _ in values]
        draws.append(statistics.mean(sample))
    return [pct(draws, .025), pct(draws, .975)]


def wilson_ci(successes, n, z=1.96):
    if not n:
        return [None, None]
    p = successes / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n)) / den
    half = z * ((p*(1-p)/n + z*z/(4*n*n)) ** .5) / den
    return [round(center-half, 4), round(center+half, 4)]


def load_source(experiment, panel_rel, trace_rel, *, allow_search_rack=False):
    panel_path = Path(panel_rel) if Path(panel_rel).is_absolute() else VAULT / panel_rel
    trace_path = Path(trace_rel) if Path(trace_rel).is_absolute() else VAULT / trace_rel
    panel = json.loads(panel_path.read_text(encoding="utf-8"))
    raw = [json.loads(line) for line in trace_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = [r for r in raw if r.get("experiment_id") == experiment]
    reasons = defaultdict(list)
    grouped = defaultdict(list)
    for r in rows:
        grouped[(r.get("seed"), r.get("game_index"))].append(r)
    detail_by_seed = {g["seed"]: g for g in panel.get("games_detail", [])}
    valid = {}
    for key, game_rows in grouped.items():
        seed, game_index = key
        why = []
        game_rows.sort(key=lambda r: r.get("turn_index", -1))
        if seed not in detail_by_seed:
            why.append("no matching panel games_detail row")
        if not game_rows:
            why.append("no trace turns")
        for i, r in enumerate(game_rows):
            allowed_rack_key = allow_search_rack and k_is_valid_search_rack(r)
            forbidden = [k for k in r if ("rack" in k.lower() and not k.startswith("rack_sizes_") and not (k == "acting_rack_before" and allowed_rack_key)) or ("bag" in k.lower() and k not in ("bag_count_before", "bag_count_after")) or "hidden" in k.lower() or "unseen_tiles" in k.lower()]
            if forbidden:
                why.append(f"hidden-information fields present at turn {i}: {forbidden}")
                break
            if allow_search_rack and r.get("agent_id") == "search" and "acting_rack_before" not in r:
                why.append(f"acting Mitsake rack missing at search turn {i}")
                break
            if r.get("turn_index") != i:
                why.append(f"turn index gap/duplicate at local row {i}")
                break
            if r.get("game_index") != game_index or r.get("seed") != seed:
                why.append("game identity changes within trace")
                break
            if r.get("search_seat") not in (0, 1) or r.get("player") not in (0, 1):
                why.append("invalid seat/player")
                break
            expected_agent = "search" if r["player"] == r["search_seat"] else "macondo-simming"
            if r.get("agent_id") != expected_agent:
                why.append(f"seat/agent mismatch at turn {i}")
                break
            if i and r["player"] != 1 - game_rows[i - 1]["player"]:
                why.append(f"turn order mismatch at turn {i}")
                break
            if len(r.get("board_before", [])) != 15 or len(r.get("board_after", [])) != 15 or any(len(x) != 15 for x in r["board_before"] + r["board_after"]):
                why.append(f"non-15x15 board at turn {i}")
                break
            if i:
                prev = game_rows[i - 1]
                if r["scores_before"] != prev["scores_after"] or r["board_before"] != prev["board_after"] or r["bag_count_before"] != prev["bag_count_after"]:
                    why.append(f"state discontinuity at turn {i}")
                    break
            delta = [r["scores_after"][j] - r["scores_before"][j] for j in (0, 1)]
            if not r.get("game_over") and (delta[r["player"]] != r.get("move_score") or delta[1-r["player"]] != 0):
                why.append(f"score/move delta mismatch at turn {i}")
                break
            if r.get("spread_search_before") != r["scores_before"][r["search_seat"]] - r["scores_before"][1-r["search_seat"]]:
                why.append(f"spread-before mismatch at turn {i}")
                break
            if r.get("spread_search_after") != r["scores_after"][r["search_seat"]] - r["scores_after"][1-r["search_seat"]]:
                why.append(f"spread-after mismatch at turn {i}")
                break
        if not why:
            last = game_rows[-1]
            if not last.get("game_over"):
                why.append("missing terminal event")
            detail = detail_by_seed.get(seed)
            if detail:
                if list(detail.get("scores", [])) != list(last["scores_after"]):
                    why.append("terminal score mismatch with panel JSON")
                if detail.get("spread_search") != last["spread_search_after"]:
                    why.append("terminal spread mismatch with panel JSON")
                if detail.get("truncated"):
                    why.append("panel game marked truncated")
        if why:
            reasons[experiment].append({"seed": seed, "game_index": game_index, "reasons": why})
        else:
            valid[key] = game_rows
    # Missing panel games are exclusions too.
    for seed in detail_by_seed:
        if not any(k[0] == seed for k in grouped):
            reasons[experiment].append({"seed": seed, "game_index": None, "reasons": ["missing live trace"]})
    return panel, valid, reasons[experiment], len(raw)


def k_is_valid_search_rack(row):
    """Only the acting engine's own live rack is admissible in M-310 traces."""
    rack = row.get("acting_rack_before")
    if row.get("agent_id") != "search" or not isinstance(rack, str):
        return False
    sizes = row.get("rack_sizes_before", [])
    seat = row.get("search_seat")
    if seat not in (0, 1) or len(sizes) != 2 or len(rack) != sizes[seat]:
        return False
    return all(token == "?" or "A" <= token <= "Z" or "a" <= token <= "z" for token in rack)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    all_games, exclusions, audits = [], [], {}
    for exp, panel_rel, trace_rel in SOURCES:
        panel, valid, excluded, raw_count = load_source(exp, panel_rel, trace_rel)
        audits[exp] = {
            "panel_json": panel_rel, "live_trace": trace_rel,
            "panel_scheduled_games": panel.get("scheduled_games"),
            "panel_truncated_games": panel.get("truncated_games"),
            "trace_rows_total": raw_count,
            "trace_rows_for_experiment": raw_count,
            "valid_games": len(valid), "excluded_games": excluded,
            "court": {k: panel.get(k) for k in ("candidates", "trials", "search_rollout_depth", "search_rollout_depth_ms_cap", "search_candidate_pool", "search_opponent_rack_model", "search_depth2_objective")},
        }
        for ex in excluded:
            exclusions.append({"experiment": exp, **ex})
        for (seed, game_index), rr in valid.items():
            s = rr[0]["search_seat"]
            before_late = next((r["spread_search_before"] for r in rr if r["bag_count_before"] <= 14 and r["agent_id"] == "search"), rr[-1]["spread_search_after"])
            game = {"experiment": exp, "seed": seed, "game_index": game_index, "search_seat": s,
                    "final_spread": rr[-1]["spread_search_after"], "late_entry_spread": before_late,
                    "late_entry_ahead": before_late > 0, "late_entry_behind": before_late < 0,
                    "turns": len(rr), "search_decisions": sum(r["agent_id"] == "search" for r in rr),
                    "actual_replies": sum(r["agent_id"] == "macondo-simming" and i > 0 and rr[i-1]["agent_id"] == "search" for i,r in enumerate(rr))}
            all_games.append(game)
            for i, r in enumerate(rr):
                row = dict(r)
                row.update(experiment=exp, phase=phase(r["bag_count_before"]), bag_bin=bag_bin(r["bag_count_before"]),
                           spread_before=r["spread_search_before"], spread_after=r["spread_search_after"],
                           ahead_before=r["spread_search_before"] > 0, margin_bin=margin_bin(r["spread_search_before"]),
                           loss_on_move=max(0, r["spread_search_before"] - r["spread_search_after"]))
                if r["agent_id"] == "macondo-simming":
                    prior = rr[i-1] if i else None
                    row.update(reply_score=r["move_score"], preceding_mitsake_move=prior.get("move_notation") if prior and prior["agent_id"] == "search" else None,
                               preceding_mitsake_move_score=prior.get("move_score") if prior and prior["agent_id"] == "search" else None,
                               preceding_mitsake_spread_before=prior.get("spread_search_before") if prior and prior["agent_id"] == "search" else None,
                               preceding_mitsake_spread_after=prior.get("spread_search_after") if prior and prior["agent_id"] == "search" else None,
                               preceding_mitsake_board_before=prior.get("board_before") if prior and prior["agent_id"] == "search" else None,
                               preceding_mitsake_board_after=prior.get("board_after") if prior and prior["agent_id"] == "search" else None,
                               reply_consecutive_index=i)
                else:
                    row.update(reply_score=None, preceding_mitsake_move=None, preceding_mitsake_move_score=None,
                               preceding_mitsake_spread_before=None, preceding_mitsake_spread_after=None,
                               preceding_mitsake_board_before=None, preceding_mitsake_board_after=None, reply_consecutive_index=None)
                yieldrow = row
                TURN_ROWS.append(yieldrow)

    # Analysis is stratified by court/experiment. Replies and turn records remain descriptive;
    # bootstrap intervals use game-level aggregates.
    summary = {"audit": audits, "valid_games_total": len(all_games), "excluded_games_total": len(exclusions),
               "valid_turns_total": len(TURN_ROWS), "excluded_turns_total": sum(a["trace_rows_total"] - sum(g["turns"] for g in all_games if g["experiment"] == exp) for exp,a in audits.items()), "by_experiment": {}}
    reply_all = [r for r in TURN_ROWS if r["agent_id"] == "macondo-simming" and r.get("preceding_mitsake_move") is not None]
    for exp, *_ in SOURCES:
        games = [g for g in all_games if g["experiment"] == exp]
        replies = [r for r in reply_all if r["experiment"] == exp]
        per_game_replies = defaultdict(list)
        for r in replies:
            per_game_replies[(r["seed"], r["game_index"])].append(r)
        game_reply_means = [statistics.mean(x["move_score"] for x in v) for v in per_game_replies.values() if v]
        lead_flips = [r for r in replies if (r["spread_search_before"] > 0) != (r["spread_search_after"] > 0)]
        continuous = [r["move_score"] for r in replies]
        above70 = [r for r in replies if r["move_score"] >= 70]
        seq = []
        seq_by_game = {}
        for rr in per_game_replies.values():
            vals = [r["move_score"] for r in rr]
            pairs = [sum(vals[i:i+2]) for i in range(len(vals)-1)]
            seq.extend(pairs)
            seq_by_game[next(k for k,v in per_game_replies.items() if v is rr)] = pairs
        finals = [g["final_spread"] for g in games]
        loss_games = [g for g in games if g["final_spread"] < 0]
        summary["by_experiment"][exp] = {
            "valid_games": len(games), "valid_turns": sum(g["turns"] for g in games), "search_decisions": sum(g["search_decisions"] for g in games), "actual_replies": len(replies),
            "loss_games": len(loss_games), "final_spread_mean": mean(finals), "final_spread_game_bootstrap_95_ci": bootstrap_game_ci(finals, seed=263 if exp == "EX-263" else 264),
            "late_entry_ahead_games": sum(g["late_entry_ahead"] for g in games), "late_entry_behind_games": sum(g["late_entry_behind"] for g in games),
            "late_entry_ahead_losses": sum(g["late_entry_ahead"] and g["final_spread"] < 0 for g in games),
            "late_entry_behind_losses": sum(g["late_entry_behind"] and g["final_spread"] < 0 for g in games),
            "reply_score": {"mean": mean(continuous), "median": pct(continuous,.5), "p75": pct(continuous,.75), "p90": pct(continuous,.9), "p95": pct(continuous,.95), "max": max(continuous) if continuous else None, "ge70_count": len(above70), "ge70_rate": round(len(above70)/len(replies),4) if replies else None},
            "consecutive_two_reply_sum": {"count": len(seq), "mean": mean(seq), "median": pct(seq,.5), "p90": pct(seq,.9), "max": max(seq) if seq else None},
            "lead_flips": {"count": len(lead_flips), "rate": round(len(lead_flips)/len(replies),4) if replies else None},
            "reply_score_percentile_by_game_mean_bootstrap_95_ci": bootstrap_game_ci(game_reply_means, seed=5263 if exp == "EX-263" else 5264),
            "spread_by_actor": {}, "by_phase": {}, "by_bag_bin": {}, "by_score_margin": {},
            "associations": {"single_reply_drop_ge70": sum(r["move_score"] >= 70 for r in replies),
                              "cumulative_two_reply_sum_ge100": sum(v >= 100 for v in seq),
                              "lead_lost_on_reply": sum(r["spread_search_before"] > 0 and r["spread_search_after"] <= 0 for r in replies),
                              "games_with_single_reply_ge70": sum(any(r["move_score"] >= 70 for r in v) for v in per_game_replies.values()),
                              "games_with_two_reply_sum_ge100": sum(any(x >= 100 for x in v) for v in seq_by_game.values()),
                              "games_with_lead_lost": sum(any(r["spread_search_before"] > 0 and r["spread_search_after"] <= 0 for r in v) for v in per_game_replies.values()),
                              "late_reply_turns": sum(r["bag_count_before"] <= 14 for r in replies),
                              "late_reply_games_final_loss": len({(r["seed"],r["game_index"]) for r in replies if r["bag_count_before"] <= 14 and next((g["final_spread"] for g in games if g["seed"]==r["seed"]),0)<0})},
        }
        for kind, keyname in (("phase", "phase"), ("bag_bin", "bag_bin"), ("score_margin", "margin_bin")):
            for label in sorted({r[keyname] for r in replies}):
                rs = [r for r in replies if r[keyname] == label]
                summary["by_experiment"][exp][f"by_{kind}"][label] = {"replies": len(rs), "mean_reply_score": mean([r["move_score"] for r in rs]),
                    "ge70": sum(r["move_score"] >= 70 for r in rs), "lead_flips": sum((r["spread_search_before"]>0)!=(r["spread_search_after"]>0) for r in rs),
                    "mean_spread_before": mean([r["spread_search_before"] for r in rs]), "mean_spread_after": mean([r["spread_search_after"] for r in rs]),
                    "mean_spread_delta": mean([r["spread_search_after"]-r["spread_search_before"] for r in rs]),
                    "loss_games": len({(r["seed"],r["game_index"]) for r in rs if next((g["final_spread"] for g in games if g["seed"]==r["seed"] and g["game_index"]==r["game_index"]),0)<0})}
        assoc = summary["by_experiment"][exp]["associations"]
        for tag, key in (("single_70plus", "games_with_single_reply_ge70"), ("lead_lost", "games_with_lead_lost"), ("cumulative_100plus", "games_with_two_reply_sum_ge100")):
            assoc[tag + "_game_rate_ci95"] = wilson_ci(assoc[key], len(games))
        assoc["late_loss_game_rate_ci95"] = wilson_ci(assoc["late_reply_games_final_loss"], len(games))
        for actor in ("search", "macondo-simming"):
            ar=[r for r in TURN_ROWS if r["experiment"]==exp and r["agent_id"]==actor]
            deltas=[r["spread_search_after"]-r["spread_search_before"] for r in ar]
            summary["by_experiment"][exp]["spread_by_actor"][actor]={
                "moves":len(ar),
                "before":{"mean":mean([r["spread_search_before"] for r in ar]),"median":pct([r["spread_search_before"] for r in ar],.5),"p10":pct([r["spread_search_before"] for r in ar],.1),"p90":pct([r["spread_search_before"] for r in ar],.9)},
                "after":{"mean":mean([r["spread_search_after"] for r in ar]),"median":pct([r["spread_search_after"] for r in ar],.5),"p10":pct([r["spread_search_after"] for r in ar],.1),"p90":pct([r["spread_search_after"] for r in ar],.9)},
                "move_delta":{"mean":mean(deltas),"median":pct(deltas,.5),"p10":pct(deltas,.1),"p90":pct(deltas,.9)}}

    # Preceding-move association examples are highest actual reply scores, retaining live context.
    examples = sorted(reply_all, key=lambda r: r["move_score"], reverse=True)[:12]
    summary["representative_live_examples"] = [{k: r.get(k) for k in ("experiment","seed","game_index","turn_index","move_score","move_notation","preceding_mitsake_move","preceding_mitsake_move_score","spread_search_before","spread_search_after","bag_count_before","phase")} for r in examples]
    for example,r in zip(summary["representative_live_examples"],examples):
        example["position_after_mitsake_sha256"] = hashlib.sha256("\n".join(r["board_before"]).encode()).hexdigest()
    summary["alternatives"] = {"available": False, "reason": "EX-263/264 actual-turn telemetry records chosen move and state but no candidate list, alternative scores, search values, sampled-world identifiers, or equal-compute per-alternative evaluations. No live choice reconstruction from replay performed."}
    summary["interpretation"] = "Observational associations only. Replay traces excluded. EX-263 and EX-264 courts are reported separately; turn-level rows are not treated as independent for uncertainty. No strength claim or rung promotion."
    (OUT / "audit_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with (OUT / "games.csv").open("w", newline="", encoding="utf-8") as f:
        w=csv.DictWriter(f, fieldnames=list(all_games[0])); w.writeheader(); w.writerows(all_games)
    with (OUT / "turns.csv").open("w", newline="", encoding="utf-8") as f:
        cols=list(TURN_ROWS[0]); w=csv.DictWriter(f,fieldnames=cols,extrasaction="ignore");w.writeheader()
        for r in TURN_ROWS:
            # Keep trace boards in corpus as JSON for exact position linkage.
            w.writerow({k:(json.dumps(v,separators=(",",":")) if isinstance(v,(list,dict)) else v) for k,v in r.items()})
    (OUT / "exclusions.json").write_text(json.dumps(exclusions, indent=2), encoding="utf-8")
    write_report(summary, all_games, exclusions)


TURN_ROWS = []


def write_report(s, games, exclusions):
    lines = ["# M-309 live-game forensic audit", "", "**Scope:** EX-263/EX-264 live panel records only. Same-seed replay traces are excluded. Results are observational and do not establish a strength gain or clear rung 13.", "", "## Integrity and corpus", "",
             f"Valid games: **{s['valid_games_total']}**; excluded games: **{s['excluded_games_total']}**; valid turns: **{s['valid_turns_total']}**; excluded turns: **{s['excluded_turns_total']}**.", "",
             "The script checks continuous turn indices; alternating seats and player-to-agent mapping; 15×15 boards; exact board, score, and bag continuity; nonterminal move-score transitions; search-relative spread transitions; terminal event presence; and final score/spread agreement with panel JSON. It scans turn-field names for hidden rack, bag-order, or unseen-tile data; none are present in the accepted traces. Public rack-size counts are retained. Exclusion details are in `exclusions.json`.", "",
             "| Court | Valid games / turns | Mitsake decisions | Actual replies | Losses | Mean final spread (game bootstrap 95% CI) |", "|---|---:|---:|---:|---:|---:|"]
    for exp, a in s["by_experiment"].items():
        ci=a["final_spread_game_bootstrap_95_ci"]
        lines.append(f"| {exp} | {a['valid_games']} / {a['valid_turns']} | {a['search_decisions']} | {a['actual_replies']} | {a['loss_games']} | {a['final_spread_mean']} ({ci}) |")
    lines += ["", "Court configurations differ and are not pooled as a strength estimate. Per-turn reply summaries are descriptive; uncertainty intervals resample independent games.", "", "## When losses develop", ""]
    for exp,a in s["by_experiment"].items():
        lines += [f"### {exp}", "", f"Late-game entry (first Mitsake move at bag ≤14): ahead in {a['late_entry_ahead_games']} games ({a['late_entry_ahead_losses']} eventual losses), behind in {a['late_entry_behind_games']} ({a['late_entry_behind_losses']} eventual losses). Phase uses bag count: opening >60, midgame 15–60, late 0–14.", "", "| Phase | Replies | Mean reply score | 70+ replies | Lead flips | Games represented with final loss |", "|---|---:|---:|---:|---:|---:|"]
        for ph,v in a["by_phase"].items(): lines.append(f"| {ph} | {v['replies']} | {v['mean_reply_score']} | {v['ge70']} | {v['lead_flips']} | {v['loss_games']} |")
        lines.append("Mean reply spread movement by phase (before → after; delta): " + "; ".join(f"{ph} {v['mean_spread_before']} → {v['mean_spread_after']} ({v['mean_spread_delta']})" for ph,v in a["by_phase"].items()) + ".")
        lines += ["", "| Bag before reply | Replies | Mean reply score | 70+ replies | Lead flips | Games represented with final loss |", "|---|---:|---:|---:|---:|---:|"]
        for b,v in a["by_bag_bin"].items(): lines.append(f"| {b} | {v['replies']} | {v['mean_reply_score']} | {v['ge70']} | {v['lead_flips']} | {v['loss_games']} |")
        lines.append("Mean reply spread movement by bag bin (before → after; delta): " + "; ".join(f"{b} {v['mean_spread_before']} → {v['mean_spread_after']} ({v['mean_spread_delta']})" for b,v in a["by_bag_bin"].items()) + ".")
        lines += ["", "Spread trajectory across every move (spread is Mitsake-relative; delta = after minus before):", "", "| Mover | Moves | Before mean / median (p10-p90) | After mean / median (p10-p90) | Delta mean / median (p10-p90) |", "|---|---:|---:|---:|---:|"]
        for actor,name in (("search","Mitsake"),("macondo-simming","Macondo")):
            v=a["spread_by_actor"][actor]; b=v["before"]; aft=v["after"]; d=v["move_delta"]
            lines.append(f"| {name} | {v['moves']} | {b['mean']} / {b['median']} ({b['p10']}-{b['p90']}) | {aft['mean']} / {aft['median']} ({aft['p10']}-{aft['p90']}) | {d['mean']} / {d['median']} ({d['p10']}-{d['p90']}) |")
        lines += ["", f"Reply-score distribution: mean {a['reply_score']['mean']}, median {a['reply_score']['median']}, p75 {a['reply_score']['p75']}, p90 {a['reply_score']['p90']}, p95 {a['reply_score']['p95']}, max {a['reply_score']['max']}; historical 70+ marker {a['reply_score']['ge70_count']}/{a['actual_replies']} ({a['reply_score']['ge70_rate']:.1%}). Consecutive adjacent reply-pair totals: n={a['consecutive_two_reply_sum']['count']}, mean {a['consecutive_two_reply_sum']['mean']}, median {a['consecutive_two_reply_sum']['median']}, p90 {a['consecutive_two_reply_sum']['p90']}, max {a['consecutive_two_reply_sum']['max']}. Lead flips: {a['lead_flips']['count']}/{a['actual_replies']} ({a['lead_flips']['rate']:.1%}).", "",
                     "| Spread margin before reply | Replies | Mean reply score | Mean spread before → after | 70+ replies | Lead flips |",
                     "|---|---:|---:|---:|---:|---:|"]
        for b,v in a["by_score_margin"].items(): lines.append(f"| {b} | {v['replies']} | {v['mean_reply_score']} | {v['mean_spread_before']} → {v['mean_spread_after']} | {v['ge70']} | {v['lead_flips']} |")
        lines.append("")
    lines += ["## Ranked supported patterns", "", "Ranks below are descriptive support in this corpus, not causal estimates. Game counts and court-specific replication matter more than turn counts.", ""]
    # Rank rules fixed and transparent, combining pattern incidence with independent-game replication.
    patterns=[]
    for exp,a in s["by_experiment"].items():
        patterns.append(("Single large reply swings", exp, a["associations"]["games_with_single_reply_ge70"], a["valid_games"], "Games with one or more 70+ actual replies; marker retained for historical comparability."))
        patterns.append(("Loss of an existing lead", exp, a["associations"]["games_with_lead_lost"], a["valid_games"], "Games with a reply moving spread from positive to zero or below."))
        patterns.append(("Cumulative reply erosion", exp, a["associations"]["games_with_two_reply_sum_ge100"], a["valid_games"], "Games with adjacent actual-reply totals ≥100; descriptive marker, not a tuned threshold."))
        patterns.append(("Late-game replies in losing games", exp, a["associations"]["late_reply_games_final_loss"], a["valid_games"], "Losing games with at least one late reply; this is an association, not evidence of a conversion failure."))
    rank=1
    for label, exp, n, den, note in sorted(patterns,key=lambda x:x[2],reverse=True)[:6]:
        assoc=s["by_experiment"][exp]["associations"]
        ci_key={"Single large reply swings":"single_70plus_game_rate_ci95", "Loss of an existing lead":"lead_lost_game_rate_ci95", "Cumulative reply erosion":"cumulative_100plus_game_rate_ci95", "Late-game replies in losing games":"late_loss_game_rate_ci95"}.get(label)
        ci=assoc.get(ci_key) if ci_key else None
        lines.append(f"{rank}. **{label} — {exp}: {n}/{den} games** ({n/den:.0%}; Wilson 95% CI {ci}). {note}")
        rank+=1
    lines += ["", "Cumulative erosion is summarized by adjacent two-reply totals in the continuous distribution above. The small number of independent games prevents a precise estimate of recurrence. Use the counts as pattern flags, not thresholds to optimize.", "", "## Representative live games", "", "Examples are the largest actual Macondo replies. The table links each to the immediately preceding Mitsake move when that move is present.", "", "| Court / seed / turn | Reply points | Prior Mitsake move (score) | Spread before → after reply | Bag |", "|---|---:|---|---:|---:|"]
    for r in s["representative_live_examples"]:
        lines.append(f"| {r['experiment']} / {r['seed']} / {r['turn_index']} | {r['move_score']} | {r['preceding_mitsake_move']} ({r['preceding_mitsake_move_score']}) | {r['spread_search_before']} → {r['spread_search_after']} | {r['bag_count_before']} |")
    lines += ["", "Cross-court recurrence by independent games:", "", "| Pattern | EX-263 | EX-264 |", "|---|---:|---:|"]
    for label,key,ci_key in (("Lead lost on a reply","games_with_lead_lost","lead_lost_game_rate_ci95"),("One or more 70+ replies","games_with_single_reply_ge70","single_70plus_game_rate_ci95"),("Adjacent reply pair sum ≥100","games_with_two_reply_sum_ge100","cumulative_100plus_game_rate_ci95")):
        cells=[]
        for exp,_panel,_trace in SOURCES:
            a=s["by_experiment"][exp]; n=a["associations"][key]; den=a["valid_games"]; ci=a["associations"][ci_key]
            cells.append(f"{n}/{den} ({n/den:.0%}; {ci})")
        lines.append(f"| {label} | {cells[0]} | {cells[1]} |")
    lines += ["", "## Chosen moves versus alternatives", "", "Unavailable in EX-263/EX-264 actual-turn data. The logs do not record candidate alternatives, per-move values, shared sampled worlds, or per-alternative compute. Live choices are not reconstructed from replay. Any future comparison must be labeled model-based, use equal compute, and share public-consistent sampled worlds; it must not use an inferred hidden opponent rack.", "", "## Findings and hypotheses", "", "**Verified:** the counted replies, score/spread changes, phase/bag strata, final outcomes, and predecessor move links occur in the validated live records. EX-263/264 results are stratified by configuration. The fixed 70+ marker is descriptive only.", "", "**Hypotheses:** whether a preceding Mitsake move exposed a high scoring reply, whether repeated replies caused cumulative loss, and whether late conversion choices were suboptimal require matched-position counterfactual/model-based evidence. No causal claim is made.", "", "## Recommendation", "", "Do not select a strategy experiment from this 25-game observational corpus alone. Collect more preregistered live games with integrity-checked position telemetry and candidate-level equal-compute evaluations using shared public-consistent sampled worlds. This audit is diagnostic only: it establishes no strength gain and does not clear rung 13.", "", "## Reproduction", "", "Run from repository root:", "", "```powershell", "python mitsake/scripts/m309_live_loss_audit.py", "```", "", "Outputs: `M-309_live_audit/audit_summary.json`, `games.csv`, `turns.csv`, and `exclusions.json`. No panel, replay, implementation change, weight tuning, or defaults change is part of this analysis.", ""]
    (OUT / "M-309_live_forensic_report.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
