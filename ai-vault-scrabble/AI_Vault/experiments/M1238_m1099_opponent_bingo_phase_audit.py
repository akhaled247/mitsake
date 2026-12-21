"""M1238: phase-specific visible bingo counts in the M1099 SIMMING panel."""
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
PREREG = EXP / "M1238_m1099_opponent_bingo_phase_audit_preregistration.md"
OUTPUT = EXP / "M1238_m1099_opponent_bingo_phase_audit_results.json"
sys.path.insert(0, str(ROOT / "mitsake"))

from scrabble_engine.board import Board
from scrabble_engine.lexicon import default_lexicon_path, get_cached_lexicon
from scrabble_engine.macondo_move import parse_macondo_play_line
from scrabble_engine.tiles import Tile

BOOTSTRAP_REPLICATES = 20_000
BOOTSTRAP_SEED = 12_380_001
PHASES = (("early", lambda bag: bag > 45), ("mid", lambda bag: 16 <= bag <= 45),
          ("late", lambda bag: 1 <= bag <= 15), ("empty", lambda bag: bag == 0))


def board_from_strings(rows):
    if len(rows) != 15 or any(len(row) != 15 for row in rows):
        raise ValueError("M1238 invalid frozen board dimensions")
    board = Board()
    for r, row in enumerate(rows):
        for c, token in enumerate(row):
            if token == ".":
                continue
            board.grid[r][c] = Tile("?", True) if token == "?" else Tile(token.upper(), token.islower())
    board.sync_placed_count()
    return board


def bootstrap(rows, metric):
    by_cluster = {}
    for row in rows:
        by_cluster.setdefault(row["cluster_hash"], []).append(row)
    clusters = sorted(by_cluster)
    if len(clusters) != 20 or any(len(by_cluster[x]) != 2 for x in clusters):
        raise ValueError("M1238 requires two seat-swapped game rows in each of 20 clusters")

    def diff(sample):
        wins = [x[metric] for x in sample if x["result"] == "W"]
        losses = [x[metric] for x in sample if x["result"] == "L"]
        if not wins or not losses:
            raise ValueError("M1238 bootstrap draw lacks a W or L")
        return sum(wins) / len(wins) - sum(losses) / len(losses)

    wins = [x[metric] for x in rows if x["result"] == "W"]
    losses = [x[metric] for x in rows if x["result"] == "L"]
    observed = sum(wins) / len(wins) - sum(losses) / len(losses)
    rng = random.Random(BOOTSTRAP_SEED)
    values = []
    for _ in range(BOOTSTRAP_REPLICATES):
        selected = [rng.choice(clusters) for _ in clusters]
        sample = [row for cluster in selected for row in by_cluster[cluster]]
        values.append(diff(sample))
    values.sort()
    n = len(values)
    return {"win_mean": sum(wins) / len(wins), "loss_mean": sum(losses) / len(losses),
            "win_minus_loss": observed,
            "cluster_bootstrap_95": [values[int(.025 * (n - 1))], values[int(.975 * (n - 1))]]}


def main():
    if OUTPUT.exists():
        raise FileExistsError(f"refusing to overwrite {OUTPUT}")
    started = time.perf_counter()
    trace_hash = hashlib.sha256(TRACE.read_bytes()).hexdigest()
    summary_hash = hashlib.sha256(SUMMARY.read_bytes()).hexdigest()
    prereg_hash = hashlib.sha256(PREREG.read_bytes()).hexdigest()
    lexpath = Path(default_lexicon_path())
    lexhash = hashlib.sha256(lexpath.read_bytes()).hexdigest()
    lexicon = get_cached_lexicon(str(lexpath))
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    if summary["experiment_id"] != "M1099" or summary["checks"]["all_game_integrity_audits_pass"] is not True:
        raise ValueError("M1238 M1099 source panel failed its integrity check")
    games = {(int(x["seed"]), int(x["game_index"])): x for x in summary["game_records"]
             if x.get("arm") == "champion"}
    if len(games) != 40:
        raise ValueError("M1238 M1099 summary is not 40 champion games")
    traces = [json.loads(x) for x in TRACE.read_text(encoding="utf-8").splitlines() if x]
    accum = {}
    parsed_plays = 0
    for event in traces:
        if event.get("agent_id") not in ("search", "macondo-elite"):
            continue
        key = (int(event["seed"]), int(event["game_index"]))
        if key not in games:
            raise ValueError("M1238 trace row has no serialized game result")
        record = accum.setdefault(key, {"bingos": {a: {p: 0 for p, _ in PHASES} for a in ("search", "macondo")},
                                        "points": {a: {p: 0 for p, _ in PHASES} for a in ("search", "macondo")}})
        actor = "search" if event["agent_id"] == "search" else "macondo"
        kind = event.get("move_kind")
        if kind != "play":
            continue
        board = board_from_strings(event["board_before"])
        move = parse_macondo_play_line(board, event["move_notation"], lexicon)
        if event.get("game_over"):
            actor_seat = int(event["player"])
            score_delta = int(event["scores_after"][actor_seat]) - int(event["scores_before"][actor_seat])
            if score_delta != int(event["move_score"]) or int(event["move_score"]) < move.score:
                raise ValueError("M1238 terminal rack-adjusted score failed reconciliation")
        elif move.score != int(event["move_score"]):
            raise ValueError("M1238 nonterminal parsed score differs from logged score")
        bag = int(event["bag_count_before"])
        phase = next(name for name, predicate in PHASES if predicate(bag))
        record["points"][actor][phase] += move.score
        if len(move.placements) == 7:
            record["bingos"][actor][phase] += 1
        parsed_plays += 1
    if set(accum) != set(games):
        raise ValueError("M1238 trace does not cover all 40 game records")
    rows = []
    for key in sorted(games):
        game = games[key]
        values = {"game_hash": hashlib.sha256(f"M1238-game|{key[0]}|{key[1]}".encode()).hexdigest(),
                  "cluster_hash": hashlib.sha256(f"M1238-cluster|{key[0]}".encode()).hexdigest(),
                  "result": game["result"]}
        for actor in ("search", "macondo"):
            for phase, _ in PHASES:
                values[f"{actor}_{phase}_bingos"] = accum[key]["bingos"][actor][phase]
                values[f"{actor}_{phase}_points"] = accum[key]["points"][actor][phase]
        rows.append(values)
    contrasts = {}
    for actor in ("macondo", "search"):
        for phase in ("early", "mid"):
            metric = f"{actor}_{phase}_bingos"
            contrasts[metric] = bootstrap(rows, metric)
    for actor in ("macondo", "search"):
        for phase, _ in PHASES:
            metric = f"{actor}_{phase}_points"
            contrasts[metric] = bootstrap(rows, metric)
    result = {"experiment": "M1238", "status": "DESCRIPTIVE_M1099_PHASE_BINGO_AUDIT",
              "trace_sha256": trace_hash, "summary_sha256": summary_hash,
              "preregistration_sha256": prereg_hash,
              "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "lexicon": {"filename": lexpath.name, "sha256": lexhash},
              "games": 40, "clusters": 20, "wins": 19, "losses": 21,
              "parsed_legal_plays": parsed_plays, "contrasts": contrasts,
              "per_game_numeric": rows, "bootstrap_replicates": BOOTSTRAP_REPLICATES,
              "bootstrap_seed": BOOTSTRAP_SEED,
              "elapsed_seconds": round(time.perf_counter() - started, 3),
              "interpretation_limit": "retrospective outcome association; not causal or strength evidence"}
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"games": 40, "parsed_legal_plays": parsed_plays,
                      "contrasts": contrasts, "elapsed_seconds": result["elapsed_seconds"]}, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
