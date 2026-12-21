"""M1239: exact Mitsake bingo opportunity and conversion on M1099 traces."""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXP = Path(__file__).resolve().parent
TRACE = EXP / "M1099_turn_progress.jsonl"
SUMMARY = EXP / "M1099_panel_summary.json"
PREREG = EXP / "M1239_m1099_mitsake_bingo_opportunity_conversion_preregistration.md"
OUTPUT = EXP / "M1239_m1099_mitsake_bingo_opportunity_conversion_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.m692_public_data import deserialize_view
from scrabble_engine.moves import generate_plays
from scrabble_engine.native_bridge import native_list_plays

PHASES = (("early", lambda bag: bag > 45), ("mid", lambda bag: 16 <= bag <= 45),
          ("late", lambda bag: 1 <= bag <= 15), ("empty", lambda bag: bag == 0))
REPLICATES = 20_000
SEED = 12_390_001


def phase_for(bag: int) -> str:
    return next(name for name, pred in PHASES if pred(bag))


def game_metrics(rows, phase):
    selected = [row for row in rows if row["phase"] == phase]
    decisions = len(selected)
    opportunities = sum(row["opportunity"] for row in selected)
    bingos = sum(row["bingo_play"] for row in selected)
    return {"opportunity_rate": opportunities / decisions if decisions else None,
            "bingo_rate": bingos / decisions if decisions else None,
            "conversion_rate": bingos / opportunities if opportunities else None,
            "decisions": decisions, "opportunities": opportunities, "bingos": bingos}


def contrast(game_rows, phase, metric):
    by_cluster = {}
    for row in game_rows:
        by_cluster.setdefault(row["cluster_hash"], []).append(row)
    clusters = sorted(by_cluster)
    if len(clusters) != 20 or any(len(by_cluster[c]) != 2 for c in clusters):
        raise ValueError("M1239 requires two seat-swapped games in each of 20 clusters")

    def value(group):
        values = [row["phase_metrics"][phase] for row in group]
        denominator_key = {"opportunity_rate": "decisions", "bingo_rate": "decisions",
                           "conversion_rate": "opportunities"}[metric]
        denominator = sum(x[denominator_key] for x in values)
        if denominator == 0:
            raise ValueError("M1239 outcome sample has a zero phase denominator")
        numerator = sum(x["opportunities"] if metric == "opportunity_rate" else x["bingos"]
                        for x in values)
        return numerator / denominator

    def get(rows):
        wins = [row for row in rows if row["result"] == "W"]
        losses = [row for row in rows if row["result"] == "L"]
        if not wins or not losses:
            raise ValueError("M1239 bootstrap sample lacks a W or L")
        return value(wins), value(losses)

    win_mean, loss_mean = get(game_rows)
    rng = random.Random(SEED)
    diffs = []
    for _ in range(REPLICATES):
        sample = [row for c in (rng.choice(clusters) for _ in clusters) for row in by_cluster[c]]
        w, l = get(sample)
        diffs.append(w - l)
    diffs.sort()
    return {"win_mean": win_mean, "loss_mean": loss_mean, "win_minus_loss": win_mean - loss_mean,
            "cluster_bootstrap_95": [diffs[int(.025 * (REPLICATES - 1))],
                                     diffs[int(.975 * (REPLICATES - 1))]]}


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    started = time.perf_counter()
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    summary_hash = hashlib.sha256(SUMMARY.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    lex_path = Path(default_lexicon_path())
    lex_hash = hashlib.sha256(lex_path.read_bytes()).hexdigest()
    lexicon = get_cached_lexicon(str(lex_path))
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    if summary["experiment_id"] != "M1099" or summary["checks"]["all_game_integrity_audits_pass"] is not True:
        raise ValueError("M1239 M1099 source panel failed its integrity check")
    games = {(int(x["seed"]), int(x["game_index"])): x for x in summary["game_records"]
             if x.get("arm") == "champion"}
    if len(games) != 40:
        raise ValueError("M1239 expected 40 M1099 champion games")
    events = [json.loads(line) for line in TRACE.read_text(encoding="utf-8").splitlines() if line]
    views = {}
    for event in events:
        if event.get("agent_id") != "search":
            continue
        key = (int(event["seed"]), int(event["game_index"]))
        if key not in games:
            raise ValueError("M1239 search event has no serialized game result")
        view_data = event.get("public_view_before")
        if not isinstance(view_data, dict) or not view_data.get("rack"):
            raise ValueError("M1239 Mitsake view lacks acting-player rack")
        views.setdefault(key, []).append((event, view_data))
    if set(views) != set(games) or any(not v for v in views.values()):
        raise ValueError("M1239 Mitsake decision views do not cover all games")

    game_rows = []
    cohort_phases = set()
    checks = 0
    for key in sorted(games):
        event_rows = []
        for event, view_data in views[key]:
            view = deserialize_view(view_data, lexicon)
            native = native_list_plays(view.board, view.rack, lexicon)
            python = generate_plays(view.board, view.rack, lexicon)
            nmap = {move.placement_key(): move for move in native}
            pmap = {move.placement_key(): move for move in python}
            if len(nmap) != len(native) or set(nmap) != set(pmap):
                raise ValueError("M1239 native/Python legal move-set mismatch")
            opportunity = int(any(len(move.placements) == 7 for move in native))
            bingo_play = 0
            if event.get("move_kind") == "play":
                chosen = parse_macondo_play_line(view.board, event["move_notation"], lexicon)
                move = nmap.get(chosen.placement_key())
                if move is None:
                    raise ValueError("M1239 logged Mitsake play absent/score mismatch")
                if event.get("game_over"):
                    actor_seat = int(event["player"])
                    score_delta = int(event["scores_after"][actor_seat]) - int(event["scores_before"][actor_seat])
                    if score_delta != int(event["move_score"]) or int(event["move_score"]) < move.score:
                        raise ValueError("M1239 terminal rack-adjusted score failed reconciliation")
                elif move.score != int(event["move_score"]):
                    raise ValueError("M1239 nonterminal parsed score differs from logged score")
                bingo_play = int(len(move.placements) == 7)
            elif event.get("move_kind") not in ("exchange", "pass"):
                raise ValueError("M1239 unexpected Mitsake action kind")
            event_rows.append({"phase": phase_for(int(view.bag_count)),
                               "opportunity": opportunity, "bingo_play": bingo_play,
                               "is_play": int(event.get("move_kind") == "play")})
            checks += 1
            cohort_phases.add(event_rows[-1]["phase"])
        phases = {phase: game_metrics(event_rows, phase) for phase, _ in PHASES}
        game = games[key]
        game_rows.append({"game_hash": hashlib.sha256(f"M1239-game|{key[0]}|{key[1]}".encode()).hexdigest(),
                          "cluster_hash": hashlib.sha256(f"M1239-cluster|{key[0]}".encode()).hexdigest(),
                          "result": game["result"], "phase_metrics": phases})
    if cohort_phases != {phase for phase, _ in PHASES}:
        raise ValueError("M1239 cohort does not cover all frozen phases")
    if sum(row["result"] == "W" for row in game_rows) != 19 or sum(row["result"] == "L" for row in game_rows) != 21:
        raise ValueError("M1239 outcome totals disagree with frozen M1099 panel")
    contrasts = {f"{phase}_{metric}": contrast(game_rows, phase, metric)
                 for phase in ("early", "mid")
                 for metric in ("opportunity_rate", "conversion_rate", "bingo_rate")}
    result = {"experiment": "M1239", "status": "DESCRIPTIVE_M1099_MITSAKE_BINGO_OPPORTUNITY_CONVERSION",
              "trace_sha256": trace_hash, "summary_sha256": summary_hash,
              "preregistration_sha256": prereg_hash, "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "lexicon": {"filename": lex_path.name, "sha256": lex_hash}, "games": 40, "clusters": 20,
              "wins": 19, "losses": 21, "decision_views": checks, "native_python_parity_checks": checks,
              "contrasts": contrasts, "per_game_numeric": game_rows, "bootstrap_replicates": REPLICATES,
              "bootstrap_seed": SEED, "elapsed_seconds": round(time.perf_counter() - started, 3),
              "interpretation_limit": "retrospective outcome association; not causal or strength evidence"}
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"decision_views": checks, "contrasts": contrasts,
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2), flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
