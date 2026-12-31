#!/usr/bin/env python3
"""Create a compact per-elite-player descriptive table from derived turns_features.csv.gz."""
from __future__ import annotations

import csv
import gzip
import json
from collections import defaultdict
from pathlib import Path

STUDY_DIR = Path(__file__).resolve().parents[1]
TURNS = STUDY_DIR / "derived" / "turns_features.csv.gz"
OUT = STUDY_DIR / "derived" / "player_summary.csv"
ELITE = ["Nigel Richards", "Adam Logan", "Wellington Jighere", "Ganesh Asirvatham", "David Eldar", "Hubert Wee"]
CSW15 = {"CSW15", "CSW19", "CSW21", "CSW24"}


def scope_rows(rows, scope):
    if scope == "all":
        return rows
    if scope == "csw15_plus":
        return [r for r in rows if (r.get("lexicon") or "").upper() in CSW15]
    raise ValueError(scope)


def summarize(rows):
    valid = [r for r in rows if r.get("is_turn") == "True" and r.get("is_challenged") != "True"]
    plays = [r for r in valid if r.get("event_kind") == "play"]
    if not valid:
        return None
    games = {r.get("game_id") for r in valid if r.get("game_id")}
    scores = [float(r.get("score_delta") or 0) for r in plays]
    bingos = [r for r in plays if r.get("is_bingo") == "True"]
    bscore = [float(r.get("score_delta") or 0) for r in bingos]
    leaves = [r for r in plays if r.get("leave_face") not in (None, "")]
    leave_face = [float(r["leave_face"]) for r in leaves]
    npl = [r for r in plays if r.get("nonbonus_plus_leave_face") not in (None, "")]
    npl_vals = [float(r["nonbonus_plus_leave_face"]) for r in npl]
    has_blank = [r for r in plays if r.get("rack_has_blank") == "True" and r.get("leave_keeps_blank") in ("True", "False")]
    has_s = [r for r in plays if r.get("rack_has_s") == "True" and r.get("leave_keeps_s") in ("True", "False")]
    ex = sum(1 for r in valid if r.get("event_kind") == "exchange")
    pa = sum(1 for r in valid if r.get("event_kind") == "pass")
    end_plays = [r for r in plays if r.get("bag_before") == "0"]
    return {
        "games": len(games),
        "valid_turns": len(valid),
        "plays": len(plays),
        "score_mean": sum(scores) / len(scores) if scores else None,
        "bingo_rate": len(bingos) / len(plays) if plays else None,
        "bingo_score_mean": sum(bscore) / len(bscore) if bscore else None,
        "leave_face_mean": sum(leave_face) / len(leave_face) if leave_face else None,
        "nonbonus_plus_leave_mean": sum(npl_vals) / len(npl_vals) if npl_vals else None,
        "leave_balanced_rate": sum(1 for r in leaves if r.get("leave_balanced") == "True") / len(leaves) if leaves else None,
        "keeps_blank_rate": sum(1 for r in has_blank if r.get("leave_keeps_blank") == "True") / len(has_blank) if has_blank else None,
        "keeps_s_rate": sum(1 for r in has_s if r.get("leave_keeps_s") == "True") / len(has_s) if has_s else None,
        "exchange_rate": ex / len(valid) if valid else None,
        "pass_rate": pa / len(valid) if valid else None,
        "endgame_plays": len(end_plays),
        "endgame_score_mean": sum(float(r.get("score_delta") or 0) for r in end_plays) / len(end_plays) if end_plays else None,
        "endgame_rackout_rate": sum(1 for r in end_plays if r.get("is_rackout") == "True") / len(end_plays) if end_plays else None,
        "parallel_axis_rate": sum(1 for r in plays if r.get("orientation") == "H") / len(plays) if plays else None,
    }


def main():
    by_actor = defaultdict(list)
    with gzip.open(TURNS, "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            actor = r.get("actor")
            if actor in ELITE:
                by_actor[actor].append(r)
    cols = ["actor", "group", "scope", "games", "valid_turns", "plays", "score_mean", "bingo_rate",
            "bingo_score_mean", "leave_face_mean", "nonbonus_plus_leave_mean", "leave_balanced_rate",
            "keeps_blank_rate", "keeps_s_rate", "exchange_rate", "pass_rate", "endgame_plays",
            "endgame_score_mean", "endgame_rackout_rate", "parallel_axis_rate"]
    with OUT.open("wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for actor in ELITE:
            rows = by_actor.get(actor, [])
            for scope in ("all", "csw15_plus"):
                summ = summarize(scope_rows(rows, scope))
                if not summ:
                    continue
                row = {"actor": actor, "group": "nigel" if actor == "Nigel Richards" else "elite_other", "scope": scope}
                row.update(summ)
                w.writerow(row)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
